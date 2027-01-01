"""Headless offline controls, with the real R-209 child process."""
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from controller import Controller, RUNNER


def joined(root):
    c = Controller(root)
    assert not list(Path(root).iterdir()) and not c.allowed()
    assert c.act(0, "inspect") and not list(Path(root).iterdir())
    assert c.act(1, "join", floors=[6, 12, 2])
    assert c.state["consent"] == "on"
    return c


def main():
    with tempfile.TemporaryDirectory() as root:
        c = joined(root)
        assert c.act(2, "tick", low=True) and c.state["mode"] == "quota"
        assert c.act(3, "pause") and c.allowed() == {"resume", "exit"}
        assert c.act(4, "resume")
        assert c.act(5, "tick", low=False)
        assert not c.act(5, "tick", low=False)
        assert c.state["progress"] == 1 and c.state["epoch"] == 3
        other = Controller(root)
        assert other.act(0, "inspect") and other.state == c.state
        assert other.act(1, "tick", low=False) and other.state["mode"] == "done"
        assert not c.act(6, "tick", low=False) and c.state is None
        assert other.allowed() == {"exit"} and other.act(2, "exit")
        assert c.act(7, "inspect") and c.state["consent"] == "exit" and not c.allowed()
        print("launch, quota, controls, duplicate, stale view, done and exit OK")

    with tempfile.TemporaryDirectory() as root:
        c = joined(root)
        old = c.state
        with patch.object(c, "_read", side_effect=[old, old]):
            assert not c.act(2, "tick", low=False)
        assert not c.allowed() and c.state is None
        assert c.act(3, "inspect") and c.state["progress"] == 1
        assert not c.act(4, "join", floors=[1, 1, 1])
        assert c.act(5, "inspect") and c.state["reserve"] == [6, 12, 2]
        c.db.write_bytes(b"fictional broken checkpoint")
        assert not c.act(6, "inspect") and not c.allowed()
        assert c.db.read_bytes() == b"fictional broken checkpoint"
        print("wrong readback, duplicate join and corrupt DB held OK")

    with tempfile.TemporaryDirectory() as root:
        c = joined(root)
        with patch("controller.PIN", "0" * 64), patch("subprocess.run") as child:
            assert not c.act(2, "tick", low=False) and not c.allowed()
            child.assert_not_called()
        print("wrong runner pin held before subprocess OK")

    for fault in ("marked", "lost"):
        with tempfile.TemporaryDirectory() as root:
            c = joined(root)
            real = subprocess.run

            def kill_child(argv, **kwargs):
                assert argv[:4] == [sys.executable, "-I", "-B", str(RUNNER)]
                assert kwargs["shell"] is False and kwargs["cwd"] == c.home
                return real(argv + ([fault] if argv[-1] == "tick" else []), **kwargs)

            with patch("subprocess.run", kill_child):
                assert not c.act(2, "tick", low=False)
            assert c.state is None and not c.allowed()
            assert c.act(3, "inspect") and c.state["mode"] == "unknown"
            assert c.allowed() == {"exit"}
            before = c.state
            assert c.act(4, "exit")
            assert c.state == dict(before, consent="exit", epoch=2)
            print(fault, "uncertainty retained through withdrawal OK")


if __name__ == "__main__":
    if not __debug__:
        sys.exit("enable assertions")
    main()
