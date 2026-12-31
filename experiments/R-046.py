"""Linux-only observation of the unchanged R-045 verifier with a local promisor."""
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile

CLI = Path(__file__).resolve().parents[1] / "tools/check_sources.py"


def experiment(tmp):
    root = tmp / "fixture"
    root.mkdir()
    counter = root / "calls"
    counter.touch()
    helper = root / "count"
    helper.write_text('#!/bin/sh\nprintf x >> "$(dirname "$0")/calls"\nexit 1\n')
    helper.chmod(0o700)
    env = dict(PATH=os.defpath, HOME=str(root), GIT_CONFIG_NOSYSTEM="1",
               GIT_CONFIG_GLOBAL=os.devnull, GIT_ALLOW_PROTOCOL="ext", LC_ALL="C")

    def git(*args, data=b""):
        settings = env.copy()
        if args[0] == "commit":
            for role in ("AUTHOR", "COMMITTER"):
                settings[f"GIT_{role}_NAME"] = "RoP Worker"
                settings[f"GIT_{role}_EMAIL"] = "worker@rop.invalid"
        return subprocess.run(["git", *args], cwd=root, env=settings, input=data,
                              capture_output=True, timeout=10, check=True).stdout

    print(git("--version").decode().strip())
    git("init", "-q", "--template=")
    (root / "docs").mkdir()
    rows = []
    for i in range(12):
        name = f"docs/{i}.md"
        body = f"fictional marker {i}".encode()
        (root / name).write_bytes(body)
        rows.append(f"{name} {hashlib.sha256(body).hexdigest()}")
    git("add", "docs")
    git("commit", "-qm", "fixture")
    commit = git("rev-parse", "HEAD").decode().strip()
    (root / "manifest").write_text("".join(f"{commit} {row}\n" for row in rows))
    oid = git("rev-parse", "HEAD:docs/11.md").decode().strip()
    # Mark a pack containing the commit and trees as promised.
    pack = git("pack-objects", "--stdout", "--revs", "--filter=blob:none", data=b"HEAD\n")
    git("index-pack", "--stdin", "--promisor", data=pack)
    git("config", "remote.mock.url", "ext::./count")
    git("config", "remote.mock.promisor", "true")
    git("config", "remote.mock.partialclonefilter", "blob:none")

    def snapshot():
        return {p: (p.stat().st_mode, p.read_bytes()) for p in root.rglob("*") if p.is_file()}

    def observe(command, expected, output=None):
        trace = tmp / "trace"
        before = snapshot()
        result = subprocess.run(["strace", "-f", "-e", "trace=execve,connect",
                                 "-o", str(trace), *command], cwd=root, env=env,
                                input=b"", capture_output=True, timeout=20)
        log = trace.read_text()
        fetch = sum('"fetch"' in line for line in log.splitlines())
        calls = len(counter.read_bytes()) - len(before[counter][1])
        print("exit", result.returncode, "fetch", fetch, "helper", calls)
        assert "connect(" not in log and "execve(" in log
        if output is None:
            assert result.returncode != 0 and calls > 0 and fetch > 0
        else:
            assert result.returncode == expected and result.stdout == output
            assert result.stderr == b"" and calls == fetch == 0
            assert before == snapshot()

    cmd = [sys.executable, "-I", str(CLI), ".git", "manifest"]
    observe(cmd, 0, b"12 sources match\n")
    (root / ".git/objects" / oid[:2] / oid[2:]).rename(tmp / "withheld")
    assert git("--no-lazy-fetch", "rev-list", "--objects", "--missing=print",
               "HEAD").splitlines().count(b"?" + oid.encode()) == 1
    observe(["git", "cat-file", "blob", oid], None)
    observe(cmd, 1, b"unverified\n")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    with tempfile.TemporaryDirectory() as tmp:
        experiment(Path(tmp).resolve())
