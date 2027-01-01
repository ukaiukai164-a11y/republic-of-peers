"""Offline fictional runner. Use a dedicated trusted local working directory."""
import json
import os
import signal
import sqlite3
import sys

# Two public tasks from R-191. No executable input.
QUEUE = (("C2", "Paper can vanish."), ("B3", "Keep two copies."))
SCOPE = "pond-v1"


def require(ok):
    if not ok:
        raise ValueError


def number(x):
    require(type(x) is int and 0 <= x <= 10**9)
    return x


def unique(pairs):
    result = dict(pairs)
    require(len(pairs) == len(result))
    return result


def balances(sample):
    # Fake A reports remaining tokens per hour and day.
    # Fake B reports [used, limit] requests for the week.
    require(set(sample) == {"hour", "day", "week"})
    require(type(sample["week"]) is list)
    used, limit = sample["week"]
    require(number(used) <= number(limit))
    return [number(sample["hour"]), number(sample["day"]), limit - used]


def save(db, state):
    db.execute("UPDATE checkpoint SET payload=?", (json.dumps(state),))
    db.commit()


def step(db, cmd, arg, fault):
    db.execute("PRAGMA synchronous=FULL")
    db.execute("BEGIN IMMEDIATE")
    if cmd == "join":
        require(set(arg) == {"scope", "reserve"} and arg["scope"] == SCOPE)
        reserve = arg["reserve"]
        require(type(reserve) is list and len(reserve) == 3)
        db.execute("CREATE TABLE checkpoint(payload TEXT NOT NULL)")
        db.execute("INSERT INTO checkpoint VALUES ('')")
        state = dict(mode="on", epoch=1, scope=SCOPE, progress=0,
                     reserve=list(map(number, reserve)), last=-1, draft=[], claim=None)
        save(db, state)
        return "on"

    state = json.loads(db.execute("SELECT payload FROM checkpoint").fetchone()[0])
    require(type(state) is dict and state.get("scope") == SCOPE)
    progress = number(state["progress"])
    epoch = number(state["epoch"])
    require(epoch > 0 and progress <= len(QUEUE))
    require(state["draft"] == [list(row) for row in QUEUE[:progress]])
    require(type(state["reserve"]) is list and len(state["reserve"]) == 3)
    for floor in state["reserve"]:
        number(floor)
    require(type(state["last"]) is int and -1 <= state["last"] <= 10**9)
    mode = state["mode"]
    require(mode in ("on", "quota", "pause", "exit", "done", "unknown"))
    require((mode == "done") == (progress == len(QUEUE)))
    keys = {"scope", "epoch", "progress", "draft", "reserve", "claim", "last", "mode"}
    count = progress + int(mode == "unknown")
    if count:
        keys.add("after")
        require(type(state["after"]) is list and len(state["after"]) == 3)
        require(all(number(n) > f for n, f in zip(state["after"], state["reserve"])))
        prefix, issued, task = state["claim"].split("/")
        require(prefix == SCOPE and task == QUEUE[count-1][0])
        require(issued == str(int(issued)) and 1 <= int(issued) <= epoch)
    else:
        require(state["claim"] is None)
    require(set(state) == keys)
    if cmd == "export":
        require(arg == {})
        return {k: state[k] for k in ("scope", "mode", "epoch", "claim", "progress", "draft")}
    if mode in ("unknown", "exit", "done"):
        return mode
    if cmd in ("pause", "exit", "resume"):
        require(arg == {})
        if cmd == "resume":
            require(mode == "pause")
        state.update(mode="on" if cmd == "resume" else cmd, epoch=state["epoch"] + 1)
        save(db, state)
        return state["mode"]

    require(cmd == "tick" and mode in ("on", "quota"))
    require(set(arg) == {"scope", "epoch", "id", "now", "at", "sample"})
    require(arg["scope"] == SCOPE and number(arg["epoch"]) == state["epoch"])
    key, text = QUEUE[state["progress"]]
    require(arg["id"] == key)
    now, at = number(arg["now"]), number(arg["at"])
    require(state["last"] < at <= now < at + 120)
    remaining = balances(arg["sample"])
    state["last"] = now
    # Fixed worst-case bound per synthetic unit, no exchange between windows.
    after = [n - cost for n, cost in zip(remaining, (4, 4, 1))]
    if any(n <= floor for n, floor in zip(after, state["reserve"])):
        state["mode"] = "quota"
        save(db, state)
        return "quota"

    state.update(mode="unknown", claim=f"{SCOPE}/{state['epoch']}/{key}", after=after)
    if fault == "before":
        os.kill(os.getpid(), signal.SIGKILL)
    save(db, state)
    if fault == "marked":
        os.kill(os.getpid(), signal.SIGKILL)
    # Simulated dispatch observable across independent process restarts.
    print("simulate", key, flush=True)
    if fault == "lost":
        os.kill(os.getpid(), signal.SIGKILL)
    db.execute("BEGIN IMMEDIATE")
    state["draft"].append([key, text])
    state["progress"] += 1
    state["mode"] = "done" if state["progress"] == len(QUEUE) else "on"
    save(db, state)
    return state["mode"]


if __name__ == "__main__":
    try:
        _, command, *flags = sys.argv
        require(flags in ([], ["before"], ["marked"], ["lost"]))
        raw = sys.stdin.buffer.read(4097)
        require(len(raw) <= 4096)
        data = json.loads(raw.decode(), object_pairs_hook=unique)
        require(type(data) is dict)
        database = "file:pond.db?mode=" + ("rwc" if command == "join" else "rw")
        with sqlite3.connect(database, uri=True, timeout=0) as conn:
            print(json.dumps(step(conn, command, data, next(iter(flags), None))))
    except (sqlite3.Error, AttributeError, ValueError, TypeError, KeyError, IndexError, RecursionError):
        sys.exit("hold")
