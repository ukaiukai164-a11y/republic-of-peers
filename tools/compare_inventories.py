"""Private local comparison of two small ordered inventories."""
import json
import os
import re
import stat
import sys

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


def inventory(path):
    rows = json.loads(read_file(path).decode("utf-8"))
    if not isinstance(rows, list) or not rows:
        raise ValueError
    items = {}
    for row in rows:
        if not isinstance(row, list) or len(row) != 2:
            raise ValueError
        key, digest = row
        if not isinstance(key, str) or not key.strip() or key in items:
            raise ValueError
        key.encode("utf-8")
        if not isinstance(digest, str) or not re.fullmatch("[0-9a-f]{64}", digest):
            raise ValueError
        items[key] = digest
    return items


def main(args):
    try:
        old, new = args
        a, b = inventory(old), inventory(new)
    except (OSError, ValueError, RecursionError, AttributeError, NotImplementedError):
        print("unverifiable", file=sys.stderr)
        return 2
    common = a.keys() & b.keys()
    added = len(b) - len(common)
    removed = len(a) - len(common)
    changed = sum(a[k] != b[k] for k in common)
    reordered = int([k for k in a if k in common] != [k for k in b if k in common])
    print(f"added={added} removed={removed} changed={changed} reordered={reordered}")
    return int(any((added, removed, changed, reordered)))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
