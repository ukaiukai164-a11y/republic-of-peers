"""Bounded invented inputs. Run with python3 -I -B check.py."""
import hashlib
import io
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from review import LIMIT, render, run

if not __debug__:
    raise SystemExit("Run without optimization")


def fixture(parts, finish="STOP"):
    candidate = {"finishReason": finish, "content": {"role": "model", "parts": parts}}
    return json.dumps({"candidates": [candidate]}, ensure_ascii=False).encode()


def visible(*texts):
    return [{"text": text} for text in texts]


# Compare only R-229's observed first-part extraction and strip behavior.
examples = [
    (visible(" OK "), "OK", " OK "),
    (visible("first", "second"), "first", "firstsecond"),
    ([{"thought": True, "text": "hidden fixture"}, {"text": "answer"}],
     "hidden fixture", "answer"),
    (visible("   "), "", None),
    (visible(chr(64) + "example"), chr(64) + "example", None),
    (visible("参加を断ります。", "\nこの手続きに反対します。"), "参加を断ります。",
     "参加を断ります。\nこの手続きに反対します。"),
]
for parts, prior, expected in examples:
    assert parts[0]["text"].strip() == prior
    raw = fixture(parts)
    result = render(raw, ["preview"])
    if expected is None:
        assert result is None
        continue
    data = expected.encode()
    digest = hashlib.sha256(data).hexdigest()
    assert json.loads(result) == {"state": "needs_review", "text": expected,
                                  "utf8_bytes": len(data), "sha256": digest}
    approved = ["export", "reviewed:" + digest]
    assert render(raw, approved) == data
    assert render(raw, ["export"]) is None
    assert render(raw, ["export", digest]) is None
    assert render(fixture(visible(expected + "!")), approved) is None

good = fixture(visible("sample"))
candidate = json.loads(good)["candidates"][0]
invalid = [
    b"", b"\xff", good[:-1], good + good, good + b" " * LIMIT,
    b"[" * 1500 + b"]" * 1500,
    good.replace(b'"text":', b'"text":"extra","text":'),
    good.replace(b'"sample"', b'"\\ud800"'),
    b'{"candidates":[]}', json.dumps({"candidates": [candidate] * 2}).encode(),
    good.replace(b'"model"', b'"user"'),
    good.replace(b'{"candidates"', b'{"promptFeedback":{"blockReason":"SAFETY"},"candidates"'),
    good.replace(b'"finishReason"', b'"missing"'),
    fixture(visible("partial"), "MAX_TOKENS"), fixture(visible("blocked"), "SAFETY"),
    fixture([]), fixture(visible("a") * 65), fixture([None]), fixture([{}]),
    fixture([{"text": 1}]), fixture([{"text": "a", "thought": 1}]),
    fixture([{"text": "a", "thought": True}]),
    fixture([{"text": "a", "functionCall": {}}]),
    fixture(visible("ok", "")), fixture(visible("foo", chr(64), "example.invalid")),
    fixture(visible("＠example")), fixture(visible("&#64;example")),
    fixture(visible("API_", "KEY=fiction")), fixture(visible("000-000-0000")),
    fixture(visible("a\x1bb")), fixture(visible("a\u202eb")), fixture(visible("\u200b")),
    fixture(visible("\ufe0f")), fixture(visible("\u2800")), fixture(visible("\u3164")),
    fixture(visible("&#27;visible")), fixture(visible("pass", "word = fixture")),
    fixture(visible("gho_fixture")), fixture(visible("safe", "\n", "bearer fixture")),
    fixture(visible(" \n   ")), fixture(visible("\x00")), fixture(visible("\r")),
]
ack = ["export", "reviewed:" + hashlib.sha256(b"sample").hexdigest()]
for index, raw in enumerate(invalid):
    assert render(raw, ["preview"]) is None, index
    assert render(raw, ack) is None, index
    for args in (["preview"], ack):
        sink = io.BytesIO()
        assert run(io.BytesIO(raw), sink, args) == 1 and not sink.getvalue(), index
assert render(good.ljust(LIMIT), ack) == b"sample"
assert render(good.ljust(LIMIT + 1), ack) is None
source = io.BytesIO(good.ljust(LIMIT * 2))
sink = io.BytesIO()
assert run(source, sink, ack) == 1 and not sink.getvalue()
assert source.tell() == LIMIT + 1
assert run(io.BytesIO(good), sink, ["export", "reviewed:" + "0"*64]) == 1
assert not sink.getvalue()
combined = fixture([{"text": "拒否", "thought": False},
                    {"text": "hidden fixture", "thought": True},
                    {"text": "。\n反対です。 "}])
assert run(io.BytesIO(combined), sink, ["preview"]) == 0
preview = json.loads(sink.getvalue())
assert preview["text"] == "拒否。\n反対です。 "
assert b"hidden" not in sink.getvalue()
sink = io.BytesIO()
assert run(io.BytesIO(combined), sink, ["export", "reviewed:" + preview["sha256"]]) == 0
assert sink.getvalue() == preview["text"].encode()
print(len(examples), "comparisons,", len(invalid), "rejections, digest and size checks passed")
