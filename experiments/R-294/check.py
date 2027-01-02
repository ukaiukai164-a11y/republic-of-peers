"""Synthetic checks. Only totals leave the harness."""
import io
import json
import sys
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from response import digest, extract, simulate


def fixture(*parts, **opts):
    c = dict(content=dict(role="model", parts=list(parts)), finishReason="STOP",
             index=0, safetyRatings=[dict(category="sample", probability="LOW", blocked=False)])
    c.update(opts)
    return dict(candidates=[c], modelVersion="synthetic", responseId="sample",
                usageMetadata=dict(totalTokenCount=12), promptFeedback=dict(safetyRatings=[]))


def raw(obj):
    return json.dumps(obj, ensure_ascii=False).encode()


def legacy(data):
    return data["candidates"][0]["content"]["parts"][0]["text"].strip()


def tests():
    a, b = dict(text=" No"), dict(text=".\n反対です。 ")
    hidden = dict(text="hidden", thought=True, thoughtSignature="YWJj")
    answer = " No.\n反対です。 ".encode()
    empty, mention = dict(text="  "), dict(text="@example")
    for parts, first, result in [
        ([a, b], "No", answer), ([hidden, a, b], "hidden", answer),
        ([empty], "", None), ([mention], "@example", None)
    ]:
        assert legacy(fixture(*parts)) == first
        assert extract(raw(fixture(*parts))) == (None if result is None else (result, digest(result)))
    assert extract(raw(fixture(dict(a, thought=False, thoughtSignature="YWJj"), b)))[0] == answer
    safe = fixture(a)
    bad = [b"", b"\xff", b"{", b" "*65537, b'{"a":1,"a":2}',
           raw(safe).replace(b'"index": 0', b'"index": 1, "index": 0'),
           raw(dict(safe, candidates=safe["candidates"]*2)),
           raw(dict(safe, promptFeedback=dict(blockReason="SAFETY"))),
           raw(dict(safe, unknown=True)), raw(fixture(a, finishReason="MAX_TOKENS")),
           raw(fixture(a, safetyRatings=[dict(blocked=True)])), raw(fixture(hidden)),
           raw(fixture(*([a]*129))), raw(fixture(a, index=False))]
    for part in [dict(a, functionCall={}), dict(functionCall={}), dict(a, thought=1),
                 dict(a, thoughtSignature="!"), dict(a, extra=0), dict(text=None)]:
        bad.append(raw(fixture(part)))
    for x, y in [("＠", "person"), ("api_", "key=value"), ("gh", "p_example"),
                 ("a", "\u202e"), ("x", "\0"), ("", "界"*3000), (" ", "\n")]:
        bad.append(raw(fixture(dict(text=x), hidden, dict(text=y))))
    for sample in bad:
        assert extract(sample) is None
    cases = 0
    request = b"fictional public fixture"
    for phase, data in [("send", request), ("publish", answer)]:
        pin = dict(case="A", event="E", run="R", scope="public-fixed", request=digest(request),
                   destination=phase+"-fixture", phase=phase, hash=digest(data))
        proof = dict(main_pause=False, work_pause=False, attempt=1, checked=99, expires=120,
                     consent=True, free=True, independent=True, approved=True, prior_spend=True,
                     dispatch=True, common_once=True, binding=pin, replay=False)
        if phase == "send":
            proof.update(private_return=True)
        else:
            proof.update(reviewed=digest(answer), review_destination=pin["destination"])
        def check(obs=pin, p=proof, payload=data):
            return simulate(phase, pin, obs, p, 100, payload)
        assert check() == "FIXTURE_ONLY"
        for key in proof:
            assert check(p={k:v for k,v in proof.items() if k != key}) == "HOLD"
            cases += 1
        for change in [dict(main_pause=True), dict(work_pause=True), dict(attempt=2),
                       dict(checked=-20), dict(checked=101), dict(expires=100), dict(replay=True),
                       dict(consent=False), dict(common_once=False), dict(independent=False),
                       dict(binding=dict(pin, phase="other"))]:
            assert check(p=dict(proof, **change)) == "HOLD"
            cases += 1
        for key in pin:
            assert check(obs=dict(pin, **{key:"changed"})) == "HOLD"
            cases += 1
        assert check(payload=data+b".") == "HOLD"
        cases += 1
    return len(bad), cases


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Checks require assertions")
    sink = io.StringIO()
    with redirect_stdout(sink), redirect_stderr(sink):
        rejected, holds = tests()
    assert not sink.getvalue()
    print("4 legacy defects, 1 signature case,", rejected, "parser holds, 2 synthetic matches,", holds, "phase holds")
