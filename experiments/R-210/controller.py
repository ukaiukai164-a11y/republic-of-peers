"""Synchronous controls for one trusted local writer. Fictional data only."""
import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess
import sys

RUNNER = Path(__file__).resolve().parents[1] / "R-209" / "runner.py"
PIN = "7f46cfb286a1b916d006ef0e2175c814eedc776894646474e1957f5392a0aa89"
SCOPE = "pond-v1"
TASKS = ["C2", "B3"]
FIELDS = ("scope", "consent", "mode", "epoch", "claim", "progress", "draft")


def require(ok):
    if not ok:
        raise ValueError("hold")


def snapshot(progress, low):
    return dict(hour=0 if low else 20 - 4 * progress,
                day=21 - 4 * progress, week=[1 + progress, 6])


class Controller:
    def __init__(self, folder):
        self.root = Path(folder).resolve(strict=True)
        require(self.root.is_dir())
        self.home = self.root / "pond-210"
        self.db = self.home / "pond209.db"
        self.seen = False
        self.version = 0
        self.busy = False
        self.state = None
        self.notice = "Disconnected. Inspect the selected folder first."

    def _call(self, command, data):
        require(command in ("export", "join", "tick", "pause", "resume", "exit"))
        require(hashlib.sha256(RUNNER.read_bytes()).hexdigest() == PIN)
        result = subprocess.run([sys.executable, "-I", "-B", str(RUNNER), command],
                                input=json.dumps(data), text=True, cwd=self.home,
                                shell=False, capture_output=True, timeout=5, check=True)
        return result.stdout.strip()

    def _read(self):
        require(not self.home.is_symlink())
        require(self.root.is_dir())
        try:
            self.home.lstat()
        except FileNotFoundError:
            require(not self.seen)
            return {}
        self.seen = True
        require(all(f.name in ("pond209.db", "pond209.db-journal") and not f.is_symlink()
                    and f.is_file() and f.stat().st_nlink == 1 for f in self.home.iterdir()))
        require(self.db.is_file() and not self.db.is_symlink())
        public = json.loads(self._call("export", {}))
        # The export omits the fictional clock and floors. Read them locally.
        db = sqlite3.connect(self.db.as_uri() + "?mode=ro", uri=True, timeout=0)
        try:
            (payload,), = db.execute("SELECT payload FROM checkpoint LIMIT 2")
            saved = json.loads(payload)
        finally:
            db.close()
        require(public == {key: saved[key] for key in FIELDS})
        return dict(public, last=saved["last"], reserve=saved["reserve"])

    def allowed(self):
        s = self.state
        if s is None or s.get("consent") == "exit":
            return set()
        if not s:
            return {"join"}
        options = {"exit"}
        if s["mode"] in ("on", "quota"):
            if s["consent"] == "pause":
                options.add("resume")
            else:
                options.update(("pause", "tick"))
        return options

    def act(self, version, action, *, floors=None, low=None):
        """Bind each displayed control to one revision. Refresh never dispatches."""
        if self.busy or version != self.version:
            return False
        self.busy = True
        self.version += 1
        try:
            s = self._read()
            if action == "inspect":
                require(s or self.state in (None, {}))
                self.state = s
                self.notice = "Inspected locally." if s else "No workspace. Join once to create it."
                return True
            require(s == self.state and action in self.allowed())
            data = {}
            if action == "join":
                require(type(floors) is list and len(floors) == 3)
                require(all(type(n) is int and 0 <= n <= 10**9 for n in floors))
                data = dict(scope=SCOPE, reserve=floors)
                self.home.mkdir(mode=0o700)
                expected = dict(scope=SCOPE, reserve=floors, last=-1, consent="on",
                                mode="on", epoch=1, progress=0, draft=[], claim=None)
            elif action == "tick":
                require(type(low) is bool)
                p = s["progress"]
                t = s["last"] + 1
                require(t <= 10**9)
                sample = snapshot(p, low)
                data = dict(scope=SCOPE, id=TASKS[p], epoch=s["epoch"], now=t, at=t,
                            sample=sample)
                used, limit = sample["week"]
                after = (sample["hour"] - 4, sample["day"] - 4, limit - used - 1)
                if any(a <= f for a, f in zip(after, s["reserve"])):
                    expected = dict(s, last=t, mode="quota")
                else:
                    text = ("Paper can vanish.", "Keep two copies.")[p]
                    expected = dict(s, last=t, mode="done" if p else "on", progress=p+1,
                                    draft=s["draft"] + [[TASKS[p], text]],
                                    claim=f"{SCOPE}/{s['epoch']}/{TASKS[p]}")
            else:
                expected = dict(s, consent="on" if action == "resume" else action,
                                epoch=s["epoch"]+1)
            self._call(action, data)
            current = self._read()
            require(current == expected)
            self.state = current
            self.notice = "Local checkpoint verified."
            return True
        except (OSError, sqlite3.Error, subprocess.SubprocessError, ValueError,
                TypeError, KeyError, IndexError, RecursionError):
            self.state = None
            self.notice = "Disconnected. Result unverified. Inspect before any further action."
            return False
        finally:
            self.busy = False
