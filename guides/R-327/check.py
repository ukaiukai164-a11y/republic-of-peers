"""Run from a trusted parent with a verified public sample."""
import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify as v

source = sys.argv[1]
v.verify(source, v.MANIFEST)
with tempfile.TemporaryDirectory() as directory:
    base = Path(directory)
    # Read only fixed public paths through the same guarded reader.
    with v.ExitStack() as stack:
        dirs, records = v.inventory(source, stack)
        for p, (length, digest) in v.FILES.items():
            prefix, sep, name = p.rpartition('/')
            data = v.read_one(dirs[prefix + sep], name, records[p], length)
            v.require(v.sha(data) == digest)
            target = base / 'copy' / p
            target.parent.mkdir(exist_ok=True, parents=True)
            target.write_bytes(data)
            target.chmod(0o700)
            os.utime(target, (1, 1))
    os.chdir(base)
    v.verify('copy', v.MANIFEST)
    count = 0

    def reject(pin=v.MANIFEST, early=True, root='copy'):
        global count
        with patch.object(v, 'read_one', wraps=v.read_one) as read:
            try:
                v.verify(root, pin)
            except (ValueError, OSError):
                if early and read.called:
                    raise RuntimeError('early guard failed')
                count += 1
                return
        raise RuntimeError('unexpected match')

    reject('0' * 64)
    reject(root='../copy')
    Path('alias').symlink_to('copy')
    reject(root='alias')
    extra = Path('copy/.unexpected')
    extra.touch()
    reject()
    extra.unlink()
    extra.mkdir()
    reject()
    extra.rmdir()
    path = Path('copy/README.md')
    path.rename('original')
    reject()
    path.symlink_to('../original')
    reject()
    path.unlink()
    os.mkfifo(path)
    reject()
    path.unlink()
    os.link('original', path)
    reject()
    path.unlink()
    raw = Path('original').read_bytes()
    path.write_bytes(raw + b'x')
    reject()
    path.write_bytes(bytes(len(raw)))
    reject(early=False)
    path.write_bytes(raw)
    v_original = v.inventory
    with patch.object(v, 'inventory', wraps=v.inventory) as scan:
        def replace(*args):
            ret = v_original(*args)
            os.replace('original', path)
            return ret
        scan.side_effect = replace
        reject(early=False)
    v.verify('copy', v.MANIFEST)
    print('Two locations, changed permissions and times, refusals', count)
