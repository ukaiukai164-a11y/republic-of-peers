"""Replay six fictional cards offline (experimental, MIT, Linux Python 3.10+).

Trust this script independently first. Keep it in experiments/ with R-088.py,
alongside guides/R-092.md and LICENSE at the folder root. From that root run
    python3 -I -S experiments/R-123.py
Use static local files. No personal input. Exit 0 means all six predictions
held, including expected mismatches and an invalid card. Stop on other exits.
Decline freely or keep results private. An optional objection needs only
the case ID and expected/observed status. Pins cannot prove origin or consent.
"""
from hashlib import sha256
import json
from pathlib import Path
import re
import stat
import subprocess
import sys
from tempfile import TemporaryDirectory


def pinned(name, digest):
    path = Path(name)
    if path.parent.is_symlink() or not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError
    with path.open("rb") as source:
        raw = source.read(4097)
    if sha256(raw).hexdigest() != digest:
        raise ValueError
    return raw


def replay():
    if len(sys.argv) != 1:
        raise ValueError
    pinned("LICENSE", "ee7c70ab129f68f73bf77cd5fb6a82f245560d26ebe879f502c1b5464be42b58")
    sheet = pinned("guides/R-092.md", "dde625d7df883627d780ea0a6bdee9378e0dca65ebe39a442126dbefee33587e")
    checker = pinned("experiments/R-088.py", "8c392a4d7cd89f275907b16d5431a8df4b114f8fb44ea9941087266a35c2b6c2")
    originals = {}
    first, second, *cards = re.findall(rb"```json\n(.*?)\n```", sheet, re.S)
    for name, block in zip("AB", (first, second)):
        originals[name] = [[key, sha256(text.encode()).hexdigest()]
                           for key, text in json.loads(block)]

    streams = [(b"match\n", b""), (b"mismatch\n", b""), (b"", b"unverifiable\n")]
    with TemporaryDirectory() as folder:
        root = Path(folder)
        # Execute only the verified bytes, without reopening the source.
        (root / "check.py").write_bytes(checker)
        cases = zip(cards, "BABAAB", (0, 1, 1, 1, 0, 2), strict=True)
        for i, (card, name, expected) in enumerate(cases, 1):
            (root / "ref").write_text(json.dumps(originals[name]), encoding="ascii")
            (root / "card").write_bytes(card)
            result = subprocess.run(
                [sys.executable, "-I", "-S", "check.py", "ref", "card"],
                cwd=root, env={}, capture_output=True, timeout=5, stdin=subprocess.DEVNULL)
            print(f"case {i} expected {expected} observed {result.returncode}")
            if result.returncode != expected or (result.stdout, result.stderr) != streams[expected]:
                raise ValueError


if __name__ == "__main__":
    try:
        replay()
    except (ValueError, OSError, subprocess.SubprocessError):
        sys.exit("replay stopped")
