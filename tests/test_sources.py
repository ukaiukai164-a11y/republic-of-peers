import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / "tools/check_sources.py"


class Sources(unittest.TestCase):
    def test_offline(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            env = dict(PATH=os.defpath, HOME=tmp, GIT_CONFIG_NOSYSTEM="1",
                       GIT_ALLOW_PROTOCOL="", GIT_CONFIG_GLOBAL=os.devnull)

            def git(*args):
                settings = env.copy()
                if args[0] == "commit":
                    for role in ("AUTHOR", "COMMITTER"):
                        settings[f"GIT_{role}_NAME"] = "RoP Worker"
                        settings[f"GIT_{role}_EMAIL"] = "worker@rop.invalid"
                return subprocess.check_output(["git", *args], cwd=root,
                                               env=settings).decode().strip()

            git("init", "-q", "--template=")
            (root / "docs").mkdir()
            data = b"fictional private marker"
            for i in range(12):
                (root / f"docs/{i}.md").write_bytes(data)
            git("add", "docs")
            git("commit", "-qm", "fixture")
            c = git("rev-parse", "HEAD")
            (root / "docs/0.md").write_bytes(b"different")
            git("commit", "-qam", "replacement")
            git("replace", c, "HEAD")
            h = hashlib.sha256(data).hexdigest()
            rows = [f"{c} docs/{i}.md {h}\n" for i in range(12)]
            manifest = root / "manifest"

            def snapshot():
                return {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}

            def check(lines, expected):
                manifest.write_bytes("".join(lines).encode())
                before = snapshot()
                result = subprocess.run([sys.executable, "-I", str(CLI), ".git", "manifest"],
                                        cwd=root, capture_output=True, env=env)
                self.assertEqual(result.returncode, expected)
                self.assertEqual(result.stderr, b"")
                self.assertEqual(result.stdout, b"unverified\n" if expected else b"12 sources match\n")
                self.assertEqual(snapshot(), before)

            check(rows, 0)
            for bad in [rows[0].replace(c, "0"*40), rows[0].replace(c, c[:8]),
                        rows[0].replace(c, "HEAD"), rows[0].replace(h, "0"*64),
                        rows[0].replace("0.md", "missing.md"), rows[1],
                        rows[0].replace("docs/", "../"), rows[0].replace("docs/", "/docs/")]:
                check([bad] + rows[1:], 1)
            check(rows[:-1], 1)
