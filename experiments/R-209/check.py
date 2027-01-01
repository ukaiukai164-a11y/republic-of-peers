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
        assert set(export()) == {"scope", "consent", "mode", "epoch", "claim", "progress", "draft"}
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
        with sqlite3.connect(Path(root) / "pond209.db") as db:
            state = json.loads(db.execute("SELECT payload FROM checkpoint").fetchone()[0])
            assert state["after"] == [7, 13, 3]
        state["draft"][0][1] = "unexpected fictional content"
        with sqlite3.connect(Path(root) / "pond209.db") as db:
            db.execute("UPDATE checkpoint SET payload=?", (json.dumps(state),))
        assert run("export", {}, 1) == ""
        print("quota recovery, reserve floors, invalid samples and draft OK")

    for cmd in ("pause", "exit"):
        with tempfile.TemporaryDirectory() as root:
            join()
            run(cmd)
            result = run("tick", tick(1, epoch=2), 1)
            assert not result.startswith("simulate") and export()["consent"] == cmd
            if cmd == "pause":
                run("resume")
                run("tick", tick(2), 1)
                assert run("tick", tick(3, epoch=3)).startswith("simulate C2")
            else:
                assert run("resume", code=1) == ""
    print("pause, explicit resume, stale epoch and exit OK")

    # Exercise the earlier implementation in isolated directories.
    global SCRIPT
    current = SCRIPT
    SCRIPT = current.parent.parent / "R-208" / "runner.py"
    for fault in ("marked", "lost", None):
        with tempfile.TemporaryDirectory() as root:
            join()
            run("tick", tick(1))
            run("tick", tick(2, "B3"), -signal.SIGKILL if fault else 0, fault)
            old = export()
            assert old["mode"] == ("unknown" if fault else "done")
            run("exit")
            assert export() == old and "consent" not in old
            SCRIPT = current
            assert run("export", code=1) == ""
            join()
            SCRIPT = current.parent.parent / "R-208" / "runner.py"
            assert export() == old
    SCRIPT = current
    print("R-208 exit gap reproduced, separate storage OK")

    for fault in ("marked", "lost", None):
        with tempfile.TemporaryDirectory() as root:
            join()
            run("tick", tick(1))
            output = run("tick", tick(2, "B3"), -signal.SIGKILL if fault else 0, fault)
            assert output.startswith("simulate B3") == (fault != "marked")
            old = export()
            assert old["mode"] == ("unknown" if fault else "done")
            assert old["claim"] == "pond-v1/1/B3"
            assert old["progress"] == len(old["draft"]) == (1 if fault else 2)
            assert run("exit") == '"exit"'
            expected = dict(old, epoch=2, consent="exit")
            assert export() == expected
            assert run("exit") == '"exit"'
            for cmd, data in [("join", JOIN), ("tick", tick(4, "B3", epoch=2)),
                              ("pause", {}), ("resume", {}), ("ack", {})]:
                assert run(cmd, data, 1) == ""
                assert export() == expected
    print("withdrawal from marked, lost and done preserves exact evidence")

    for cmd in ("pause", "exit"):
        with tempfile.TemporaryDirectory() as root:
            join()
            low = dict(hour=10, day=17, week=[1, 5])
            assert run("tick", tick(1, sample=low)) == '"quota"'
            run(cmd)
            held = export()
            assert held["mode"] == "quota" and held["consent"] == cmd
            assert run("tick", tick(2, epoch=2), 1) == ""
            run("join", JOIN, 1)
            assert export() == held
            if cmd == "pause":
                run("exit")
                assert export() == dict(held, consent="exit", epoch=3)
    print("manual hold and exit outrank quota recovery")

    with tempfile.TemporaryDirectory() as root:
        join()
        run("tick", tick(1), -signal.SIGKILL, "marked")
        path = Path(root) / "pond209.db"
        with sqlite3.connect(path) as db:
            original = json.loads(db.execute("SELECT payload FROM checkpoint").fetchone()[0])
            for delta in [dict(consent="exit"), dict(consent="pause"), dict(epoch=True),
                          dict(claim="pond-v1/3/C2"), dict(mode="done"), dict(scope="other"),
                          dict(after=[6, 13, 3]), dict(extra="fictional"), dict(last=-1)]:
                payload = json.dumps(dict(original, **delta))
                db.execute("UPDATE checkpoint SET payload=?", (payload,))
                db.commit()
                assert run("export", code=1) == ""
                assert run("tick", tick(2), 1) == ""
                assert db.execute("SELECT payload FROM checkpoint").fetchone() == (payload,)
    print("nine invalid checkpoint variants held without disclosure or dispatch")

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
                assert run("resume", code=1) == ""
                assert export() == frozen
            print(fault, export())


if __name__ == "__main__":
    if not __debug__:
        sys.exit("enable assertions")
    main()
