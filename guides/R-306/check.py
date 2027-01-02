"""Run from a trusted source root with the public inputs."""
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

script = Path(__file__).with_name('packet.py')
root = Path.cwd()


def call(folder, op, arg, ok=True):
    p = subprocess.run([sys.executable, '-I', '-B', 'packet.py', op, arg],
                       cwd=folder, capture_output=True, timeout=5)
    if ok:
        if p.returncode or p.stderr:
            raise RuntimeError('unexpected refusal')
    elif not p.returncode or p.stdout or p.stderr != b'HOLD\n':
        raise RuntimeError('unsafe result')
    return p.stdout


with tempfile.TemporaryDirectory() as tmp:
    a, b = Path(tmp) / 'a', Path(tmp) / 'b'
    for folder in (a, b):
        folder.mkdir()
        shutil.copyfile(script, folder / 'packet.py')
    pin = call(a, 'export', root).decode().strip()
    src = a / 'issue5.txt'
    dst = b / src.name
    shutil.copyfile(src, dst)
    original = src.read_bytes()
    call(a, 'export', root, False)
    src.unlink()
    if call(a, 'export', root).decode().strip() != pin or src.read_bytes() != original:
        raise RuntimeError('unstable')
    if call(b, 'read', pin) != original:
        raise RuntimeError('round trip')
    call(b, 'read', pin[:-1], False)
    call(b, 'read', '0'*64, False)
    dst.unlink()
    call(b, 'read', pin, False)
    head, x, y, z, w = original.rsplit(b'\n', 5)[:5]
    bad = [b'', original[:-1], original+b'x', b'\xff'+original[1:],
           original.replace(z, x, 1),
           original[:150]+b'!'+original[151:],
           b'\n'.join([head,y,x,z,w,b'']), b'\n'.join([head,x,y,x,y,b'']),
           original+x+b'\n', original.replace(x, b'{'*len(x))]
    for data in bad:
        dst.write_bytes(data)
        call(b, 'read', hashlib.sha256(data).hexdigest(), False)
    print(pin, len(original), 'bytes, deterministic export, isolated replay, 14 holds')
