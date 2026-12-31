from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


TOOLS = Path(__file__).resolve().parents[1] / "tools"
NOTES = [["P", "提案"], ["異議", "異議：実名の強制に反対。"], ["R", "再検討\n"]]


def cli(tool, *paths):
    return subprocess.run([sys.executable, "-I", TOOLS / tool, *paths],
                          capture_output=True, timeout=5)


class InventoryCLI(unittest.TestCase):
    def test_round_trip(self):
        with TemporaryDirectory() as tmp:
            source = Path(tmp, "reviewed.json")
            original = json.dumps(NOTES, ensure_ascii=False).encode()
            source.write_bytes(original)
            result = cli("make_inventory.py", source)
            self.assertEqual(result.returncode, 0)
            self.assertEqual(result.stderr, b"")
            self.assertEqual(source.read_bytes(), original)
            expected = [[k, sha256(v.encode()).hexdigest()] for k, v in NOTES]
            self.assertEqual(json.loads(result.stdout), expected)
            reference = Path(tmp, "inventory.json")
            reference.write_bytes(result.stdout)
            received = Path(tmp, "received.json")
            for rows, code in [(NOTES, 0), (NOTES[::2], 1)]:
                received.write_text(json.dumps(rows), encoding="utf-8")
                checked = cli("check_export.py", reference, received)
                self.assertEqual(checked.returncode, code)

    def test_reject_without_partial_output(self):
        with TemporaryDirectory() as tmp:
            source = Path(tmp, "secret.json")
            for raw in (b"", b"[]", b"{}", b"\xff", b'["secret"',
                        b'[["A","secret"],["A","other"]]', b'[[" ","secret"]]',
                        b'[["A","secret"],["B",0]]', b'[["A"]]',
                        br'[["A","\ud800"]]'):
                with self.subTest(raw=raw):
                    source.write_bytes(raw)
                    result = cli("make_inventory.py", source)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertEqual(result.stdout, b"")
                    self.assertNotIn(b"secret", result.stderr)
                    self.assertEqual(source.read_bytes(), raw)
