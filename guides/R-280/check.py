"""Compare two public board claims with a separately retained historical anchor."""
import hashlib
import json
import re
import sys
from pathlib import Path


def need(ok):
    if not ok:
        raise ValueError


def unique(pairs):
    obj = dict(pairs)
    need(len(obj) == len(pairs))
    return obj


def card(obj):
    need(type(obj) is dict and set(obj) == set(
        "repo branch commit parent tasks queue events log".split()))
    if (obj["repo"], obj["branch"]) != ("ukaiukai164-a11y/republic-of-peers", "rop/work"):
        raise LookupError
    for field in ("tasks", "events"):
        need(type(obj[field]) is int and 0 <= obj[field] < 10**9)
    for field in ("commit", "parent", "queue", "log"):
        width = 40 if field in ("commit", "parent") else 64
        need(re.fullmatch("[0-9a-f]{%d}" % width, obj[field]))
    return obj


def compare(pin, anchor):
    path = Path(__file__).with_name("refs.json")
    need(path.is_file() and not path.is_symlink())
    with path.open("rb") as stream:
        raw = stream.read(4097)
    need(len(raw) <= 4096 and hashlib.sha256(raw).hexdigest() == pin)
    chain = json.loads(raw.decode(), object_pairs_hook=unique)
    need(type(chain) is list and len(chain) == 4)
    ids = [card(x)["commit"] for x in chain]
    need(len(set(ids)) == 4 and anchor in ids and chain[0]["parent"] not in ids)
    need(all(chain[i]["parent"] == ids[i-1] for i in range(1, 4)))
    data = sys.stdin.buffer.read(4097)
    need(len(data) <= 4096)
    pair = json.loads(data.decode(), object_pairs_hook=unique)
    need(type(pair) is list and len(pair) == 2)
    a, b = map(card, pair)
    if a["commit"] == b["commit"] and a != b:
        return "CONFLICT", 1
    for claim in pair:
        if claim["commit"] in ids and claim not in chain:
            return "CONFLICT", 1
    if any(x not in chain for x in pair):
        return "UNKNOWN", 2
    i, j, k = chain.index(a), chain.index(b), ids.index(anchor)
    relation = "SAME" if i == j else "A_OLDER" if i < j else "B_OLDER"
    if i != j and a["log"] == b["log"] and a["queue"] != b["queue"]:
        relation += " QUEUE_ONLY"
    def relative(n):
        return "STALE" if n < k else "BEYOND" if n > k else "AT"
    return f"{relation} A={relative(i)} B={relative(j)}", int(i != k or j != k)


if __name__ == "__main__":
    try:
        need(len(sys.argv) == 3)
        message, status = compare(*sys.argv[1:])
    except LookupError:
        message, status = "WRONG_SCOPE", 2
    except (OSError, ValueError, TypeError, RecursionError):
        message, status = "UNVERIFIED", 2
    print(message)
    sys.exit(status)
