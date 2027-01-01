"""Trusted local Git checkout only. All candidates stay in memory."""
import hashlib
import json
import sys
import re
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import check, git, guard, here, rop
from candidate import compare, LOG, QUEUE


def tree(commit, additions=()):
    result = {}
    for entry in git("ls-tree", "-rz", commit).split(b"\0")[:-1]:
        meta, path = entry.split(b"\t", 1)
        mode, kind, oid = meta.decode().split()
        path = path.decode()
        check(path not in result)
        if path in (LOG, QUEUE) or path in additions:
            check(kind == "blob")
            data = git("cat-file", "blob", oid)
        else:
            data = (kind, oid)
        result[path] = (mode, data)
    return result


def committed(base, commit, row, additions, states):
    """Read both full trees from trusted local Git, with independent intent."""
    try:
        for oid in (base, commit):
            check(re.fullmatch("[0-9a-f]{40}", oid))
            check(git("cat-file", "-t", oid) == b"commit\n")
        header = git("cat-file", "commit", commit).split(b"\n\n", 1)[0]
        parents = [x[7:].decode() for x in header.splitlines() if x.startswith(b"parent ")]
        return compare(rop.Board, base, parents, tree(base, additions),
                       tree(commit, additions), row, additions, states)
    except Exception:
        return False


def main():
    raw = (here / "witness.json").read_bytes()
    check(hashlib.sha256(raw).hexdigest() == guard.PIN)
    first, release, admin, hold = json.loads(raw)
    for claim, target in [(admin, hold), (first, release)]:
        base = claim["commit"]
        parents = git("log", "-1", "--format=%P", target["commit"]).decode().split()
        before, actual = tree(base), tree(target["commit"], ["reviews/R-226.md"])
        row = dict(target["row"])
        active = ("R-226", row["run"])
        start = (claim["count"], "ready", active, "busy", "R-226")
        additions = {}
        if claim == admin:
            report = "reviews/R-226.md"
            data = actual[report][1]
            check(hashlib.sha256(data).hexdigest() == "508171d718645903dd08a21d44015ea3a897f96ff65c274250d03d700656adb0")
            additions[report] = data
            end = (494, "hold", None, "idle", None)
        else:
            row["event"] = "save"
            end = (492, "ready", active, "busy", "R-226")
        states = start, end

        def test(tree, p=parents, s=states):
            return compare(rop.Board, base, p, before, tree, row, additions, s)

        check(test(actual) == (claim == admin))
        check(committed(base, target["commit"], row, additions, states) == (claim == admin))
        if claim == admin:
            check(not committed(base, target["commit"], row, {}, states))
            check(not committed(base, target["commit"], row, {report: b"altered"}, states))
            check(not committed(first["commit"], target["commit"], row, additions, states))
        prior = before[LOG][1]
        line = json.dumps(row, separators=(",", ":")).encode() + b"\n"
        good = {**actual, LOG: ("100644", prior + line)}
        check(test(good))
        for bad in [prior, prior + line * 2, b" " + prior + line, line, prior + line + b" "]:
            check(not test({**good, LOG: ("100644", bad)}))
        check(not test(good, ["0" * 40]))
        check(not test(good, parents * 2))
        check(not test(good, s=(end, start)))
        check(not test({**good, "extra": ("100644", b"")}))
        check(not test({**good, LOG: ("100755", prior + line)}))
        check(not test({**good, QUEUE: ("100644", b"[]")}))
        check(not test({**good, "work/PAUSE": ("100644", b"")}))
    print("Actual hold matched, actual release refused, synthetic save matched, 24 snapshot negatives and 3 Git negatives passed")


if __name__ == "__main__":
    main()
