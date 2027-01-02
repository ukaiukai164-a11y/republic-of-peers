"""Fixed Issue 5 historical edition. Standard library only."""
from hashlib import sha256
from pathlib import Path
import json
import sys

PARTS = [
    ('guides/R-220.md', 5376, '03206af7e707c634e664240878aa7f231d214cc9ab55124e9406d4e7edcf4791'),
    ('proposals/R-297.md', 3287, 'e361374e57f8bdbb6897232fd415ad82e4247616755d53a103480441c801575d'),
    ('decisions/R-298.md', 2728, '390a862218479b5046b74b95920f6c8d4c25369a4a6a8f1302ab5a8b12fab122'),
    ('645', 106, 'b6e01c6d6d92bd1fa6f3f65a23434f991b0c3d93b12912b3bfdd2d4927e90e40'),
    ('646', 232, '6f9259d53f5d231f0a5a938a0c1b98769a9b298b521a63c3526238ae4804c4c7'),
    ('647', 106, 'bafaad1800a7213404528ab0017249876dceb53dd32a3151512403da0f0f2ff9'),
    ('648', 263, '79282b0f60812ae07c80143602826594acf08a9dae4110263c58e97317bae614'),
]
MAGIC = b'R306/1 | Issue 5 historical paper exercise | no receipt or current authority\n'
SIZE = len(MAGIC) + sum(size for _, size, _ in PARTS)


def require(ok):
    if not ok:
        raise ValueError()


def read(path, limit):
    require(path.is_file() and not path.is_symlink())
    with path.open('rb') as f:
        return f.read(limit + 1)


def verify(data, pin):
    require(len(data) == SIZE and data.startswith(MAGIC))
    require(sha256(data).hexdigest() == pin)
    pos = len(MAGIC)
    runs = {}
    for i, (name, size, digest) in enumerate(PARTS):
        part = data[pos:pos+size]
        pos += size
        require(sha256(part).hexdigest() == digest)
        if i >= 3:
            row = json.loads(part)
            case = 'R-297' if i < 5 else 'R-298'
            require(row['id'] == case)
            if i % 2:
                require(row['event'] == 'claim' and case not in runs)
                runs[case] = row['run']
            else:
                require(row['event'] == 'done' and runs.pop(case) == row['run'])
    require(not runs and pos == len(data))


def export(root):
    docs = [read(root / path, size) for path, size, _ in PARTS[:3]]
    log = root / 'work/events.jsonl'
    require(log.is_file() and not log.is_symlink())
    with log.open('rb') as f:
        for n in range(1, 649):
            line = f.readline(8193)
            require(len(line) <= 8192 and line.endswith(b'\n'))
            if n >= 645:
                docs.append(line)
    data = MAGIC + b''.join(docs)
    pin = sha256(data).hexdigest()
    verify(data, pin)
    with open('issue5.txt', 'xb') as f:
        f.write(data)
    print(pin)


def main(args):
    if len(args) == 2 and args[0] == 'export':
        export(Path(args[1]))
    elif len(args) == 2 and args[0] == 'read':
        data = read(Path('issue5.txt'), SIZE)
        verify(data, args[1])
        sys.stdout.buffer.write(data)
    else:
        raise ValueError()


if __name__ == '__main__':
    try:
        main(sys.argv[1:])
    except (ValueError, OSError, KeyError):
        sys.exit('HOLD')
