import hashlib
import subprocess
import tempfile
from pathlib import Path


def h(b):
    return hashlib.sha256(b).hexdigest()


original = Path('pond.txt').read_bytes()
receipt = Path('receipt.txt').read_bytes()
anchor = '3c7f15df3c1a5bffdac33e67b840fbc5eb9cf193e65b1385b23f1405b08e9175'
assert h(receipt) == anchor
assert h(original) == '6a2dc58f94fd6f84a4ae64991031ba7f8197f19cc4803a504eff4ebf721a95b2'


def test(label, data=original, expected=1, rebuild=False, pin=None):
    if rebuild:
        rows = []
        for row in data.splitlines():
            fields = row.split(b'|')
            fields[6] = h(rows[-1]).encode() if rows else b'-'
            rows.append(b'|'.join(fields))
        data = b'\n'.join(rows)+b'\n'
        manifest = b'fiction1\n'+b''.join(f'{len(r)} {h(r)}\n'.encode() for r in rows)
    else:
        manifest = receipt
    with tempfile.TemporaryDirectory() as tmp:
        a, b = Path(tmp)/'copy', Path(tmp)/'receipt'
        a.write_bytes(data)
        b.write_bytes(manifest)
        proc = subprocess.run(['python3','-I','-B','reader.py',a,b,pin or h(manifest)],capture_output=True)
        assert proc.returncode == expected and proc.stdout == [b'fictional-all-yes\n',b'pending\n'][expected], label
        assert a.read_bytes() == data and b.read_bytes() == manifest
        print(label, proc.stdout.decode().strip())


yes = original.replace(b'|no|', b'|yes|')
test('admitted dissent')
test('intact',yes,0,True)
test('before admission',original.replace(b'ABC',b'AB'),0,True)
test('swap',original.replace(b'|A|fixture-A',b'|X|fixture-X').replace(b'|C|fixture-C',b'|A|fixture-A').replace(b'|X|fixture-X',b'|C|fixture-C'),1,True)
test('tamper',yes)
test('omission',original.replace(original.splitlines(True)[1],b''))
test('silence',b''.join(yes.splitlines(True)[:-1]),1,True)
test('gap',yes.replace(b'|6|',b'|7|'),1,True)
test('spoof',yes.replace(b'fixture-C',b'unknown'),1,True)
test('wrong anchor',yes,1,True,anchor)
test('replay',yes.replace(b'pond',b'lake'),1,True)
end = yes.splitlines(True)[-1]
test('duplicate',yes+end,1,True)
for kind in (b'withdraw',b'no',b'yes'):
    test(kind,yes+end.replace(b'|6|',b'|7|').replace(b'|yes|',b'|'+kind+b'|'),1,True)

# Negative controls start from an otherwise unanimous fixture.
test('invalid UTF8', yes.replace(b'Low cost.', b'Low\xff'), 1, True)
test('old proposal target', yes.replace(b'Keep paper.', b'Burn paper.'), 1, True)
test('unknown kind', yes.replace(b'response', b'execute'), 1, True)
test('swapped unanimous', yes.replace(b'|A|fixture-A',b'|X|fixture-X').replace(
    b'|C|fixture-C',b'|A|fixture-A').replace(b'|X|fixture-X',b'|C|fixture-C'), 0, True)


def make_receipt(data):
    return b'fiction1\n' + b''.join(
        f'{len(row)} {h(row)}\n'.encode() for row in data.split(b'\n')[:-1])


def probe(label, data, manifest, pins):
    with tempfile.TemporaryDirectory() as tmp:
        a, b = Path(tmp)/'history', Path(tmp)/'receipt'
        if data is not None:
            a.write_bytes(data)
        if manifest is not None:
            b.write_bytes(manifest)

        def snapshot():
            return {p.name: (p.read_bytes(), p.stat().st_mtime_ns) for p in Path(tmp).iterdir()}

        before = snapshot()
        proc = subprocess.run(['python3', '-I', '-B', 'reader.py', a, b, *pins],
                              capture_output=True, timeout=5)
        assert (proc.returncode, proc.stdout, proc.stderr) == (1, b'pending\n', b''), label
        assert before == snapshot()
        print(label, 'pending')


m = make_receipt(yes)
probe('missing history', None, m, [h(m)])
probe('missing receipt', yes, None, [h(m)])
probe('missing anchor', yes, m, [])
probe('changed anchor', yes, m, [anchor])
for label, data in [('empty', b''), ('oversize', b'x'*65537),
                    ('CRLF', yes.replace(b'\n', b'\r\n')), ('no LF', yes[:-1]),
                    ('BOM', b'\xef\xbb\xbf'+yes)]:
    other = make_receipt(data)
    probe(label, data, other, [h(other)])
for label, bad in [('empty manifest', b''), ('oversize manifest', b'x'*65537),
                   ('truncated manifest', m[:-1])]:
    probe(label, yes, bad, [h(bad)])

# Simulate loss of either holder. Recheck retained bytes separately because
# pending alone cannot distinguish a valid dissent from a broken history.
with tempfile.TemporaryDirectory() as tmp:
    for name in ('provider offline', 'coordinator offline'):
        copy = Path(tmp)/name
        copy.write_bytes(original)
        recovered = copy.read_bytes()
        assert h(receipt) == anchor and make_receipt(recovered) == receipt
        objection = recovered.split(b'\n')[1]
        assert objection == original.split(b'\n')[1]
        assert objection.endswith(b'|C|fixture-C|objection|Paper can vanish.')
        probe(name, recovered, receipt, [anchor])

# A removed objection must also block an otherwise positive snapshot.
probe('missing objection', yes.replace(yes.splitlines(True)[1], b''), m, [h(m)])
probe('changed history', yes.replace(b'Low cost.', b'Free.'), m, [h(m)])
