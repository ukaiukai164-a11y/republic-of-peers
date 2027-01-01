"""Independent literal fixture and expected reference. No provider data."""
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
import handoff as h

if not __debug__:
    raise SystemExit("Run without optimization")

REFERENCE = "bb2365a8b78cd2a42a3cc9aa96acd2a4184d7e33b73cee610f63eec6e7f37fa5"
ANSWER = b"Fictional response: I decline. I disagree with adding a legend."
ACK = "reviewed:" + sha256(ANSWER).hexdigest()
request = dict(authorization="fixture-grant-1", repository="fiction/demo",
               issue_id="issue-17", version="revision-1", main="a"*40, work="b"*40,
               event_id="label-event-7", run_id="job-3", attempt="1",
               trigger="issues.labeled:demo-review", model="offline-model",
               title="Map legend", body="Should the imaginary map include a legend?",
               constitution_excerpt="Allow dissent.", declaration_excerpt="Participation is optional.",
               reviewer_prompt="Review the fictional question. You may decline.",
               output="local-review-only")
wire = json.dumps({k: v.encode().hex() for k, v in request.items()},
                  sort_keys=True, separators=(",", ":")).encode()
raw = (b'{"candidates":[{"content":{"parts":[{"text":"Fictional response: I decline."},'
       b'{"text":" I disagree with adding a legend."}],"role":"model"},"finishReason":"STOP"}]}')


def run(root, before=h.BEFORE, after=h.AFTER, response=raw, ack=ACK, final=h.FINAL):
    return h.handoff(root, before, after, response, lambda preview: ack, lambda: final)


with TemporaryDirectory() as root:
    answer, record = run(root)
    assert answer == ANSWER and h.verify(answer, record, REFERENCE)
    assert run(root) is None

assert json.loads(record) == {
    "status": "fictional-local-export-v1",
    "answer": sha256(b"R240/v1/answer\0"+ANSWER).hexdigest(),
    "response": sha256(b"R240/v1/response\0"+raw).hexdigest(),
    "request": sha256(b"R240/v1/request\0"+wire).hexdigest(),
}
assert sha256(b"R240/v1/receipt\0"+record).hexdigest() == REFERENCE
swapped = b"Fictional response: different text."
assert not h.verify(swapped, record, REFERENCE)
assert not h.verify(swapped, h.receipt(h.gate.APPROVED, raw, swapped), REFERENCE)
assert not h.verify(answer, record.replace(b"local", b"other"), REFERENCE)
assert not h.verify(answer, record, "0"*64)

assert not h.verify(answer, h.receipt(h.gate.APPROVED, raw + b" ", answer), REFERENCE)
other = replace(h.gate.APPROVED, authorization=b"other")
assert not h.verify(answer, h.receipt(other, raw, answer), REFERENCE)
cases = [
    dict(before=replace(h.BEFORE, request=other)),
    dict(before=replace(h.BEFORE, grant_live=None)),
    dict(final=replace(h.FINAL, grant_live=False)),
    dict(final=replace(h.FINAL, main_paused=True)),
    dict(final=replace(h.FINAL, paid_path_excluded=None)),
    dict(final=replace(h.FINAL, request=other)),
    dict(final=None),
    dict(before=replace(h.BEFORE, main_paused=True)),
    dict(before=replace(h.BEFORE, paid_path_excluded=None)),
    dict(before=replace(h.BEFORE, request=replace(h.gate.APPROVED, body=b"changed"))),
    dict(after=replace(h.AFTER, work_paused=True)),
    dict(response=raw[:-1]), dict(response=raw+b" "), dict(response=b"x"*32769),
    dict(response=raw.replace(b"decline", b"accept")),
    dict(ack=None), dict(ack=""), dict(ack="reviewed:"+"0"*64),
    dict(final=replace(h.FINAL, consent_live=False)),
    dict(final=replace(h.FINAL, work_paused=True)),
    dict(final=replace(h.FINAL, free_credit=None)), dict(final=h.AFTER),
]
for i, options in enumerate(cases):
    with TemporaryDirectory() as root:
        assert run(root, **options) is None, i
        if "before" not in options:
            assert run(root) is None, i
with TemporaryDirectory() as root:
    def revoke():
        marker, = Path(root).iterdir()
        marker.write_bytes(b"damaged")
        return h.FINAL

    assert h.handoff(root, h.BEFORE, h.AFTER, raw, lambda p: ACK, revoke) is None
    assert run(root) is None

with TemporaryDirectory() as root:
    h.REFERENCE = "0" * 64
    assert run(root) is None
    h.REFERENCE = REFERENCE
    assert run(root) is None

print("One fictional export, exact receipt, six verification failures,",
      len(cases), "blocked handoffs and replay checks passed.")
