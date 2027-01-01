"""Pure comparison over complete trusted-reader snapshots, no IO."""
import datetime
import json
import re

from guard import LOG, fresh, unique

QUEUE = "work/queue.json"


def compare(Board, base, parents, before, after, row, additions, states):
    """Trees map paths to (Git mode string, bytes). Intent is supplied independently."""
    try:
        if not re.fullmatch("[0-9a-f]{40}", base) or parents != [base]:
            return False
        if "work/PAUSE" in before or "work/PAUSE" in after:
            return False
        if row["event"] not in {"claim", "save", "hold", "done", "release"}:
            return False
        for path, data in additions.items():
            if (not re.fullmatch(r"(reviews|experiments|proposals|decisions)/[A-Za-z0-9._/-]+", path)
                    or set(path.split("/")) & {"", ".", "..", ".git"}
                    or path in before or type(data) is not bytes):
                return False
        if before[LOG][0] != "100644" or before[QUEUE][0] != "100644":
            return False
        prior = before[LOG][1]
        if prior and not prior.endswith(b"\n"):
            return False
        line = json.dumps(row, ensure_ascii=False, separators=(",", ":")).encode() + b"\n"
        expected = dict(before)
        expected.update({k: ("100644", v) for k, v in additions.items()})
        expected[LOG] = ("100644", prior + line)
        if expected != after:
            return False
        board = Board(json.loads(before[QUEUE][1], object_pairs_hook=unique))
        for raw in prior.split(b"\n")[:-1]:
            board.apply(json.loads(raw, object_pairs_hook=unique))
        if row in board.log:
            return False
        when = datetime.datetime.fromisoformat(row["at"])

        def state():
            pick = board.pick(when)
            return (len(board.log), board.tasks[row["id"]]["status"],
                    board.active and board.active[:2], pick["state"], pick.get("id"))

        old = state()
        board.apply(json.loads(line, object_pairs_hook=unique))
        return (old, state()) == states
    except Exception:
        return False


def screened(stream, *args):
    """Use trusted private stdin only after comparison. Never dispatch."""
    return compare(*args) and fresh(stream)
