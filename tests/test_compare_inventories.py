import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOLS = Path(__file__).resolve().parents[1] / "tools"


def encode(rows):
    return json.dumps(rows).encode()


class Comparison(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.old = self.root / "private-old"
        self.new = self.root / "private-new"
        notes = self.root / "fiction"
        notes.write_bytes(encode([["異議", "fictional body"], ["two", "x"], ["three", "y"]]))
        self.raw = subprocess.check_output(
            [sys.executable, "-I", TOOLS / "make_inventory.py", notes])
        self.old.write_bytes(self.raw)

    def check(self, paths, expected=None):
        p = subprocess.run([sys.executable, "-I", TOOLS / "compare_inventories.py",
                            *paths], capture_output=True, timeout=4)
        if expected is None:
            self.assertEqual((p.returncode, p.stdout, p.stderr),
                             (2, b"", b"unverifiable\n"))
        else:
            line = "added=%d removed=%d changed=%d reordered=%d\n" % expected
            self.assertEqual((p.returncode, p.stdout, p.stderr),
                             (int(any(expected)), line.encode(), b""))

    def test_valid_both_directions(self):
        a, b, c = json.loads(self.raw)
        d = ["extra", "d"*64]
        edit = [b[0], "e"*64]
        for rows, counts in [
            ([a,b,c], (0,0,0,0)), ([d,a,b,c], (1,0,0,0)),
            ([b,c], (0,1,0,0)), ([a,edit,c], (0,0,1,0)),
            ([b,a,c], (0,0,0,1)), ([d,b,c], (1,1,0,0)),
            ([c,d,edit], (1,1,1,1)), ([d], (1,3,0,0)),
        ]:
            self.new.write_bytes(encode(rows))
            self.check([self.old, self.new], counts)
            plus, minus, changed, flag = counts
            self.check([self.new, self.old], (minus, plus, changed, flag))
            self.assertEqual(self.old.read_bytes(), self.raw)
            self.assertEqual(self.new.read_bytes(), encode(rows))

    def test_invalid(self):
        a, b, c = json.loads(self.raw)
        for raw in [b"", b"[]", encode([a,a]), encode([[a[0],"g"*64]]),
                    encode([a,[a[0],b[1]]]), b"{}", b"\xff", b"[",
                    encode([[" ",a[1]]]), encode([[1,a[1]]]),
                    encode([["x",None]]), encode([["x","A"*64]]),
                    encode([["\ud800",a[1]]]), b"["*2000+b"]"*2000]:
            self.new.write_bytes(raw)
            self.check([self.old, self.new])
            self.check([self.new, self.old])
            self.assertEqual(self.new.read_bytes(), raw)
            self.assertEqual(self.old.read_bytes(), self.raw)

    def test_size_and_paths(self):
        exact = self.raw.ljust(1024*1024)
        self.new.write_bytes(exact)
        self.check([self.old, self.new], (0,0,0,0))
        self.new.write_bytes(exact+b" ")
        self.check([self.old, self.new])
        link = self.root / "alias"
        link.symlink_to(self.old)
        parent = self.root / "via"
        parent.symlink_to(self.root)
        fifo = self.root / "pipe"
        os.mkfifo(fifo)
        for path in (link, parent/self.old.name, fifo, self.root, self.root/"absent"):
            self.check([path, self.old])
        self.check([])
        self.check([self.old]*3)
        self.assertEqual(self.old.read_bytes(), self.raw)
        self.assertEqual(self.new.read_bytes(), exact+b" ")
