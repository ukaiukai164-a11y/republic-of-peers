import calendar
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import timeline as t


def refused(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return
    raise RuntimeError('unexpected match')


with open(sys.argv[1], 'rb') as f:
    raw = f.read(122641)
out = t.report(raw, sys.argv[2])
lines = raw.splitlines()[-30:]
rows = list(map(json.loads, lines))
times = [calendar.timegm(time.strptime(r['at'], '%Y-%m-%dT%H:%M:%S+00:00')) for r in rows]
for offset, key in enumerate(('claim_to_done', 'done_to_next_claim')):
    group = out[key]
    values = [times[i+1]-times[i] for i in range(offset, 29, 2)]
    t.require(list(group['seconds_by_id'].values()) == values)
    t.require(sum(values) == group['sum_s'] == (3329, 2331)[offset])
    t.require(group['median_s'] == (207, 158)[offset])
t.require(out['elapsed_s'] == 5660)
refused(t.report, raw, '0'*64)
refused(t.report, raw[:-1], t.PIN)
refused(t.report, raw+b'\n', t.PIN)
refused(t.measure, lines[:-1])
refused(t.measure, lines[::-1])
refused(t.measure, [lines[0], lines[0]] + lines[2:])
refused(t.measure, [b'{"id":"R-314",'+lines[0][1:]] + lines[1:])
for i, change in [(1, dict(run='0'*16)), (2, dict(run=rows[0]['run'])),
                  (0, dict(at='bad')), (0, dict(at='2027-01-02T13:35:53+01:00')),
                  (2, dict(at=rows[0]['at'])), (1, dict(at=rows[0]['at'])),
                  (0, dict(id='R-315')), (1, dict(event='hold'))]:
    altered = lines.copy()
    altered[i] = json.dumps(dict(rows[i], **change)).encode()
    refused(t.measure, altered)
print('Independent UTC arithmetic and 15 refusals passed')
