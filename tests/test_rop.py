import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import rop

T = datetime(2027, 1, 1, tzinfo=timezone.utc)
A, B, C = "a"*16, "b"*16, "c"*16


def event(action="claim", minutes=0, key="R-001", run=A, note="evidence"):
    return dict(at=(T + timedelta(minutes=minutes)).isoformat(), event=action,
                id=key, run=run, note=note)


class History(unittest.TestCase):
    def setUp(self):
        tasks = [dict(id=x, task="test", accept="show evidence")
                 for x in ["R-001", "R-002"]]
        self.b = rop.Board(tasks)

    def test_live_claim_blocks_other_worker(self):
        self.b.apply(event())
        self.assertEqual(self.b.pick(T)["state"], "busy")
        with self.assertRaises(ValueError):
            self.b.apply(event(minutes=1, run=B))
        with self.assertRaises(ValueError):
            self.b.apply(event("done", 2, run=B))

    def test_recovery_and_stale_result(self):
        self.b.apply(event())
        self.b.apply(event("save", 50, note="step 1 complete"))
        self.assertEqual(self.b.pick(T + timedelta(minutes=100))["state"], "busy")
        self.assertEqual(self.b.pick(T + timedelta(minutes=140))["last"], "step 1 complete")
        self.b.apply(event(minutes=140, run=B))
        with self.assertRaises(ValueError):
            self.b.apply(event("done", 141))
        self.b.apply(event("done", 143, run=B))
        self.assertEqual(self.b.pick(T + timedelta(minutes=144))["id"], "R-002")

    def test_two_expiries_skip_stalled_item(self):
        self.b.apply(event())
        self.b.apply(event(minutes=91, run=B))
        self.assertEqual(self.b.pick(T + timedelta(minutes=182))["id"], "R-002")
        self.b.apply(event(minutes=182, key="R-002", run=C))
        self.assertEqual(self.b.tasks["R-001"]["status"], "stalled")

    def test_holding_one_item_does_not_block_others(self):
        self.b.apply(event())
        self.b.apply(event("hold", 2, note="possible article 3 conflict"))
        self.b.apply(event(minutes=3, key="R-002", run=B))
        self.b.apply(event("done", 4, key="R-002", run=B))
        self.assertEqual(self.b.pick(T + timedelta(minutes=5))["state"], "idle")
        self.assertIn("possible article 3 conflict", self.b.report(T + timedelta(days=5)))
        self.b.apply(event("retry", 6, run="-", note="decision reference"))
        self.assertEqual(self.b.pick(T + timedelta(minutes=7))["id"], "R-001")

    def test_report_cutoff(self):
        self.b.apply(event())
        self.b.apply(event("release", 2, note="日本語"))
        report = self.b.report(T + timedelta(days=1))
        self.assertIn("日本語", report)
        self.assertNotIn("着手", report)
        self.assertIn("09:00 JST", report)

    def test_require_evidence_and_order(self):
        self.b.apply(event(minutes=10))
        for bad in [event("done", 11, note=" "), event("done", 9), event("done", 12, key="R-002")]:
            with self.assertRaises(ValueError):
                self.b.apply(bad)

    def test_duplicate_ids_rejected(self):
        row = dict(id="R-001", task="a", accept="b")
        with self.assertRaises(ValueError):
            rop.Board([row, row])


class WorkingCopies(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.src = self.root / "source"
        for folder, filename in [("tools", "rop.py"), ("tools", "reserve.py"), ("work", "queue.json")]:
            (self.src / folder).mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / folder / filename, self.src / folder / filename)

    def invoke(self, cwd, *args, good=True, stdin=None):
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
                   GIT_AUTHOR_NAME="Test", GIT_COMMITTER_NAME="Test",
                   GIT_AUTHOR_EMAIL="test@example.invalid", GIT_COMMITTER_EMAIL="test@example.invalid")
        p = subprocess.run(args, cwd=cwd, env=env, capture_output=True, text=True, timeout=15, input=stdin)
        self.assertEqual(p.returncode == 0, good, (p.args, p.stdout, p.stderr))
        return p.stdout + p.stderr

    def cli(self, cwd, *args, **kw):
        if args[0] == "claim":
            args += ("--reading-stdin",)
            kw.setdefault("stdin", json.dumps({"observedAt": int(time.time()), "remaining": [90]}))
        return self.invoke(cwd, sys.executable, "-I", "tools/rop.py", *args, **kw)

    def test_unknown_or_low_usage_publishes_no_claim(self):
        key = json.loads(self.cli(self.src, "next"))["id"]
        for sample in ("{}", "invalid", json.dumps({"observedAt": int(time.time()), "remaining": [15]})):
            self.cli(self.src, "claim", key, stdin=sample, good=False)
            self.assertFalse((self.src / "work/events.jsonl").exists())

    def test_low_budget_preserves_checkpoint_without_renewing(self):
        key = json.loads(self.cli(self.src, "next"))["id"]
        run = json.loads(self.cli(self.src, "claim", key))["run"]
        self.cli(self.src, "save", key, run, "draft saved", "--reading-stdin", stdin="{}")
        result = json.loads(self.cli(self.src, "next"))
        self.assertEqual(result["state"], "available")
        self.assertEqual(result["last"], "draft saved")
        self.assertIn("release", (self.src / "work/events.jsonl").read_text())

    def test_corrupt_ledger_fails_closed(self):
        path = self.src / "work/events.jsonl"
        path.write_text("{broken")
        self.cli(self.src, "claim", "R-001", good=False)
        self.assertEqual(path.read_text(), "{broken")

    def test_stop_switch_and_restore(self):
        key = json.loads(self.cli(self.src, "next"))["id"]
        run = json.loads(self.cli(self.src, "claim", key))["run"]
        stop = self.src / "work/PAUSE"
        stop.touch()
        self.assertIn("paused", self.cli(self.src, "next"))
        self.cli(self.src, "done", key, run, "passed", good=False)
        stop.unlink()
        self.cli(self.src, "done", key, run, "passed")
        self.assertIn("passed", self.cli(self.src, "report"))

    def test_two_pushes_one_winner_fresh_checkout_recovers(self):
        remote = self.root / "origin.git"
        self.invoke(self.root, "git", "init", "--bare", "-b", "rop/work", str(remote))
        self.invoke(self.src, "git", "init", "-b", "rop/work")
        self.invoke(self.src, "git", "add", ".")
        self.invoke(self.src, "git", "commit", "-m", "baseline")
        self.invoke(self.src, "git", "push", str(remote), "HEAD:rop/work")
        for name in ("alice", "bob"):
            self.invoke(self.root, "git", "clone", str(remote), name)
            wd = self.root / name
            job = json.loads(self.cli(wd, "next"))["id"]
            record = json.loads(self.cli(wd, "claim", job))
            if name == "alice":
                winning = record
            self.invoke(wd, "git", "add", "work/events.jsonl")
            self.invoke(wd, "git", "commit", "-m", "claim " + name)
        self.invoke(self.root / "alice", "git", "push", "origin", "HEAD:rop/work")
        err = self.invoke(self.root / "bob", "git", "push", "origin", "HEAD:rop/work", good=False)
        self.assertIn("[rejected]", err)
        self.invoke(self.root, "git", "clone", str(remote), "fresh")
        wd = self.root / "fresh"
        self.assertIn("busy", self.cli(wd, "next"))
        self.assertEqual(json.loads((wd / "work/events.jsonl").read_text()), winning)
        self.cli(wd, "check")


if __name__ == "__main__":
    unittest.main()
