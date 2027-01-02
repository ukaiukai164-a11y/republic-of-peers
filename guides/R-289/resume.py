"""One local historical paper prompt per deliberate invocation. POSIX only."""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import time

SOURCE = '03206af7e707c634e664240878aa7f231d214cc9ab55124e9406d4e7edcf4791'
STATE = Path('bookmark.json')


def require(ok):
    if not ok:
        raise ValueError


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(obj):
    return (json.dumps(obj, separators=(',', ':')) + '\n').encode()


def read(path, limit):
    require(not path.is_symlink() and path.is_file())
    with path.open('rb') as stream:
        raw = stream.read(limit + 1)
    require(len(raw) <= limit)
    return raw


def save(state):
    raw = encode(state)
    with tempfile.NamedTemporaryFile(dir='.', delete=False) as out:
        out.write(raw)
        out.flush()
        os.fsync(out.fileno())
    os.replace(out.name, STATE)
    os.fsync(lock)
    require(read(STATE, 512) == raw)
    print(digest(raw), state[-1], flush=True)


def source():
    raw = read(Path('R-220.md'), 5376)
    require(len(raw) == 5376 and digest(raw) == SOURCE)
    return raw.decode().splitlines()


def main(action, *args):
    if action == 'opt-in':
        require(not os.path.lexists(STATE))
        source()
        floor, windows, cap = map(int, args)
        require(0 <= floor < 100 and 1 <= windows <= 8 and 1 <= cap <= 4)
        save([SOURCE, floor, windows, cap, 0, 0, 'ready'])
        return

    pin, = args
    raw = read(STATE, 512)
    require(digest(raw) == pin)
    state = json.loads(raw)
    ref, floor, windows, cap, used, last, mode = state
    require(raw == encode(state) and ref == SOURCE)
    require(all(type(x) is int for x in state[1:6]))
    require(0 <= floor < 100 and 1 <= windows <= 8 and 0 <= used < cap <= 4)
    require(last >= 0 and mode in ('ready', 'paused'))
    require(last > 0 or (used == 0 and mode == 'ready'))
    if action == 'stop':
        save(state[:-1] + ['stopped'])
        return

    require(action == ('renew' if mode == 'paused' else 'next'))
    lines = source()
    data = sys.stdin.buffer.read(513)
    require(len(data) <= 512)
    reading = json.loads(data)
    require(type(reading) is list and len(reading) == windows + 1)
    require(all(type(x) is int for x in reading))
    at, *levels = reading
    require(last < at and 0 <= time.time() - at < 120)
    require(all(0 <= x <= 100 for x in levels))
    if min(levels) <= floor:
        save(state[:5] + [at, 'paused'])
        return
    save(state[:4] + [used + 1, at, 'finished' if used + 1 == cap else 'ready'])
    require(0 <= time.time() - at < 120)
    print('Historical Issue 5 / paper only / decline freely')
    print(*lines[25:29], lines[29 + used], sep='\n')


if __name__ == '__main__':
    try:
        folder = os.stat('.')
        require(folder.st_uid == os.getuid() and folder.st_mode & 0o077 == 0)
        lock = os.open('.', os.O_RDONLY)
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        main(*sys.argv[1:])
    except (OSError, TypeError, ValueError, RecursionError):
        sys.exit('Hold. Check the independent checkpoint, input and private folder.')
