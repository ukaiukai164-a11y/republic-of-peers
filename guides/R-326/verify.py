"""Read one fixed public Git ZIP in memory. No extraction."""
import hashlib
import io
import os
import re
import stat
import sys
import zipfile

COMMIT = '7d92ab68d73c2c119d2087dfefc863af4f2f317e'
TREE = 'ad649e59ab8acb7e35223c7959273e02d027ebf6'
ZIP = '0101db06b92ab7624a9e9e45bca630401aab59707ce63176492432bb9c6b9a6e'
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


def contents(raw):
    files, dirs, root = {}, set(), {}
    total = 0
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        require(z.comment == COMMIT.encode() and len(z.infolist()) == 29)
        for i in z.infolist():
            p = i.filename
            require(p == i.orig_filename and re.fullmatch(r'[a-zA-Z0-9_./-]{1,180}', p))
            parts = p.rstrip('/').split('/')
            directory = i.is_dir()
            require('//' not in p and len(parts) <= 10)
            require(all(n not in ('', '.', '..', '.git') for n in parts))
            require(i.create_system == 0 and i.external_attr == (16 if directory else 0))
            require(i.compress_type in (0, 8) and not i.flag_bits & 1)
            total += i.file_size
            require(total <= 524288 and i.file_size <= 131072)
            require(i.file_size <= 100 * max(1, i.compress_size))
            data = z.read(i)
            require(len(data) == i.file_size)
            if directory:
                require(not data and p not in dirs)
                dirs.add(p)
                continue
            require(p not in files)
            files[p] = data
            node = root
            for n in parts[:-1]:
                node = node.setdefault(n.encode(), {})
            key = parts[-1].encode()
            require(key not in node)
            node[key] = data
    require(len(files) == 21 and dirs == {p[:j+1] for p in files
                                          for j, c in enumerate(p) if c == '/'})
    rows = ''.join('100644 ' + sha(files[p]) + ' ' + p + '\n' for p in sorted(files))
    require(sha(rows.encode()) == MANIFEST and tree(root).hex() == TREE)
    return total


def verify(raw):
    require(len(raw) == 35739 and sha(raw) == ZIP)
    return contents(raw)


if __name__ == '__main__':
    try:
        require(len(sys.argv) == 3 and sys.argv[2] == MANIFEST)
        path = sys.argv[1]
        require(stat.S_ISREG(os.lstat(path).st_mode))
        with open(path, 'rb') as f:
            require(stat.S_ISREG(os.fstat(f.fileno()).st_mode))
            count = verify(f.read(35740))
    except Exception:
        sys.exit('REFUSED / unsupported archive or reference')
    print('MATCH', TREE, '21 files', count, 'bytes', MANIFEST)
