"""Check an R-012 notes kit against a separately retained SHA-256 list."""
import hashlib
from pathlib import Path
import re
import stat
import sys

FILES = {
    "LICENSE", "examples/notes/README.md", "examples/notes/reviewed.json",
    "tools/check_export.py", "tools/check_export.md",
    "tools/copy_approved.py", "tools/copy_approved.md",
    "tools/make_inventory.py", "tools/make_inventory.md",
}
DIRS = {"examples", "examples/notes", "tools"}


def read_reference(path):
    if not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError
    with path.open("rb") as stream:
        raw = stream.read(4097)
    if len(raw) > 4096 or not raw.endswith(b"\n"):
        raise ValueError
    result = {}
    for line in raw[:-1].decode("ascii").split("\n"):
        match = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
        if not match:
            raise ValueError
        digest, name = match.groups()
        if name not in FILES or name in result:
            raise ValueError
        result[name] = digest
    if result.keys() != FILES:
        raise ValueError
    return result


def matches(root, reference):
    # Inspect each level before descending. Assume no concurrent changes.
    for parent in (*reversed(root.parents), root):
        if not stat.S_ISDIR(parent.lstat().st_mode):
            return False
    for directory in ("", "examples", "examples/notes", "tools"):
        expected = {p for p in FILES | DIRS if Path(p).parent == Path(directory)}
        actual = set()
        for entry in (root / directory).iterdir():
            name = entry.relative_to(root).as_posix()
            if name not in expected:
                return False
            kind = stat.S_ISDIR if name in DIRS else stat.S_ISREG
            if not kind(entry.lstat().st_mode):
                return False
            actual.add(name)
        if actual != expected:
            return False
    for name, expected_hash in reference.items():
        digest = hashlib.sha256()
        with (root / name).open("rb") as stream:
            for block in iter(lambda: stream.read(65536), b""):
                digest.update(block)
        if digest.hexdigest() != expected_hash:
            return False
    return True


def main(args):
    try:
        manifest, kit = args
        reference = read_reference(Path(manifest))
    except (ValueError, OSError):
        return 2
    try:
        return 0 if kit and matches(Path(kit), reference) else 1
    except (ValueError, OSError):
        return 1


if __name__ == "__main__":
    status = main(sys.argv[1:])
    print(("match", "invalid kit", "invalid reference or usage")[status])
    sys.exit(status)
