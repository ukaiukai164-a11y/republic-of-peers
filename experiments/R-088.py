"""Experimental offline notes comparison. Usage: R-088.py REFERENCE EXPORT."""
from hashlib import sha256
import json
import os
import re
import stat
import sys

# Local copy of the R-054 reader from tools/compare_inventories.py.
LIMIT = 1024 * 1024


def read_file(path):
    # Walk components without following links, including parent directories.
    if os.name != "posix":
        raise ValueError
    parts = path.split("/")
    flags = os.O_RDONLY | os.O_NOFOLLOW
    directory = os.open("/" if path.startswith("/") else ".", flags | os.O_DIRECTORY)
    try:
        for part in parts[:-1]:
            if part and part != ".":
                child = os.open(part, flags | os.O_DIRECTORY, dir_fd=directory)
                os.close(directory)
                directory = child
        name = parts[-1]
        info = os.stat(name, dir_fd=directory, follow_symlinks=False)
        if not stat.S_ISREG(info.st_mode) or not 0 < info.st_size <= LIMIT:
            raise ValueError
        fd = os.open(name, flags | os.O_NONBLOCK, dir_fd=directory)
    finally:
        os.close(directory)
    with os.fdopen(fd, "rb") as stream:
        opened = os.fstat(fd)
        if not stat.S_ISREG(opened.st_mode) or not os.path.samestat(info, opened):
            raise ValueError
        raw = stream.read(LIMIT + 1)
        if len(raw) != info.st_size or os.fstat(fd).st_mtime_ns != info.st_mtime_ns:
            raise ValueError
        return raw


def rows(raw):
    data = json.loads(raw.decode("utf-8"))
    if not isinstance(data, list):
        raise ValueError
    for row in data:
        if not isinstance(row, list) or len(row) != 2:
            raise ValueError
        key, value = row
        if not isinstance(key, str) or not key.strip() or not isinstance(value, str):
            raise ValueError
        key.encode("utf-8")
    return data


def verify(reference, export):
    try:
        left, right = read_file(str(reference)), read_file(str(export))
        expected = rows(left)
        if not expected or len(dict(expected)) != len(expected):
            raise ValueError
        if any(not re.fullmatch("[0-9a-f]{64}", digest) for _, digest in expected):
            raise ValueError
        actual = [[key, sha256(body.encode("utf-8")).hexdigest()]
                  for key, body in rows(right)]
    except (ValueError, OSError, RecursionError, AttributeError, NotImplementedError):
        print("unverifiable", file=sys.stderr)
        return 2
    print("match" if actual == expected else "mismatch")
    return int(actual != expected)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("unverifiable", file=sys.stderr)
        sys.exit(2)
    sys.exit(verify(*sys.argv[1:]))
