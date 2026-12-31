import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / "tools/audit_interval.py"


class Interval(unittest.TestCase):
    def test_histories(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            env = dict(PATH=os.environ["PATH"], HOME=tmp, GIT_CONFIG_NOSYSTEM="1",
                       GIT_ALLOW_PROTOCOL="", GIT_AUTHOR_NAME="RoP Worker",
                       GIT_COMMITTER_NAME="RoP Worker", GIT_AUTHOR_EMAIL="worker@rop.invalid",
                       GIT_COMMITTER_EMAIL="worker@rop.invalid")

            def git(*args):
                return subprocess.check_output(["git", *args], cwd=root, env=env).decode().strip()

            git("init", "-q", "--template=")
            for path in ("AGENTS.md", "OPERATIONS.md", "CONSTITUTION.md", "DECLARATION.md",
                         "LICENSE", "tools/rop.py", "tools/reserve.py"):
                file = root / path
                file.parent.mkdir(exist_ok=True)
                file.write_text("raise RuntimeError")
            (root / "work").mkdir()
            q = root / "work/queue.json"
            log = root / "work/events.jsonl"
            policy = root / "LICENSE"
            queue = '[{"id":"R-001","task":"toy","accept":"count"}]'
            row = dict(id="R-001", at="2001-01-01T00:00:00+00:00", run="a"*16, note="toy")
            claim, save = [json.dumps(dict(row, event=e))+"\n" for e in ("claim", "save")]

            def commit(*parents, tasks=queue, events=claim, content="raise RuntimeError", mode=0o644):
                q.write_text(tasks)
                log.write_text(events)
                policy.write_text(content)
                policy.chmod(mode)
                git("add", ".")
                links = [arg for p in parents for arg in ("-p", p)]
                return git("commit-tree", git("write-tree"), *links, "-m", str(links)+str(len(ids)))

            ids = []
            base = commit()
            ids.append(base)
            good = commit(base, events=claim+save)

            def snapshot():
                return {p: (p.stat().st_mode, p.read_bytes()) for p in root.rglob("*") if p.is_file()}

            def check(head, expected=b"HOLD\n"):
                before = snapshot()
                result = subprocess.run([sys.executable, "-I", "-B", CLI, root/".git", base, head],
                                        capture_output=True, env=env)
                self.assertEqual((result.returncode, result.stdout, result.stderr),
                                 (2 if expected == b"HOLD\n" else 0, expected, b""))
                self.assertEqual(before, snapshot())

            check(good, b"PASS 1\n")
            for change in [dict(events=""), dict(events=save), dict(content="other"),
                           dict(mode=0o755), dict(tasks=queue.replace("toy", "edit")),
                           dict(tasks=queue.replace("{", '{"task":"hidden",')),
                           dict(events=claim.replace("{", '{"note":"hidden",')),
                           dict(content="x" * 1048577)]:
                check(commit(commit(base, **change)))
            check(commit())
            check(commit(base, good))
            check("HEAD")
            check(good[:10])
            check("f"*40)
            bad = commit(base, content="different")
            git("replace", bad, good)
            check(bad)
