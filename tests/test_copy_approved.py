from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


TOOLS = Path(__file__).resolve().parents[1] / "tools"
ROWS = [["P", "提案"], ["D", "異議：実名の強制に反対。"], ["R", "再審議"]]
RAW = json.dumps(ROWS, ensure_ascii=False, indent=2).encode() + b"\r\n"
DIGEST = sha256(RAW).hexdigest()


def cli(name, *args):
    return subprocess.run([sys.executable, "-I", TOOLS / name, *args],
                          capture_output=True, timeout=5)


class ApprovedCopy(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.source = Path(folder.name, "candidate.json")
        self.dest = Path(folder.name, "copy.json")
        self.source.write_bytes(RAW)

    def copy(self, *args):
        return cli("copy_approved.py", self.source, self.dest, *args)

    def test_exact_copy_and_interoperability(self):
        inventory = cli("make_inventory.py", self.source)
        self.assertEqual(inventory.returncode, 0)
        reference = self.source.with_name("inventory.json")
        reference.write_bytes(inventory.stdout)
        self.assertEqual(self.copy("--approve", DIGEST).returncode, 0)
        self.assertEqual(self.source.read_bytes(), RAW)
        self.assertEqual(self.dest.read_bytes(), RAW)
        self.assertEqual(json.loads(self.dest.read_bytes()), ROWS)
        check = cli("check_export.py", reference, self.dest)
        self.assertEqual(check.returncode, 0)
        self.assertEqual(check.stdout.strip(), b"match")

    def test_refusals(self):
        for flags in [(), ("--refuse", DIGEST), ("--approve",),
                      ("--approve", "0" * 64)]:
            self.assertNotEqual(self.copy(*flags).returncode, 0)
            self.assertFalse(self.dest.exists())
        self.source.write_bytes(RAW + b" ")
        self.assertNotEqual(self.copy("--approve", DIGEST).returncode, 0)
        self.assertFalse(self.dest.exists())

    def test_invalid_even_with_matching_digest(self):
        for raw in (b"[", b"\xff", b"[]", b'[["A",2]]', b'[["A","x"],["A","y"]]'):
            self.source.write_bytes(raw)
            result = self.copy("--approve", sha256(raw).hexdigest())
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(self.dest.exists())
            self.assertEqual(self.source.read_bytes(), raw)

    def test_no_overwrite(self):
        self.dest.write_bytes(b"keep")
        self.assertNotEqual(self.copy("--approve", DIGEST).returncode, 0)
        self.assertEqual(self.dest.read_bytes(), b"keep")
