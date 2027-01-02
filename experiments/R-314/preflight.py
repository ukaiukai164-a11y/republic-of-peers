"""Offline fixed fixture. No transport, credentials or publication path."""
from hashlib import sha256
import json
from pathlib import Path
import runpy

parser = Path(__file__).resolve().parents[1] / 'R-294/response.py'
if sha256(parser.read_bytes()).hexdigest() != 'cc61ff591270e47a5378791670e56e3f1a9a139ee1c612c6688cfbce733a3d70':
    raise ValueError('HOLD')
extract = runpy.run_path(str(parser))['extract']

PINS = (
    'fea69a84b8eb17d770a81a15d2f704f260e8d5fe92aff6acb5111fada6cf7c6f',
    '11de58c4fe977000850185f201a2825164ac333f8235f50639b7a320a9aa2f78',
    '4bff5b5650d76498c472eba87d9e1136f9e0aef0265ed773624bdd1241e54eef',
    '4bb086ec04b4f458f98d8bdaaf59eb47998929fac28c685702da70c80fb2feaf')
MARK = 'Reservation only. No delivery confirmed. Do not retry. fixture-case-A'
TARGET = dict(repo='fixture/repo', number=41, issue_id='fixture-I', kind='issue',
              open=True, locked=False, labels=['gemini-review'], revision='fixture-v1')
EVENT = dict(action='labeled', actor='fixture-operator', trigger='fixture-operator',
             label='gemini-review', run='fixture-run', attempt=1, issue=TARGET)
PROOF = dict(main='7d92ab68d73c2c119d2087dfefc863af4f2f317e', work='fixture-frozen',
             workflow='fixture-reviewed', model='gemini-helium', serial=True,
             first_label=True, timeline_complete=True, main_pause=False,
             work_pause=False, prior_spend='fixture-case-A', independent_readback=True,
             consent=True, free_only=True, budget_ok=True, private_return=True,
             sole_route=True, reservation_approved=True, no_retry=True)
COMMENT = dict(id='fixture-comment', issue='fixture-I', app='fixture-app',
               body=MARK, edited=False)


def same(a, b):
    return json.dumps(a, sort_keys=True, allow_nan=False) == json.dumps(b, sort_keys=True)


def fresh(obs, phase):
    if type(obs) is not dict:
        return False
    now, seen = obs.get('now'), obs.get('observed')
    if type(now) is not int or type(seen) is not int:
        return False
    expected = dict(now=now, observed=seen, event=EVENT, live=TARGET, proof=PROOF,
                    comments=[COMMENT] if phase else [], phase=phase)
    if not (1000 <= seen <= now < 2200 and now - seen < 120):
        return False
    for obj in (obs['event']['issue'], obs['live']):
        if tuple(sha256(obj[k].encode()).hexdigest() for k in
                 ('title', 'body')) != PINS[:2]:
            return False
    cleaned = json.loads(json.dumps(obs))
    for obj in (cleaned['event']['issue'], cleaned['live']):
        del obj['title'], obj['body']
    return same(cleaned, expected)


class Fixture:
    def __init__(self):
        self.spent = False
        self.trace = []

    def try_once(self, inputs=None, before=None, created=None, after=None,
                 response=None, *, enabled=False):
        if enabled is not True or self.spent:
            return 'HOLD'
        self.spent = True
        try:
            if type(inputs) is not tuple or len(inputs) != 4:
                return 'HOLD'
            if tuple(sha256(x.encode()).hexdigest() for x in inputs) != PINS:
                return 'HOLD'
            if not fresh(before, 0):
                return 'HOLD'
            self.trace.append('mock-reserve')
            if not same(created, COMMENT) or not fresh(after, 1):
                return 'HOLD'
            if after['observed'] <= before['now']:
                return 'HOLD'
            self.trace.append('mock-inference')
            result = extract(response)
            if result and sha256(result[0]).hexdigest() == result[1]:
                return 'FIXTURE_PRIVATE_REVIEW_ONLY'
        except (TypeError, KeyError, ValueError, AttributeError, RecursionError):
            pass
        return 'HOLD'
