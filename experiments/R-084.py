"""R-084 synthetic offline harness. No external arguments or real notes."""
from contextlib import redirect_stderr, redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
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


def exercise(root):
    notes = [["a", "架空🌱"], ["b", "e\u0301"]]
    expected = [[k, sha256(v.encode()).hexdigest()] for k, v in notes]
    ref = json.dumps(expected).encode()
    data = json.dumps(notes, ensure_ascii=False).encode()
    inputs = [root / "reference", root / "export"]
    for path, raw in zip(inputs, (ref, data)):
        path.write_bytes(raw)
    fifo = root / "pipe"
    os.mkfifo(fifo)
    alias = root / "alias"
    alias.symlink_to(root, target_is_directory=True)
    counts = [0, 0, 0]
    real_open = os.open

    def watch(name, *args, **kwargs):
        if Path(name).name == fifo.name:
            raise AssertionError("FIFO open attempted")
        return real_open(name, *args, **kwargs)

    def case(side, value, code):
        paths = inputs.copy()
        if isinstance(value, bytes):
            if len(value) > 2 * LIMIT:
                raise AssertionError("fixture too large")
            paths[side] = root / "variant"
            paths[side].write_bytes(value)
        else:
            paths[side] = value
        out, err = StringIO(), StringIO()
        with patch.object(os, "open", watch), redirect_stdout(out), redirect_stderr(err):
            result = verify(*paths)
        messages = [("match\n", ""), ("mismatch\n", ""), ("", "unverifiable\n")]
        if result != code or (out.getvalue(), err.getvalue()) != messages[code]:
            raise AssertionError("status or output mismatch")
        counts[code] += 1

    for side, raw in enumerate((ref, data)):
        case(side, raw.ljust(LIMIT), 0)
        link = root / ("link" + str(side))
        link.symlink_to(inputs[side])
        for bad in (raw.ljust(LIMIT + 1), b"", b"\xff", b"[", link,
                    alias / inputs[side].name, root, fifo):
            case(side, bad, 2)
    case(1, data, 0)
    case(1, json.dumps(notes, indent=2).encode(), 0)
    case(1, json.dumps(notes[::-1]).encode(), 1)
    case(1, json.dumps([notes[0], ["b", "é"]]).encode(), 1)
    case(0, json.dumps(expected * 2).encode(), 2)
    case(0, b'[["a","bad"]]', 2)
    if [p.read_bytes() for p in inputs] != [ref, data]:
        raise AssertionError("originals changed")
    print("match=%d mismatch=%d rejected=%d" % tuple(counts))


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        exercise(Path(directory))
