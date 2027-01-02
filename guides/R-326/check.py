"""Run locally with the public reference ZIP as sole argument."""
import io
import sys
import warnings
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify as v

with open(sys.argv[1], 'rb') as f:
    raw = f.read(35740)
size = v.verify(raw)
with zipfile.ZipFile(io.BytesIO(raw)) as src:
    entries = [(i.filename, src.read(i), i.external_attr) for i in src.infolist()]
first, *rest = sorted(entries, key=lambda row: not row[1])
p, data, attr = first


def pack(rows):
    out = io.BytesIO()
    with zipfile.ZipFile(out, 'w') as z:
        z.comment = v.COMMIT.encode()
        for name, content, mode in rows:
            entry = zipfile.ZipInfo(name)
            entry.create_system = 3 if mode > 16 else 0
            with warnings.catch_warnings():
                warnings.simplefilter('ignore', UserWarning)
                z.writestr(entry, content, compress_type=8)
            entry.external_attr = mode
    return out.getvalue()


def refuse(fn, value):
    try:
        fn(value)
    except (ValueError, zipfile.BadZipFile):
        return
    raise RuntimeError('unexpected acceptance')


if v.contents(pack(entries)) != size:
    raise RuntimeError('fixture baseline failed')
cases = [rest, entries + [('extra', b'a', 0)], [rest[0]] + rest]
for name in ('../x', '/x', 'x\\y', 'prefix/' + p, 'a//b'):
    cases.append([(name, data, attr)] + rest)
for mode in (0o100755, 0o120777, 0o010600):
    cases.append([(p, data, mode << 16)] + rest)
for body in (data + b'!', bytes(131073), bytes(90000)):
    cases.append([(p, body, attr)] + rest)
for case in cases:
    damaged = pack(case)
    refuse(v.contents, damaged)
    refuse(v.verify, damaged)
for damaged in (raw[:-1], raw + b'x', raw[:100] + bytes([raw[100] ^ 1]) + raw[101:],
                bytes(35740), pack(entries)):
    refuse(v.verify, damaged)
print(size, 'bytes,', len(cases), 'logical mutations and 5 container refusals')
