"""Fixed offline verification from a trusted checkout with a local .git directory."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
F = "1d4eef1242b276f8185dfe7bc6c75be529954d7d"
L = "a2b4a25077d5e92482d4dcf91fbb7ee3c6602c54"
W = "3d2c35955d8859aee8caa04d5247e7340852d8d2"
B = "205dec4e8d120beea663b84fdc11ef9e893096be"
END = "2bf37b7d8e67fc2ebeb51ac50a8f86c83189a859"
LOG = "work/events.jsonl"
AUDIT = "tools/audit_interval.py"
SYNC = "experiments/R-060.py"
CODE = {
    AUDIT: "7db0e509fb8e14512bbc7165c7c39cd79489cf9dfa27480a3578f588452f0b89",
    SYNC: "fed55a29bd5873396f22cf75c90aaafcae48addd60a0cd9742e49156242a6540",
    "tools/rop.py": "620def75e60bea5c8a1aa65440a86716701b96e6537505b96c9dd3e3d386180e",
    "tools/reserve.py": "a42dd3baa6ed6a4db08c3bb9115cb7388b77edf82f518572e30b1e0e2bdd81f2",
}


def require(condition):
    if not condition:
        raise ValueError


def run(*args):
    return subprocess.check_output(args, cwd=ROOT, timeout=24, stderr=subprocess.DEVNULL,
                                   stdin=subprocess.DEVNULL, env={"PATH": os.environ["PATH"],
                                   "GIT_ALLOW_PROTOCOL": "", "GIT_CONFIG_NOSYSTEM": "1",
                                   "GIT_CONFIG_GLOBAL": os.devnull})


def git(*args):
    return run("git", "--no-replace-objects", "--no-lazy-fetch", "--git-dir=.git", *args)


def files(ref):
    entries = {}
    for line in git("ls-tree", "-rz", ref).split(b"\0")[:-1]:
        info, path = line.decode().split("\t", 1)
        require(path not in entries)
        entries[path] = info
    return entries


def genesis(before, after, parents, raw):
    require(parents == [F] and LOG not in before)
    require(before["work/queue.json"] == "100644 blob 2f3c8c1df9941e2a20c5bc9a9d37b7e4bda16e23")
    require(after == {**before, LOG: "100644 blob b643944261a0664ed076fcce8408a1e060f5f222"})
    require(raw.endswith(b"\n") and raw.count(b"\n") == 1)
    require(json.loads(raw) == dict(at="2026-12-31T17:22:47+00:00", id="R-001",
                                    event="claim", run="aede463e3beac8ce", note="started"))


def verify():
    for path, digest in CODE.items():
        require(hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest)
    genesis(files(F), files(L), git("log", "-1", "--format=%P", L).decode().split(),
            git("cat-file", "blob", L + ":" + LOG))
    python = (sys.executable, "-I", "-B")
    require(run(*python, AUDIT, ".git", L, W) == b"PASS 89\n")
    require(run(*python, SYNC) == b"transition PASS, synthetic negatives 6 false passes 0\n")
    require(run(*python, AUDIT, ".git", B, END) == b"PASS 90\n")


def main():
    try:
        require(len(sys.argv) == 1)
        verify()
    except Exception:
        print("HOLD")
        return 2
    print("PASS genesis | linear 89 | sync | linear 90")
    return 0


if __name__ == "__main__":
    sys.exit(main())
