import sys
import tempfile
import time
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import panel as p

now = int(time.time())
rows = [[str(now), '40', '25', '10'], [str(now), '65', '30', '15']]
hold = (p.HOLD, '')
with tempfile.TemporaryDirectory() as d:
    def act(a, name='one', r=rows, full=True, consent=True):
        return p.perform(d, name, a, r, full, consent)

    p.require(not list(Path(d).iterdir()))
    p.require(act('init') == ('unused', ''))
    p.require(act('release', full=False) == hold)
    p.require(act('release', consent=False) == hold)
    for bad in ([], rows*5, [['', '4', '1', '1']], [[str(now-120), '9', '1', '1']],
                rows + [[str(now), '20', '10', '10']]):
        p.require(act('release', r=bad) == hold)
    state, prompt = act('release')
    p.require(state == 'spent-unknown written' and len(prompt.encode()) == 1732)
    p.require(act('release') == hold and act('status') == (state, ''))
    p.require(act('withdraw') == ('spent-unknown withdraw written', ''))
    for stop in ['pause', 'withdraw', 'decline']:
        p.require(act('init', stop)[0] == 'unused')
        p.require(act(stop, stop) == (stop, ''))
        p.require(act('release', stop) == hold)
    original = p.invoke

    def fault(parent, name, action, data=b''):
        result = original(parent, name, action, data)
        if action == 'status' and name == 'lost':
            raise OSError('synthetic error')
        if action == 'release' and name == 'changed':
            return result + b'x'
        return result

    for case in ['lost', 'changed']:
        act('init', case)
        with patch.object(p, 'invoke', fault):
            p.require(act('release', case) == hold)
        p.require(act('status', case)[0] == state and act('release', case) == hold)
    act('init', 'unknown')
    Path(d, 'unknown', 'spent-unknown').touch()
    p.require(act('status', 'unknown') == ('spent-unknown', ''))
    p.require(act('release', 'unknown') == hold)
    with patch.object(p, 'CODE', '0'*64):
        p.require(act('status') == hold)
    p.require(act('init', '../outside') == hold)
    p.require(all(f.stat().st_size == 0 for f in Path(d).glob('*/*')))
    print('Real process handoff, seven input holds, stops, replay, unknown, readback and drift passed')
