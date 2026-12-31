"""Copy the public notes kit from a trusted checkout into a fresh directory."""
from pathlib import Path
import sys

ROOT = Path(__file__).absolute().parent.parent
FILES = (
    "LICENSE", "examples/notes/README.md", "examples/notes/reviewed.json",
    "tools/check_export.py", "tools/check_export.md",
    "tools/copy_approved.py", "tools/copy_approved.md",
    "tools/make_inventory.py", "tools/make_inventory.md",
)


def bundle(dest):
    sources = {}
    for name in FILES:
        path = ROOT / name
        if path.resolve(strict=True) != path or not path.is_file():
            raise ValueError
        sources[name] = path.read_bytes()
    dest.mkdir(mode=0o700)
    for name, data in sources.items():
        target = dest / name
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as out:
            out.write(data)


if __name__ == "__main__":
    try:
        destination, = sys.argv[1:]
        bundle(Path(destination))
    except (ValueError, OSError, RuntimeError):
        sys.exit("Bundle failed. Check sources and use a fresh directory name.")
