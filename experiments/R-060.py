"""Check a single public transition offline from the repository root."""
import hashlib
import json
import os
import subprocess
import time

W = "3d2c35955d8859aee8caa04d5247e7340852d8d2"
M = "7e73343b4c787e25de9b1f102dcf4c810483cf50"
S = "a6f90c9ea79173ec5fae6487d8ed9b465b9da237"
B = "205dec4e8d120beea663b84fdc11ef9e893096be"
OLD = "1d4eef1242b276f8185dfe7bc6c75be529954d7d"
HEAD = "ec66ae9083303ac174302a2856f5b93b838c99dc"
TREE = "afedaf875daa22f6f8c7eff19e2fd075dcb22a2a"
DECISION = "82693f093150551903fca0984511ab498489012dc90ea0f01a00c0d6925943f7"
DOCS = {"AGENTS.md", "OPERATIONS.md"}
PINS = DOCS | {"CONSTITUTION.md", "DECLARATION.md", "LICENSE", "tools/rop.py", "tools/reserve.py"}
LOG, QUEUE = "work/events.jsonl", "work/queue.json"
deadline = time.monotonic() + 10


def git(*args):
    env = dict(PATH=os.environ["PATH"], GIT_ALLOW_PROTOCOL="", GIT_CONFIG_NOSYSTEM="1",
               GIT_CONFIG_GLOBAL=os.devnull, GIT_OPTIONAL_LOCKS="0")
    return subprocess.check_output(["git", "--no-lazy-fetch", "--no-replace-objects",
                                    "--git-dir=.git", *args], env=env,
                                   timeout=deadline-time.monotonic(), stderr=subprocess.DEVNULL)


def read(ref, path):
    key = ref + ":" + path
    if int(git("cat-file", "-s", key)) > 1048576:
        raise ValueError
    return git("cat-file", "blob", key)


def metadata(ref):
    return git("log", "-1", "--format=%T %P", ref).decode().split()


def files(ref):
    result = {}
    for entry in git("ls-tree", "-rz", ref).split(b"\0")[:-1]:
        info, path = entry.split(b"\t", 1)
        result[path.decode()] = info
    return result


def matches(decision, parents, tree, actual, expected):
    return (decision == DECISION and parents == [W, M] and tree == TREE
            and actual == expected)


def main():
    decision = hashlib.sha256(read(W, "decisions/R-028.md")).hexdigest()
    old, main, work, sync, base = map(files, (OLD, M, W, S, B))
    assert metadata(M) == ["94358339e7e66b09bf161f6738fd00143efd2486", OLD, HEAD]
    assert metadata(HEAD)[0] == metadata(M)[0]
    assert metadata(W)[1:] == ["d08d607de0b0ac3026ba6aeb9217aef9f5a5bde3"]
    assert main == {**old, **{p: main[p] for p in DOCS}}
    assert all(work[p] == old[p] and main[p] != old[p] for p in DOCS)
    assert all(main[p].startswith(b"100644 blob ") and base[p] == sync[p] == main[p]
               for p in PINS)
    for p in DOCS:
        assert read(S, p) == read(M, p)
    for p in (LOG, QUEUE):
        assert read(W, p) == read(S, p)
    expected = {**work, **{p: main[p] for p in DOCS}}
    tree, *parents = metadata(S)
    assert matches(decision, parents, tree, sync, expected)
    assert metadata(B)[1:] == [S]
    assert base == {**sync, LOG: base[LOG], "reviews/R-028.md": base["reviews/R-028.md"]}
    start, end = read(S, LOG), read(B, LOG)
    assert end.startswith(start) and end[len(start):].count(b"\n") == 1
    for event, row in (("save", json.loads(start.splitlines()[-1])),
                       ("done", json.loads(end[len(start):]))):
        assert (row["id"], row["event"], row["run"]) == ("R-028", event, "52e50954062d899b")
    failures = [(None, parents, tree, sync), (decision, parents[::-1], tree, sync),
                (decision, parents, "0"*40, sync)]
    for path in ("LICENSE", LOG, QUEUE):
        failures.append((decision, parents, tree, {**sync, path: b"changed"}))
    false = sum(matches(*case, expected) for case in failures)
    print("transition PASS, synthetic negatives", len(failures), "false passes", false)
    assert false == 0


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main()
