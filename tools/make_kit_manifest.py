"""Emit an R-026 reference for nine files in a trusted, static source."""
import hashlib
from pathlib import Path
import stat
import sys

FILES = (
    "LICENSE", "examples/notes/README.md", "examples/notes/reviewed.json",
    "tools/check_export.py", "tools/check_export.md",
    "tools/copy_approved.py", "tools/copy_approved.md",
    "tools/make_inventory.py", "tools/make_inventory.md",
)


def manifest(root):
    # Inspect parents before descending. Never enumerate the source directory.
    for directory in (*reversed(root.parents), root, root / "examples",
                      root / "examples/notes", root / "tools"):
        if not stat.S_ISDIR(directory.lstat().st_mode):
            raise ValueError
    lines = []
    for name in FILES:
        path = root / name
        if not stat.S_ISREG(path.lstat().st_mode):
            raise ValueError
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(65536), b""):
                digest.update(block)
        lines.append(f"{digest.hexdigest()}  {name}\n")
    return "".join(lines).encode("ascii")


def main(args):
    try:
        source, = args
        if not source or ".." in Path(source).parts:
            return 2
        data = manifest(Path(source))
    except (OSError, ValueError):
        return 2
    sys.stdout.buffer.write(data)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
