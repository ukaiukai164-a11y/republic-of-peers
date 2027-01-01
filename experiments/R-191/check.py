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
