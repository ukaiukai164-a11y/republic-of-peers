"""Linux-only process interruption rehearsal on synthetic files."""
from hashlib import sha256
from pathlib import Path
import os
import runpy
import select
import signal
import subprocess as sp
import sys
import tempfile

CLI = Path(__file__).resolve().parents[1] / "tools/copy_approved.py"
DATA = b'[["P","Paper note"],["D","Keep dissent"]]\n'
DIGEST = sha256(DATA).hexdigest()
PYTHON = [sys.executable, "-I", "-B"]


def child(point, args):
    factory, link = tempfile.NamedTemporaryFile, os.link
    staged = None

    def checkpoint():
        print(point, flush=True)
        signal.pause()
        raise RuntimeError("unexpected resume")

    def staging(*a, **kw):
        nonlocal staged
        staged = factory(*a, **kw)
        if point == "partial":
            write = staged.write

            def split(data):
                n = len(data) // 2
                assert write(data[:n]) == n
                staged.flush()
                checkpoint()

            staged.write = split
        return staged

    def publish(src, dst):
        assert staged.closed and Path(src).read_bytes() == DATA
        if point == "closed":
            checkpoint()
        link(src, dst)
        assert point == "linked"
        checkpoint()

    tempfile.NamedTemporaryFile = staging
    os.link = publish
    sys.argv = [str(CLI), *args]
    runpy.run_path(str(CLI), run_name="__main__")


def trial(root, point):
    source, dest = root / "input", root / "final"
    source.write_bytes(DATA)
    args = [source, dest, "--approve", DIGEST]

    def direct(path):
        return sp.run([*PYTHON, CLI, source, path, "--approve", DIGEST],
                      timeout=5, capture_output=True).returncode

    def snapshot():
        return {p.name: p.read_bytes() for p in root.iterdir()}

    if point in ("normal", "existing"):
        if point == "existing":
            dest.write_bytes(b"old")
        code = direct(dest)
        assert code == (1 if point == "existing" else 0)
        assert snapshot() == {"input": DATA, "final": b"old" if code else DATA}
        print(point, code, len(dest.read_bytes()), "no staging")
        return

    with sp.Popen([*PYTHON, Path(__file__).resolve(), point, *args],
                  stdout=sp.PIPE) as proc:
        try:
            assert select.select([proc.stdout], [], [], 5)[0]
            assert proc.stdout.readline() == (point + "\n").encode()
            before = snapshot()
        finally:
            if proc.poll() is None:
                proc.kill()
            code = proc.wait(timeout=5)
    assert code == -signal.SIGKILL and snapshot() == before
    stage, = root.glob(".rop-*")
    expected = DATA[:len(DATA)//2] if point == "partial" else DATA
    files = {"input": DATA, stage.name: expected}
    if point == "linked":
        assert stage.samefile(dest) and sha256(dest.read_bytes()).hexdigest() == DIGEST
        files["final"] = DATA
    assert before == files
    fresh = root / "fresh"
    recovery = direct(fresh)
    assert recovery == 0 and snapshot() == {**before, "fresh": DATA}
    print(point, code, len(files.get("final", b"")), len(expected),
          sha256(expected).hexdigest(), "recovery", recovery)


if __name__ == "__main__":
    if not __debug__ or sys.platform != "linux":
        sys.exit("Requires Linux with assertions enabled")
    if len(sys.argv) > 1:
        child(sys.argv[1], sys.argv[2:])
    else:
        print("approved", len(DATA), DIGEST)
        for case in ("normal", "existing", "partial", "closed", "linked"):
            with tempfile.TemporaryDirectory(dir="/tmp") as folder:
                trial(Path(folder), case)
