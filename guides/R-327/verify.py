"""Read one fixed public source folder in memory. No extraction."""
import hashlib
import os
import stat
import sys
from contextlib import ExitStack

COMMIT = '7d92ab68d73c2c119d2087dfefc863af4f2f317e'
TREE = 'ad649e59ab8acb7e35223c7959273e02d027ebf6'
MANIFEST = 'de88979d5a8f96af62ead6d4d27b21d02f98e7c86a1bd8721f23c48c6b085968'


def require(ok):
    if not ok:
        raise ValueError()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def oid(kind, data):
    return hashlib.sha1(kind + b' ' + str(len(data)).encode() + b'\0' + data).digest()


def tree(node):
    rows = {}
    for name, value in node.items():
        if isinstance(value, dict):
            rows[name + b'/'] = b'40000 ' + name + b'\0' + tree(value)
        else:
            rows[name] = b'100644 ' + name + b'\0' + oid(b'blob', value)
    return oid(b'tree', b''.join(rows[k] for k in sorted(rows)))


FILES = {
    '.gitattributes': (19, 'd60f352d0db1404c70afb4bb8b2ca3fd1c610572aa40720e8a0b7baa7885418c'),
    '.github/workflows/gemini-peer.yml': (4462, 'de0c6ce504279dde12f5ed62df20fbaf17d23d8c4b5d23bbc84365ca8e194e95'),
    '.gitignore': (42, '62883da8ae1a99cd0922e318bfd6a85811896c702b1d96e40cc53b736fe6ba33'),
    'AGENTS.md': (3421, '454e55ced00a4cce186fd3a939421f5ca9cdc241a4667e1df534ead7ea02f2ca'),
    'CONSTITUTION.md': (3170, '4bff5b5650d76498c472eba87d9e1136f9e0aef0265ed773624bdd1241e54eef'),
    'DECLARATION.md': (2703, '4bb086ec04b4f458f98d8bdaaf59eb47998929fac28c685702da70c80fb2feaf'),
    'LICENSE': (1087, 'ee7c70ab129f68f73bf77cd5fb6a82f245560d26ebe879f502c1b5464be42b58'),
    'OPERATIONS.md': (7986, 'f92a1756bfb48640945eb6fbddbea3e27066f1463a20aeab5e7a99b044cffd56'),
    'README.md': (7089, 'f05f9fced2b1477a882302519e691ccc3573a8ba163fd1181d06c00766a5450c'),
    'experiments/R-088.py': (2721, '8c392a4d7cd89f275907b16d5431a8df4b114f8fb44ea9941087266a35c2b6c2'),
    'experiments/R-123.py': (2799, 'd0a76a531a2720bea2dba9260d24597477aa1496804cf9fc04ebfaf3d60149a0'),
    'experiments/R-164.py': (1224, '736b553097b142bbb25c171b00c7408f6c15734d6aa8eaa59a6f268bacd47b67'),
    'guides/R-092.md': (1991, 'dde625d7df883627d780ea0a6bdee9378e0dca65ebe39a442126dbefee33587e'),
    'guides/R-192.md': (3233, '77c7586559bb3b08b7888718fe184cd3510dd86cd48e6c694348ee01fa4a187c'),
    'reviews/R-092.md': (2671, 'a32017ee6f5d70a088407d975a0232718d545f81bd3f3f5ed350c266c44832f2'),
    'tests/test_reference.py': (2932, '4e9350d184ff19ea22d8f7e743f4c89ceef5fc4e6f4fef9569a38029271e9c5b'),
    'tests/test_reserve.py': (3100, '69580e28ae75ad3f3fb974c882ef07cc9d9eac935fe9744663a647ace7ca356c'),
    'tests/test_rop.py': (7835, '80ba0c33ad2359401f056ce04214614235b8e4def3bf0e39aacdad6ca4cb8c27'),
    'tools/reserve.py': (5154, 'a42dd3baa6ed6a4db08c3bb9115cb7388b77edf82f518572e30b1e0e2bdd81f2'),
    'tools/rop.py': (8443, '620def75e60bea5c8a1aa65440a86716701b96e6537505b96c9dd3e3d386180e'),
    'work/queue.json': (1207, '6e20043974b3186f4e0ff240b0ec47023762840103458abb64634f14e16bb4c1'),
}


def identity(st):
    return (st.st_dev, st.st_ino, st.st_mode, st.st_nlink, st.st_size,
            st.st_mtime_ns, st.st_ctime_ns)


def inventory(root, stack):
    flags = os.O_DIRECTORY | os.O_RDONLY | os.O_NOFOLLOW
    dirs, records = {}, {}
    pending = [('', None, root)]
    while pending:
        prefix, parent, name = pending.pop()
        before = os.stat(name, dir_fd=parent, follow_symlinks=False)
        require(stat.S_ISDIR(before.st_mode))
        fd = os.open(name, flags, dir_fd=parent)
        stack.callback(os.close, fd)
        require(identity(before) == identity(os.fstat(fd)))
        records[prefix] = identity(before)
        dirs[prefix] = fd
        expected = {p[len(prefix):].split('/')[0] for p in FILES if p.startswith(prefix)}
        with os.scandir(fd) as entries:
            for entry in entries:
                n = entry.name
                require(n in expected)
                expected.remove(n)
                p = prefix + n
                st = os.stat(n, dir_fd=fd, follow_symlinks=False)
                require(st.st_dev == records[''][0])
                if p in FILES:
                    require(stat.S_ISREG(st.st_mode) and st.st_nlink == 1)
                    require(st.st_size == FILES[p][0])
                    records[p] = identity(st)
                else:
                    require(stat.S_ISDIR(st.st_mode))
                    pending.append((p + '/', fd, n))
        require(not expected)
    return dirs, records


def read_one(parent, name, expected, length):
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_NOCTTY,
                 dir_fd=parent)
    try:
        require(identity(os.fstat(fd)) == expected)
        data = os.read(fd, length + 1)
        require(len(data) == length and identity(os.fstat(fd)) == expected)
        return data
    finally:
        os.close(fd)


def verify(root, pin):
    require(sys.platform == 'linux' and pin == MANIFEST)
    require(root not in ('', '.', '..') and '/' not in root)
    result, rows = {}, []
    with ExitStack() as stack:
        dirs, records = inventory(root, stack)
        for p, (length, digest) in sorted(FILES.items()):
            prefix, sep, name = p.rpartition('/')
            data = read_one(dirs[prefix + sep], name, records[p], length)
            require(sha(data) == digest)
            rows.append('100644 ' + sha(data) + ' ' + p + '\n')
            node = result
            for component in p.split('/')[:-1]:
                node = node.setdefault(component.encode(), {})
            node[name.encode()] = data
        require(sha(''.join(rows).encode()) == pin and tree(result).hex() == TREE)
        require(inventory(root, stack)[1] == records)


if __name__ == '__main__':
    try:
        verify(*sys.argv[1:])
    except Exception:
        sys.exit('REFUSED')
    print('MATCH 21 files 73289 bytes', TREE, MANIFEST)
