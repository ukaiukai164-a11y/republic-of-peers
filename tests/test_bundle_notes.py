import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
FILES = {"LICENSE", "examples/notes/README.md", "examples/notes/reviewed.json"}
FILES.update(f"tools/{tool}.{ext}" for ext in ("py", "md")
             for tool in ("check_export", "make_inventory", "copy_approved"))


def run(root, tool, *args):
    return subprocess.run([sys.executable, "-I", f"tools/{tool}.py", *args],
                          cwd=root, capture_output=True, timeout=5)


class NotesBundle(unittest.TestCase):
    def test_detached(self):
        with TemporaryDirectory() as tmp:
            kit = Path(tmp, "kit")
            with TemporaryDirectory() as checkout:
                src = Path(checkout)
                for name in FILES | {"tools/bundle_notes.py"}:
                    (src / name).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(ROOT / name, src / name)
                (src / "tools/private.log").write_text("fictional")
                self.assertEqual(run(src, "bundle_notes", kit).returncode, 0)
                self.assertNotEqual(run(src, "bundle_notes", kit).returncode, 0)
                for name in FILES:
                    self.assertEqual((src / name).read_bytes(), (kit / name).read_bytes())
                sample = src / "examples/notes/reviewed.json"
                sample.rename(src / "original")
                sample.symlink_to(src / "original")
                self.assertNotEqual(run(src, "bundle_notes", kit.parent / "bad").returncode, 0)
                sample.unlink()
                sample.mkdir()
                self.assertNotEqual(run(src, "bundle_notes", kit.parent / "bad2").returncode, 0)
            self.assertFalse(src.exists())
            self.assertEqual({str(p.relative_to(kit)) for p in kit.rglob("*")},
                             FILES | {"tools", "examples", "examples/notes"})
            for doc in kit.rglob("*.md"):
                for link in re.findall(r"\]\(([^)]+)\)", doc.read_text()):
                    self.assertIn(str((doc.parent / link).resolve().relative_to(kit)), FILES)
            sample = kit / "examples/notes/reviewed.json"
            index = run(kit, "make_inventory", sample)
            self.assertEqual(index.returncode, 0)
            ref = kit.parent / "index"
            ref.write_bytes(index.stdout)
            copy = kit.parent / "copy"
            digest = hashlib.sha256(sample.read_bytes()).hexdigest()
            self.assertEqual(run(kit, "copy_approved", sample, copy, "--approve", digest).returncode, 0)
            self.assertEqual(run(kit, "check_export", ref, copy).returncode, 0)
            notes = json.loads(copy.read_bytes())
            self.assertEqual(notes[1][0], "D")
            copy.write_text(json.dumps(notes[::2]))
            self.assertEqual(run(kit, "check_export", ref, copy).returncode, 1)
