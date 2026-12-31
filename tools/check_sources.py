"""Check twelve local source blobs against an independently trusted manifest."""
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys


def git(directory, *args):
    env = dict(PATH=os.defpath, GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_ALLOW_PROTOCOL="", GIT_TERMINAL_PROMPT="0", GIT_OPTIONAL_LOCKS="0")
    return subprocess.run(
        ["git", "--no-lazy-fetch", "--no-replace-objects", "--literal-pathspecs",
         "--git-dir=" + str(directory), *args], env=env, check=True,
        stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        timeout=10).stdout


def verify(directory, manifest):
    lines = manifest.read_bytes().split(b"\n")
    if len(lines) != 13 or lines.pop() != b"":
        return False
    rows = {}
    for line in lines:
        commit, path, digest = line.decode("ascii").split(" ")
        if (not re.fullmatch("[0-9a-f]{40}", commit)
                or not re.fullmatch(r"[A-Za-z0-9_-]+/[A-Za-z0-9_-]+\.md", path)
                or not re.fullmatch("[0-9a-f]{64}", digest) or path in rows):
            return False
        rows[path] = commit, digest
    for path, (commit, digest) in rows.items():
        if git(directory, "cat-file", "-t", commit) != b"commit\n":
            return False
        entry = git(directory, "ls-tree", "-z", commit, "--", path)
        match = re.fullmatch(rb"100644 blob ([0-9a-f]{40})\t" +
                             re.escape(path.encode()) + b"\0", entry)
        if not match:
            return False
        data = git(directory, "cat-file", "blob", match[1].decode())
        if hashlib.sha256(data).hexdigest() != digest:
            return False
    return True


if __name__ == "__main__":
    try:
        ok = len(sys.argv) == 3 and verify(Path(sys.argv[1]).resolve(), Path(sys.argv[2]))
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError):
        ok = False
    print("12 sources match" if ok else "unverified")
    sys.exit(0 if ok else 1)
