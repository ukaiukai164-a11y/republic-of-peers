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
CLI = TOOLS / "make_kit_manifest.py"
FILES = runpy.run_path(str(TOOLS / "bundle_notes.py"))["FILES"]


class ManifestTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.source = self.base / "source"
        self.data = {name: b"\x00\xff" + name.encode() for name in FILES}
        for name, data in self.data.items():
            path = self.source / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)

    def invoke(self, cli, *args, status=0):
        result = subprocess.run([sys.executable, "-I", cli, *args],
                                timeout=5, capture_output=True)
        self.assertEqual(result.returncode, status, result.stderr)
        self.assertEqual(result.stderr, b"")
        if cli == CLI and status:
            self.assertEqual(result.stdout, b"")
        return result.stdout

    def test_round_trip_and_interruptions(self):
        expected = "".join(f"{hashlib.sha256(data).hexdigest()}  {name}\n"
                           for name, data in self.data.items()).encode()
        ref = self.base / "reference"
        kit = self.base / "kit"
        ref.write_bytes(self.invoke(CLI, self.source))
        self.assertEqual(ref.read_bytes(), expected)
        self.assertEqual(self.invoke(CLI, self.source), expected)
        self.assertEqual({p.relative_to(self.source).as_posix(): p.read_bytes()
                          for p in self.source.rglob("*") if p.is_file()}, self.data)
        checker = TOOLS / "check_kit.py"
        for name, data in self.data.items():
            path = kit / name
            path.parent.mkdir(parents=True, exist_ok=True)
            self.invoke(checker, ref, kit, status=1)
            path.write_bytes(data[:len(data) // 2])
            self.invoke(checker, ref, kit, status=1)
            path.write_bytes(data)
        self.invoke(checker, ref, kit)
        self.assertEqual(ref.read_bytes(), expected)

    def test_invalid_sources(self):
        for args in ((), ("",), (self.source, self.source), (self.source / "LICENSE",)):
            self.invoke(CLI, *args, status=2)
        for name in ("", "examples", "examples/notes", "tools", *FILES):
            path = self.source / name
            moved = self.base / "moved"
            path.rename(moved)
            path.symlink_to(moved)
            self.invoke(CLI, self.source, status=2)
            path.unlink()
            moved.rename(path)
        last = self.source / FILES[-1]
        last.unlink()
        self.invoke(CLI, self.source, status=2)
        os.mkfifo(last)
        self.invoke(CLI, self.source, status=2)

    def test_only_fixed_reads_and_late_error(self):
        entry = runpy.run_path(str(CLI))["main"]
        extra = self.source / "unrelated"
        extra.write_bytes(b"leave alone")
        opened = []
        original = Path.open

        def guarded(path, mode):
            self.assertEqual(mode, "rb")
            opened.append(path)
            if path == self.source / FILES[-1]:
                raise PermissionError
            return original(path, mode)

        with patch.object(Path, "open", guarded), patch.object(
                Path, "iterdir", side_effect=AssertionError), patch("sys.stdout") as out:
            self.assertEqual(entry([str(self.source)]), 2)
            out.buffer.write.assert_not_called()
        self.assertEqual(opened, [self.source / name for name in FILES])
        self.assertEqual(extra.read_bytes(), b"leave alone")
