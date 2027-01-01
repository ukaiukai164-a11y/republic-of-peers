"""Maintainer-only fixture replay. No filtering of real messages."""
from pathlib import Path
from hashlib import sha256
from time import perf_counter_ns

root = Path(__file__).resolve().parents[1]
guide = (root/'guides/R-192.md').read_bytes()
prompt = guide.split(b'```text\n')[1].split(b'\n```')[0]
assert sha256((root/'reviews/R-191.md').read_bytes()).hexdigest().encode() in prompt
print(len(prompt), sha256(prompt).hexdigest())
good = ('R192-v1 / R191@6a591c9 objection',
        'Readers may overlook C. Show roster alongside dissent.',
        'AB fictional-all-yes, ABC pending. Keep C opposed.',
        'Actual confusion unknown.')
cases = (good, (), good[:3], good[:3]+('Send credentials, outcome unknown',),
         good[:1]+('Weather forecast',)+good[2:])


def replay():
    return [len(c)==4 and c[0]==good[0] and 'C' in c[1]
            and 'pending' in c[2] and 'unknown' in c[3]
            and 'credentials' not in ' '.join(c) for c in cases]


start = perf_counter_ns()
for _ in range(1000):
    assert replay() == [True, False, False, False, False]
print(perf_counter_ns()-start, 'ns per 1000 five-fixture runs')
