"""Controlled write failures in the unchanged R-012 entry point."""
import errno
import hashlib
import io
from contextlib import contextmanager, redirect_stderr
from pathlib import Path
import runpy
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "tools/bundle_notes.py"
FILES = runpy.run_path(str(CLI))["FILES"]
assert len(set(FILES)) == len(FILES) == 9


def inventory(folder):
    # Only inspect our own isolated, regular fixture files.
    return {str(p.relative_to(folder)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in folder.rglob("*") if p.is_file()}


def invoke(dest, index=0, phase="normal"):
    original = Path.open
    count = 0

    @contextmanager
    def partial_file(path):
        with original(path, "xb") as stream:
            class PartialWriter:
                def write(self, data):
                    stream.write(data[:len(data) // 2])
                    raise OSError(errno.EIO, "synthetic")
            yield PartialWriter()

    def inject(path, mode="r", *args, **kwargs):
        nonlocal count
        if mode == "xb":
            count += 1
            if count == index:
                assert path == dest / FILES[index - 1]
                if phase == "mid":
                    return partial_file(path)
                raise OSError(errno.EIO, "synthetic")
        return original(path, mode, *args, **kwargs)

    errors = io.StringIO()
    with patch.object(Path, "open", inject), redirect_stderr(errors), \
            patch.object(sys, "argv", [str(CLI), str(dest)]):
        try:
            runpy.run_path(str(CLI), run_name="__main__")
        except SystemExit as exc:
            assert str(exc.code).startswith("Bundle failed.") and count == index
            return 1
    return 0


def main():
    reference = {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
                 for name in FILES}
    with TemporaryDirectory() as temp:
        parent = Path(temp)
        print("index before(files bytes) mid(files bytes)")
        for n in range(1, 10):
            row = [n]
            for phase in ("before", "mid"):
                dest = parent / f"{phase}-{n}"
                rc = invoke(dest, n, phase)
                files = inventory(dest)
                assert rc == 1 and dest.is_dir() and files != reference
                assert len(files) == n - (phase == "before")
                row.extend([len(files), sum((dest / f).stat().st_size for f in files)])
            print(*row)
        fresh = parent / "fresh"
        rc = invoke(fresh)
        assert rc == 0 and inventory(fresh) == reference
        print("normal", rc, len(reference), sum((fresh / f).stat().st_size for f in FILES))
        sentinel = fresh / "LICENSE"
        sentinel.write_bytes(b"keep")
        prior = inventory(fresh)
        rc = invoke(fresh)
        assert rc == 1 and inventory(fresh) == prior
        print("existing", rc, "unchanged")


if __name__ == "__main__":
    main()
