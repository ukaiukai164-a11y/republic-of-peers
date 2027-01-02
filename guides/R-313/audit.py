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
STATE = '.audit313'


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


def record(flags, stopped=False):
    require(len(flags) == 4 and set(flags) <= set('PVS'))
    status = 'ready' if 'P' in flags else ('partial' if 'S' in flags else 'complete')
    if stopped:
        status = 'stopped'
    sizes = [row[1] if f == 'V' else 0 for row, f in zip(FILES, flags)]
    fields = ' '.join(f'{r[0]}={f}/{n}' for r, f, n in zip(FILES, flags, sizes))
    return f'R313-v1 {status} {flags} {fields} {flags.count("V")} {sum(sizes)}\n'.encode()


def run(args):
    folder = os.open('.', os.O_DIRECTORY | os.O_RDONLY)
    st = os.fstat(folder)
    require(st.st_uid == os.getuid() and stat.S_IMODE(st.st_mode) == 0o700)
    fcntl.flock(folder, fcntl.LOCK_EX | fcntl.LOCK_NB)
    if args == ['init']:
        require(not os.path.lexists(STATE))
        data = record('PPPP')
    else:
        stop = len(args) == 2 and args[0] == 'stop'
        require(stop or (len(args) == 3 and args[0] in ('check', 'skip')))
        old = read(STATE, 128)
        require(digest(old) == args[-1])
        fields = old.decode('ascii').split()
        require(len(fields) == 9)
        flags = fields[2]
        require(old == record(flags) and 'P' in flags)
        if stop:
            data = record(flags, True)
        else:
            i = next(j for j, row in enumerate(FILES) if args[1] == str(row[0]))
            require(flags[i] == 'P')
            mark = 'S'
            if args[0] == 'check':
                number, size, expected = FILES[i]
                name = 'issue5.txt' if i == 0 else f'{number}.html'
                raw = read(name, size)
                require(len(raw) == size and digest(raw) == expected)
                mark = 'V'
            data = record(flags[:i] + mark + flags[i+1:])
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
