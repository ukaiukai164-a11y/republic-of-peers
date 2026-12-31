from contextlib import redirect_stdout
import io
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import verify_history as runner


class FixedHistory(unittest.TestCase):
    def test_hold(self):
        before = {"work/queue.json": "100644 blob 2f3c8c1df9941e2a20c5bc9a9d37b7e4bda16e23"}
        after = {**before, runner.LOG: "100644 blob b643944261a0664ed076fcce8408a1e060f5f222"}
        claim = (b'{"at":"2026-12-31T17:22:47+00:00","id":"R-001","event":"claim",'
                 b'"run":"aede463e3beac8ce","note":"started"}\n')
        runner.genesis(before, after, [runner.F], claim)
        for name, first, second, parents in [
            ("missing", before, before, runner.F),
            ("already exists", after, after, runner.F),
            ("extra path", before, dict(after, unexpected="toy"), runner.F),
            ("wrong parent", before, after, "unknown"),
            ("bad claim", before, after, runner.F),
        ]:
            raw = b"{}\n" if name == "bad claim" else claim
            with self.subTest(name=name), patch.object(sys, "argv", ["runner"]), \
                    patch.object(runner, "files", side_effect=[first, second]), \
                    patch.object(runner, "git", side_effect=[parents.encode(), raw]), \
                    patch.object(runner, "run") as downstream, redirect_stdout(io.StringIO()) as out:
                self.assertEqual(runner.main(), 2)
                self.assertEqual(out.getvalue(), "HOLD\n")
                downstream.assert_not_called()
