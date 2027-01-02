"""Synthetic only. Run from trusted work root."""
from copy import deepcopy
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import preflight as p

fields = Path('proposals/R-232.md').read_text(encoding='utf8').split('~~~')
inputs = (fields[1][1:-1], fields[3][1:-1],
          Path('CONSTITUTION.md').read_text(encoding='utf8')[:12000],
          Path('DECLARATION.md').read_text(encoding='utf8')[:8000])


def obs(i):
    target = dict(p.TARGET, title=inputs[0], body=inputs[1])
    return deepcopy(dict(phase=i, now=1010+i*10, observed=1009+i*10,
                         event=dict(p.EVENT, issue=deepcopy(target)), live=target,
                         proof=p.PROOF, comments=[p.COMMENT] if i else []))


def reply(*parts):
    return json.dumps(dict(candidates=[dict(finishReason='STOP', content=dict(
        role='model', parts=list(parts)))])).encode()


raw = reply(dict(thought=True, text='hidden'), dict(text='I '), dict(text='decline.'))
assert p.extract(raw)[0] == b'I decline.'
case = dict(enabled=True, inputs=inputs, before=obs(0), after=obs(1),
            created=p.COMMENT, response=raw)
f = p.Fixture()
assert f.try_once() == 'HOLD' and not f.trace
assert f.try_once(**case) == 'FIXTURE_PRIVATE_REVIEW_ONLY'
assert f.try_once(**case) == 'HOLD' and len(f.trace) == 2
counts = [0, 0, 0]


def hold(data, n):
    test = p.Fixture()
    assert test.try_once(**data) == 'HOLD' and len(test.trace) == n
    assert test.try_once(**case) == 'HOLD' and len(test.trace) == n
    counts[n] += 1


for i, stage in enumerate(('before', 'after')):
    for key in p.PROOF:
        x = deepcopy(case)
        x[stage]['proof'][key] = None
        hold(x, i)
    for key, value in [('attempt', 2), ('attempt', True), ('run', 'queued'),
                       ('actor', 'other'), ('action', 'edited')]:
        x = deepcopy(case)
        x[stage]['event'][key] = value
        hold(x, i)
    for key, value in [('body', 'edit'), ('kind', 'pr'), ('number', 42),
                       ('labels', []), ('title', 'change')]:
        x = deepcopy(case)
        x[stage]['live'][key] = value
        hold(x, i)
    for key, value in [('now', 2200), ('now', 1150), ('observed', 2000),
                       ('comments', [] if i else [p.COMMENT]),
                       ('comments', [p.COMMENT]*2)]:
        x = deepcopy(case)
        x[stage][key] = value
        hold(x, i)
for i in range(4):
    changed = list(inputs)
    changed[i] += '!'
    hold(dict(case, inputs=tuple(changed)), 0)
for marker in (None, dict(p.COMMENT, edited=True), dict(p.COMMENT, id='other')):
    hold(dict(case, created=marker), 1)
for result in (None, b'{}', reply(dict(text='@name')), reply(dict(text=' '))):
    hold(dict(case, response=result), 2)
print('private fixture 1, replay refused, holds by stage', counts)
