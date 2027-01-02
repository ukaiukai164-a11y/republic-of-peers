"""One fixed file per step. Linux, private working directory."""
import fcntl
import hashlib
import os
import stat
import sys
import tempfile

FILES = [(306, 12175, '9ab803e92b4a9359f080f9370a7d99725aa0c432b70abd6c63e96a96e069e58e'),
         (291, 5314, '1f204709ab155ec2405c0856656cd76ecd6a06c579d639edf779fe574d7dfda5'),
         (300, 4512, 'b6f2a66fe3610fcc6799a9c2c5c7ad281804996bd3330994039df001a1405d4b'),
         (301, 4961, '398b9808e1293f3373f9d9800e4e28dcdb328ca5ac21378534dbfc6beb7c2c64')]
STATE = '.progress'


def require(ok):
    if not ok:
        raise ValueError()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(name, limit):
    info = os.lstat(name)
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1)
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, 'rb') as stream:
        st = os.fstat(fd)
        require(os.path.samestat(info, st) and st.st_size <= limit)
        data = stream.read(limit + 1)
        require(len(data) == st.st_size)
        return data


def record(i, status):
    total = sum(row[1] for row in FILES[:i])
    return f'R311-v1 {status} {i} {total}\n'.encode()


def run(args):
    folder = os.open('.', os.O_DIRECTORY | os.O_RDONLY)
    st = os.fstat(folder)
    require(st.st_uid == os.getuid() and stat.S_IMODE(st.st_mode) == 0o700)
    fcntl.flock(folder, fcntl.LOCK_EX | fcntl.LOCK_NB)
    if args == ['init']:
        require(not os.path.lexists(STATE))
        data = record(0, 'ready')
    else:
        require(len(args) == 2 and args[0] in ('step', 'stop'))
        old = read(STATE, 128)
        require(digest(old) == args[1])
        i = next(j for j in range(4) if old == record(j, 'ready'))
        if args[0] == 'stop':
            data = record(i, 'stopped')
        else:
            number, size, expected = FILES[i]
            name = 'issue5.txt' if i == 0 else f'{number}.html'
            raw = read(name, size)
            require(len(raw) == size and digest(raw) == expected)
            data = record(i + 1, 'complete' if i == 3 else 'ready')
    with tempfile.NamedTemporaryFile(dir='.', delete=False) as tmp:
        tmp.write(data)
        tmp.flush()
        os.fsync(tmp.fileno())
    os.replace(tmp.name, STATE)
    os.fsync(folder)
    print(data.decode().strip(), digest(data))


if __name__ == '__main__':
    try:
        run(sys.argv[1:])
    except (ValueError, OSError, StopIteration):
        sys.exit('HOLD')
