"""Synthetic only. Run on Linux with Python 3.9+."""
import hashlib
import json
from pathlib import Path
import subprocess as s
import sys
import tempfile
import time

cmd = [sys.executable, '-I', '-B', str(Path(__file__).with_name('handoff.py').resolve())]
now = int(time.time())
sample = dict(consent=True, scope='issue5-local-once', count=2,
              windows=[[1, now, 25, 20, 4], [2, now, 75, 30, 5]])


def encode(item):
    return json.dumps(item).encode() + b'\n'


def expect(ok):
    if not ok:
        raise RuntimeError('unexpected result')


with tempfile.TemporaryDirectory() as d:
    def call(action, name, success=True, data=b'', output=s.PIPE):
        p = s.run(cmd + [action, name], input=data, cwd=d, stdout=output, stderr=s.PIPE)
        expect((p.returncode == 0) == success)
        expect(p.stderr == (b'' if success else b'HOLD\n'))
        if not success:
            expect(not p.stdout)
        return p.stdout

    good = encode(sample)
    call('init', 'one')
    for change in [dict(consent=False), dict(scope='other'), dict(count=1),
                   dict(windows=[]), dict(windows=None)] + [
                       dict(windows=[sample['windows'][0], row]) for row in
                       [[2, now-120, 99, 1, 1], [2, now+500, 99, 1, 1],
                        [1, now, 99, 1, 1], [2, now, 50, 45, 5],
                        [2, now, 50, 45, 6], [2, now, 50, 1, 0],
                        [2, now, None, 1, 1], [2, now, True, 1, 1]]]:
        call('release', 'one', False, encode({**sample, **change}))
    for bad in [b'', b'{"consent":false,' + good[1:], b'x'*2049]:
        call('release', 'one', False, bad)
    expect(call('status', 'one') == b'unused\n')
    jobs = [s.Popen(cmd + ['release', 'one'], cwd=d, stdin=s.PIPE,
                    stdout=s.PIPE, stderr=s.PIPE) for _ in range(2)]
    for job in jobs:
        job.stdin.write(good)
        job.stdin.flush()
    results = [j.communicate(timeout=10) for j in jobs]
    expect(sorted(j.returncode for j in jobs) == [0, 1])
    expect((b'', b'HOLD\n') in results)
    expect(hashlib.sha256(b''.join(o for o, _ in results)).hexdigest() ==
           '94ffd278e232dfa72a4b0d0cfc8a1221f66bcdc4f351085d1cbad18644070736')
    call('withdraw', 'one')
    expect(call('status', 'one') == b'spent-unknown withdraw written\n')
    call('release', 'one', False, good)
    call('init', 'one', False)
    call('init', 'fail')
    with open('/dev/full', 'wb') as sink:
        call('release', 'fail', False, good, sink)
    expect(call('status', 'fail') == b'spent-unknown\n')
    call('release', 'fail', False, good)
    for stop in ('pause', 'decline', 'withdraw'):
        call('init', stop)
        call(stop, stop)
        call('release', stop, False, good)
        expect(call('status', stop).strip() == stop.encode())
    expect(all(p.stat().st_size == 0 for p in Path(d).glob('*/*')))
    print('16 input refusals, one concurrent winner, failed write spent, replay and stops passed')
