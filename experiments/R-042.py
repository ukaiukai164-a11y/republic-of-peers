"""Offline recovery after one fictional request. All identifiers are symbols."""
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Observation:
    reply: str = "lost"
    state: str = "closed"
    merged: bool = True
    merge_sha: str = "M"
    main: str = "M"
    parents: tuple = ("B", "H")
    tree: str = "T"
    author: str = "private"
    committer: str = "private"
    message_clear: bool = True
    stopped: bool = False


def recover(o):
    if o.stopped is not False:
        return "stop"
    if o.reply not in ("lost", "confirmed", "rejected"):
        return "evidence"
    if o.merged is False and o.state == "open" and o.main == "B" and not o.merge_sha:
        if o.reply == "rejected":
            return "exhausted"
        if o.reply == "lost":
            return "uncertain"
    if o.reply == "rejected" or o.state != "closed" or o.merged is not True:
        return "evidence"
    if o.merge_sha != "M" or o.main != o.merge_sha:
        return "evidence"
    if o.parents != ("B", "H") or o.tree != "T":
        return "evidence"
    if (o.author, o.committer) != ("private", "private") or o.message_clear is not True:
        return "privacy"
    return "success"


exact = Observation()
unchanged = Observation(state="open", merged=False, main="B", merge_sha=None,
                        parents=None, tree=None, author=None, committer=None,
                        message_clear=None)
cases = [
    ("lost, exact", exact, "success"),
    ("confirmed, exact", replace(exact, reply="confirmed"), "success"),
    ("rejected", replace(unchanged, reply="rejected"), "exhausted"),
    ("lost, unchanged", unchanged, "uncertain"),
    ("reversed", replace(exact, parents=("H", "B")), "evidence"),
    ("wrong head", replace(exact, parents=("B", "X")), "evidence"),
    ("wrong tree", replace(exact, tree="X"), "evidence"),
    ("main advanced", replace(exact, main="N"), "evidence"),
    ("unknown merge", replace(exact, merged=None), "evidence"),
    ("open merged", replace(exact, state="open"), "evidence"),
    ("missing SHA", replace(exact, merge_sha=None, main=None), "evidence"),
    ("stop", replace(exact, stopped=True), "stop"),
    ("author unknown", replace(exact, author=None), "privacy"),
    ("committer unsafe", replace(exact, committer="unsafe"), "privacy"),
    ("message unsafe", replace(exact, message_clear=False), "privacy"),
    ("conflicting reply", replace(exact, reply="rejected"), "evidence"),
]


if __name__ == "__main__":
    duplicates = false_success = successes = 0
    for label, observation, expected in cases:
        # Start after dispatch. Re-reading the same evidence must be idempotent.
        ledger = ["issued"]
        for _ in range(2):
            result = recover(observation)
            ledger.append(result)
        attempts = ledger.count("issued")
        assert attempts == 1 and ledger[1] == ledger[2] == expected
        duplicates += attempts - 1
        false_success += result == "success" and expected != "success"
        successes += result == "success"
        print(label, result, attempts, attempts - 1, sep=" | ")
    assert duplicates == false_success == 0
    print(len(cases), "cases,", successes, "successes,", duplicates,
          "resends,", false_success, "false successes")
