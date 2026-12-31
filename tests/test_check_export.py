from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


CLI = Path(__file__).resolve().parents[1] / "tools" / "check_export.py"
NOTES = [["P", "提案"], ["D", "異議：実名の強制に反対。"], ["R", "再審議"]]
INDEX = [[key, sha256(text.encode()).hexdigest()] for key, text in NOTES]


def encode(value):
    return value if isinstance(value, bytes) else json.dumps(value).encode()


class ExportCLI(unittest.TestCase):
    def verify(self, code, notes=NOTES, index=INDEX):
        with TemporaryDirectory() as tmp:
            a, b = Path(tmp, "secret-index"), Path(tmp, "secret-notes")
            a.write_bytes(encode(index))
            b.write_bytes(encode(notes))
            p = subprocess.run([sys.executable, "-I", CLI, a, b],
                               cwd=tmp, capture_output=True, timeout=5)
            self.assertEqual(p.returncode, code)
            self.assertEqual(p.stdout, (b"match\n", b"mismatch\n", b"unverifiable\n")[code])
            self.assertEqual(p.stderr, b"")
            self.assertEqual(a.read_bytes(), encode(index))
            self.assertEqual(b.read_bytes(), encode(notes))

    def test_match(self):
        self.verify(0)

    def test_mismatch(self):
        for notes in (NOTES[::2], NOTES + NOTES[:1], NOTES[::-1],
                      [NOTES[0], ["D", "secret"], NOTES[2]], []):
            with self.subTest(notes=notes):
                self.verify(1, notes)

    def test_invalid(self):
        for bad in (b'{"secret":', b'\xff', {}, [[1, "secret"]],
                    [["D", None]], [["D"]], [["D", "\ud800"]]):
            with self.subTest(bad=bad):
                self.verify(2, notes=bad)
                self.verify(2, index=bad)
        for bad in ([], INDEX * 2, [["P", "bad digest"]]):
            self.verify(2, index=bad)
