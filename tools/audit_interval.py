"""Offline ledger interval check for a trusted SHA-1 Git database."""
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rop import Board

PINS = ("AGENTS.md", "OPERATIONS.md", "CONSTITUTION.md", "DECLARATION.md",
        "LICENSE", "tools/rop.py", "tools/reserve.py")
QUEUE, LOG = "work/queue.json", "work/events.jsonl"
SHA = re.compile("[0-9a-f]{40}")


def require(ok):
    if not ok:
        raise ValueError


def unique(items):
    result = dict(items)
    require(len(items) == len(result))
    return result


def parse(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
                      parse_constant=lambda _: require(False))


def audit(database, base, head):
    require(SHA.fullmatch(base) and SHA.fullmatch(head))
    deadline = time.monotonic() + 20
    remaining = 32 << 20
    env = dict(PATH=os.environ["PATH"], GIT_CONFIG_NOSYSTEM="1",
               GIT_CONFIG_GLOBAL=os.devnull, GIT_ALLOW_PROTOCOL="",
               GIT_NO_LAZY_FETCH="1", GIT_NO_REPLACE_OBJECTS="1",
               GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0")
    command = ["git", "--no-lazy-fetch", "--no-replace-objects",
               "--git-dir=" + str(Path(database).resolve(strict=True))]

    def git(*args, data=b""):
        nonlocal remaining
        require(time.monotonic() < deadline)
        output = subprocess.check_output(command + list(args), env=env, input=data,
                                         stderr=subprocess.DEVNULL,
                                         timeout=deadline - time.monotonic())
        remaining -= len(output)
        require(remaining >= 0)
        return output

    def read(oid, kind):
        info = git("cat-file", "--batch-check", data=(oid+"\n").encode()).split()
        require(len(info) == 3 and info[:2] == [oid.encode(), kind.encode()])
        size = int(info[2])
        require(0 <= size <= min(1 << 20, remaining))
        data = git("cat-file", kind, oid)
        require(len(data) == size)
        return data

    chain = []
    while True:
        require(len(chain) < 129 and SHA.fullmatch(head))
        headers = read(head, "commit").split(b"\n\n", 1)[0].splitlines()
        chain.append(head)
        if head == base:
            break
        head, = [line[7:].decode("ascii") for line in headers if line.startswith(b"parent ")]

    old, prefix, pins = [], b"", None
    for commit in reversed(chain):
        entries = {}
        paths = (*PINS, QUEUE, LOG)
        for line in git("ls-tree", "-z", commit, "--", *paths).split(b"\0")[:-1]:
            mode, kind, oid, path = line.decode("ascii").split()
            require(mode in ("100644", "100755") and kind == "blob"
                    and SHA.fullmatch(oid) and path in paths and path not in entries)
            entries[path] = mode, oid
        current = [entries[p] for p in PINS]
        if pins is None:
            pins = current
            for _, oid in pins:
                read(oid, "blob")
        require(current == pins)
        tasks = parse(read(entries[QUEUE][1], "blob"))
        log = read(entries[LOG][1], "blob")
        require(tasks[:len(old)] == old and log.startswith(prefix))
        require(not log or log.endswith(b"\n"))
        board = Board(tasks)
        for line in log.split(b"\n")[:-1]:
            board.apply(parse(line))
        old, prefix = tasks, log
    require(time.monotonic() < deadline)
    return len(chain) - 1


def timeout(*_):
    raise TimeoutError


if __name__ == "__main__":
    if sys.argv[1:] == ["--help"]:
        print("audit_interval.py GIT_DIR BASE_SHA HEAD_SHA (trusted local SHA-1, 128 steps)")
        sys.exit(0)
    try:
        signal.signal(signal.SIGALRM, timeout)
        signal.alarm(21)
        steps = audit(*sys.argv[1:])
    except Exception:
        print("HOLD")
        sys.exit(2)
    finally:
        signal.alarm(0)
    print("PASS", steps)
