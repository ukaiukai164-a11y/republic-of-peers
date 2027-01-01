"""Offline CLI regression tests on fictional notes."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class ReferenceTest(unittest.TestCase):
    def test_round_trip_and_limits(self):
        scripts = Path(__file__).resolve().parents[1] / "experiments"
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / "notes"

            def call(code, script, *args):
                result = subprocess.run(
                    [sys.executable, "-I", "-S", scripts / script, *args],
                    cwd=root, capture_output=True, timeout=10)
                self.assertEqual(result.returncode, code, result.stderr)

            def make(code, name="ref", path="notes"):
                call(code, "R-164.py", path, name)

            notes = [["proposal", "Start"], ["異議", "No"]]
            source.write_bytes(json.dumps(notes, ensure_ascii=False).encode())
            make(0)
            saved = (root / "ref").read_bytes()
            for rows, code in [(notes, 0), (notes[:1], 1), ([], 1),
                               (notes[::-1], 1), (notes * 2, 1),
                               ([notes[0], ["異議", "Yes"]], 1), ([[" ", "x"]], 2)]:
                source.write_bytes(json.dumps(rows).encode())
                call(code, "R-088.py", "ref", "notes")
            source.write_bytes(b'[["new","note"]]')
            make(2)
            self.assertEqual(saved, (root / "ref").read_bytes())
            (root / "link").symlink_to(source)
            (root / "parent").symlink_to(root)
            os.mkfifo(root / "pipe")
            for path in ("link", "parent/notes", "pipe", ".", "missing"):
                make(2, "bad", path)
            make(2, "link")
            self.assertEqual(source.read_bytes(), b'[["new","note"]]')
            limit = 1024 * 1024
            source.write_bytes(source.read_bytes().ljust(limit))
            make(0, "boundary")
            for bad in (source.read_bytes() + b" ", b"", b"[]", b"[", b"\xff",
                        b'[[" ","x"]]', b'[["a",1]]', b'[["a",""],["a","b"]]',
                        br'[["a","\ud800"]]'):
                source.write_bytes(bad)
                make(2, "bad")
            # One pair of empty strings plus a 64-character digest and LF.
            overhead = len(json.dumps([["", "0" * 64]])) + 1
            for extra in (0, 1):
                key = "a" * (limit - overhead + extra)
                source.write_bytes(json.dumps([[key, ""]]).encode())
                self.assertLess(source.stat().st_size, limit)
                if extra:
                    make(2, "bad")
                else:
                    make(0, "full")
                    self.assertEqual((root / "full").stat().st_size, limit)
                    call(0, "R-088.py", "full", "notes")
            self.assertFalse((root / "bad").exists())
