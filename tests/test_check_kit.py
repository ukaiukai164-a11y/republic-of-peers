import hashlib
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

TOOLS = Path(__file__).resolve().parents[1] / "tools"
CLI = TOOLS / "check_kit.py"
FILES = runpy.run_path(str(TOOLS / "bundle_notes.py"))["FILES"]


class KitTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.kit = self.base / "kit"
        self.kit.mkdir()
        self.ref = self.base / "manifest"
        self.data = {name: ("fixture " + name).encode() for name in FILES}
        self.valid = "".join(f"{hashlib.sha256(data).hexdigest()}  {name}\n"
                             for name, data in self.data.items()).encode()
        self.ref.write_bytes(self.valid)

    def check(self, code):
        result = subprocess.run([sys.executable, "-I", CLI, self.ref, self.kit],
                                capture_output=True, timeout=5)
        self.assertEqual(result.returncode, code, result.stderr)
        self.assertEqual(result.stderr, b"")
        self.assertEqual(result.stdout, [b"match\n", b"invalid kit\n",
                                         b"invalid reference or usage\n"][code])

    def populate(self):
        for name, data in self.data.items():
            path = self.kit / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)

    def test_before_and_mid_write_at_every_boundary(self):
        for name, data in self.data.items():
            path = self.kit / name
            path.parent.mkdir(parents=True, exist_ok=True)
            self.check(1)
            path.write_bytes(data[:len(data) // 2])
            self.check(1)
            path.write_bytes(data)
        self.check(0)
        self.assertEqual(self.ref.read_bytes(), self.valid)
        self.assertEqual({str(p.relative_to(self.kit)): p.read_bytes()
                          for p in self.kit.rglob("*") if p.is_file()}, self.data)

    def test_damage_and_extras(self):
        self.populate()
        extra = self.kit / "unexpected"
        extra.mkdir()
        self.check(1)
        extra.rmdir()
        extra.touch()
        self.check(1)
        extra.unlink()
        file = self.kit / "LICENSE"
        file.write_bytes(b"changed")
        self.check(1)
        file.unlink()
        self.check(1)
        os.mkfifo(file)
        self.check(1)

    def test_links_to_matching_entries(self):
        self.populate()
        for name in ("", "examples", "examples/notes", "tools", *FILES):
            path = self.kit / name
            moved = self.base / "moved"
            path.rename(moved)
            path.symlink_to(moved)
            self.check(1)
            path.unlink()
            moved.rename(path)

    def test_bad_references_first(self):
        self.ref.unlink()
        self.check(2)
        raw = self.valid
        for bad in (b"", raw[:-1], raw + raw, raw[1:], b"z" + raw[1:],
                    raw.replace(b"LICENSE", b"../LICENSE"),
                    raw.replace(b"LICENSE", b"/LICENSE"),
                    raw.replace(b"LICENSE", b"tools/check_export.py"),
                    raw.split(b"\n", 1)[1], raw + b"\xff\n"):
            self.ref.write_bytes(bad)
            self.check(2)
        entry = runpy.run_path(str(CLI))["main"]
        with patch.dict(entry.__globals__, matches=unittest.mock.Mock()) as scope:
            self.assertEqual(entry([self.ref, self.kit]), 2)
            scope["matches"].assert_not_called()
