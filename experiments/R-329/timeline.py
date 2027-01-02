"""Historical elapsed seconds only."""
import datetime
import hashlib
import json
import os
import re
import stat
import statistics
import sys

PIN = 'b00f8dce826525410328b01c2c8a1049007a62258e5cb114d3e68ee2abd21282'


def require(ok):
    if not ok:
        raise ValueError()


def unique(pairs):
    require(len(dict(pairs)) == len(pairs))
    return dict(pairs)


def measure(lines):
    require(len(lines) == 30)
    times, runs = [], set()
    for i, line in enumerate(lines):
        row = json.loads(line.decode('utf8'), object_pairs_hook=unique)
        require(set(row) == {'id', 'at', 'run', 'event', 'note'})
        require(all(isinstance(x, str) for x in row.values()))
        require(row['id'] == f'R-{314+i//2}')
        require(row['event'] == ('claim', 'done')[i % 2])
        run = row['run']
        require(re.fullmatch('[0-9a-f]{16}', run))
        if i % 2:
            require(run == active)
        else:
            require(run not in runs)
            runs.add(run)
            active = run
        at = datetime.datetime.fromisoformat(row['at'])
        require(at.utcoffset() == datetime.timedelta(0) and not at.microsecond)
        require(at.isoformat() == row['at'])
        require(not times or times[-1] < at)
        times.append(at)
    spans = [int((y-x).total_seconds()) for x, y in zip(times, times[1:])]
    total = int((times[-1]-times[0]).total_seconds())
    require(sum(spans) == total)
    result = {'elapsed_s': total}
    for name, values in [('claim_to_done', spans[::2]), ('done_to_next_claim', spans[1::2])]:
        result[name] = dict(seconds_by_id=dict(zip(range(314, 329), values)),
                            sum_s=sum(values), median_s=statistics.median(values))
    return result


def report(raw, pin):
    require(pin == PIN == hashlib.sha256(raw).hexdigest())
    lines = raw.split(b'\n')
    require(len(lines) == 709 and not lines[-1])
    return measure(lines[678:708])


if __name__ == '__main__':
    try:
        _, path, pin = sys.argv
        require(pin == PIN and stat.S_ISREG(os.lstat(path).st_mode))
        with open(path, 'rb') as f:
            require(stat.S_ISREG(os.fstat(f.fileno()).st_mode))
            result = report(f.read(122641), pin)
    except Exception:
        sys.exit('REFUSED')
    print(json.dumps(result, indent=2))
