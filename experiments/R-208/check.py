"""Disposable process-boundary checks. Only fictional values."""
import json
import signal
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile

SCRIPT = Path(__file__).with_name("runner.py").resolve()
JOIN = dict(scope="pond-v1", reserve=[6, 12, 2])


def tick(t, key="C2", **changes):
    request = dict(scope="pond-v1", epoch=1, id=key, now=t, at=t,
                   sample=dict(hour=11, day=17, week=[1, 5]))
    return dict(request, **changes)


def run(cmd, data=None, code=0, fault=None):
    args = [sys.executable, "-I", "-B", str(SCRIPT), cmd]
    if fault:
        args.append(fault)
    p = subprocess.run(args, cwd=root, input=json.dumps(data or {}), text=True,
                       capture_output=True, timeout=3)
    assert p.returncode == code, (cmd, p.returncode, p.stderr)
    return p.stdout.strip()


def export():
    return json.loads(run("export"))


def join():
    assert run("join", JOIN) == '"on"'


def main():
    global root
    with tempfile.TemporaryDirectory() as root:
        run("tick", tick(1), 1)
        join()
        run("join", JOIN, 1)
        for bad in [dict(at=0, now=120), dict(at=3), dict(scope="other"),
                    dict(epoch=0), dict(sample=None), dict(sample={}),
                    dict(sample=dict(hour=True, day=17, week=[1, 5])),
                    dict(sample=dict(hour=11, day=-1, week=[1, 5])),
                    dict(sample=dict(hour=11, day=17, week=[1, None]))]:
            run("tick", tick(2, **bad), 1)
        for bad in (dict(hour=11, day=17), dict(hour=11, day=17, week=[5, 4]),
                    dict(hour=11.5, day=17, week=[1, 5]), dict(hour=-1, day=17, week=[1, 5])):
            run("tick", tick(2, sample=bad), 1)
        run("tick", dict(tick(2), cost=0), 1)
        run("tick", dict(tick(2), secret="fictional"), 1)
        assert set(export()) == {"scope", "mode", "epoch", "claim", "progress", "draft"}
        assert export()["progress"] == 0
        assert run("tick", tick(3)) == 'simulate C2\n"on"'
        first = export()
        run("tick", tick(4), 1)
        run("tick", tick(3, "B3"), 1)
        for t, sample in enumerate([(10, 17, [1, 5]), (11, 16, [1, 5]),
                                    (11, 17, [2, 5])], 4):
            low = dict(zip(("hour", "day", "week"), sample))
            assert run("tick", tick(t, "B3", sample=low)) == '"quota"'
            assert export() == dict(first, mode="quota")
        assert run("tick", tick(7, "B3")) == 'simulate B3\n"done"'
        assert export()["draft"] == [["C2", "Paper can vanish."], ["B3", "Keep two copies."]]
        with sqlite3.connect(Path(root) / "pond.db") as db:
            state = json.loads(db.execute("SELECT payload FROM checkpoint").fetchone()[0])
            assert state["after"] == [7, 13, 3]
        state["draft"][0][1] = "unexpected fictional content"
        with sqlite3.connect(Path(root) / "pond.db") as db:
            db.execute("UPDATE checkpoint SET payload=?", (json.dumps(state),))
        assert run("export", {}, 1) == ""
        print("quota recovery, reserve floors, invalid samples and draft OK")

    for cmd in ("pause", "exit"):
        with tempfile.TemporaryDirectory() as root:
            join()
            run(cmd)
            result = run("tick", tick(1, epoch=2), int(cmd == "pause"))
            assert not result.startswith("simulate") and export()["mode"] == cmd
            if cmd == "pause":
                run("resume")
                run("tick", tick(2), 1)
                assert run("tick", tick(3, epoch=3)).startswith("simulate C2")
            else:
                assert run("resume") == '"exit"'
    print("pause, explicit resume, stale epoch and exit OK")

    for fault in ("before", "marked", "lost"):
        with tempfile.TemporaryDirectory() as root:
            join()
            result = run("tick", tick(1), -signal.SIGKILL, fault)
            assert result == ("simulate C2" if fault == "lost" else "")
            if fault == "before":
                assert export()["claim"] is None
            else:
                frozen = export()
                assert frozen["claim"] == "pond-v1/1/C2"
                assert run("tick", tick(2)) == '"unknown"'
                assert run("resume") == '"unknown"'
                assert export() == frozen
            print(fault, export())


if __name__ == "__main__":
    if not __debug__:
        sys.exit("enable assertions")
    main()
