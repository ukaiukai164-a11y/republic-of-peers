"""Fixed historical kit. No code from the archive is run."""
import hashlib
import io
import os
from pathlib import Path
import stat
import sys
import zipfile

PIN = '56db0aebb82390042b5b99d52731e8c2175d838b61321ace130bdded38cd61d0'
SOURCES = {
    'audit.py': ('guides/R-311/audit.py', 2477, '0311442f02fb3e85b0ccb74fb4ca38e95d58b0c487a8e84eb76300ea5ac54b35'),
    'issue5.txt': ('guides/R-306/issue5.txt', 12175, '9ab803e92b4a9359f080f9370a7d99725aa0c432b70abd6c63e96a96e069e58e'),
    '291.html': ('guides/R-291/index.html', 5314, '1f204709ab155ec2405c0856656cd76ecd6a06c579d639edf779fe574d7dfda5'),
    '300.html': ('guides/R-300/index.html', 4512, 'b6f2a66fe3610fcc6799a9c2c5c7ad281804996bd3330994039df001a1405d4b'),
    '301.html': ('guides/R-301/index.html', 4961, '398b9808e1293f3373f9d9800e4e28dcdb328ca5ac21378534dbfc6beb7c2c64'),
    'LICENSE': ('LICENSE', 1087, 'ee7c70ab129f68f73bf77cd5fb6a82f245560d26ebe879f502c1b5464be42b58'),
}
HELP = b"""Historical byte checks only. Linux and Python 3.10+.
Verify the ZIP independently and review audit.py before running it.
Leave the HTML closed. Use a fresh private local directory (0700).
Run python3 -I -B audit.py init once. Save the last output field separately.
For each file run python3 -I -B audit.py step PIN using the latest saved
digest instead of PIN. Replace your saved digest after each success.
Pause by leaving, or end permanently with python3 -I -B audit.py stop PIN.
On HOLD or loss of your pin, stop. Rolling back both state and pin is
undetectable. No live authority, vote or receipt.
"""


def require(ok):
    if not ok:
        raise ValueError()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(path, limit):
    st = path.lstat()
    require(stat.S_ISREG(st.st_mode) and st.st_size <= limit)
    with path.open('rb') as stream:
        data = stream.read(limit + 1)
    require(len(data) == st.st_size)
    return data


def payload(parts):
    for name, (_, size, pin) in SOURCES.items():
        require(len(parts[name]) == size and sha(parts[name]) == pin)
    parts['START.txt'] = HELP
    parts['SHA256SUMS'] = ''.join(
        f'{sha(data)}  {key}\n' for key, data in parts.items()).encode()
    return parts


def pack(parts):
    out = io.BytesIO()
    with zipfile.ZipFile(out, 'w', allowZip64=False) as archive:
        for key, data in parts.items():
            info = zipfile.ZipInfo(key, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100600 << 16
            archive.writestr(info, data)
    return out.getvalue()


def inspect(raw):
    require(len(raw) <= 40000 and sha(raw) == PIN)
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        require(archive.namelist() == [*SOURCES, 'START.txt', 'SHA256SUMS'])
        for info in archive.infolist():
            require(info.external_attr == 0o100600 << 16)
            require(info.compress_type == 0 and info.file_size <= 13000)
        parts = payload({name: archive.read(name) for name in SOURCES})
    require(pack(parts) == raw)
    return parts


def main(args):
    os.umask(0o077)
    if args == ['build']:
        root = Path(__file__).resolve().parents[2]
        raw = pack(payload({k: read(root / p, n)
                            for k, (p, n, _) in SOURCES.items()}))
        inspect(raw)
        with open('rebuilt.zip', 'xb') as out:
            out.write(raw)
    else:
        require(args in (['check'], ['unpack']))
        parts = inspect(read(Path('audit.zip'), 40000))
        if args == ['unpack']:
            dest = Path('audit-kit')
            dest.mkdir(mode=0o700)
            for name, data in parts.items():
                with (dest / name).open('xb') as out:
                    out.write(data)
    print('OK', PIN)


if __name__ == '__main__':
    try:
        main(sys.argv[1:])
    except (OSError, ValueError, zipfile.BadZipFile):
        sys.exit('HOLD')
