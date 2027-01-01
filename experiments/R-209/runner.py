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
        state = dict(consent="on", mode="on", epoch=1, scope=SCOPE, progress=0,
                     reserve=list(map(number, reserve)), last=-1, draft=[], claim=None)
        save(db, state)
        return "on"

    (payload,), = db.execute("SELECT payload FROM checkpoint LIMIT 2")
    state = json.loads(payload, object_pairs_hook=unique)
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
    require(mode in ("on", "quota", "done", "unknown"))
    require((mode == "done") == (progress == len(QUEUE)))
    keys = {"consent", "scope", "epoch", "progress", "draft", "reserve", "claim", "last", "mode"}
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
    consent = state["consent"]
    require(consent in ("on", "pause", "exit"))
    require(consent == "exit" or epoch < 10**9)
    require(consent == "exit" or (epoch % 2 == 1) == (consent == "on"))
    require(consent != "exit" or epoch >= 2)
    require(not count or state["last"] >= 0)
    if count:
        require(int(issued) % 2 == 1)
        if consent != "on":
            require(int(issued) < epoch)
    if cmd == "export":
        require(arg == {})
        return {k: state[k] for k in ("scope", "consent", "mode", "epoch", "claim", "progress", "draft")}
    # Withdrawal never rewrites the dispatch outcome or evidence.
    if cmd in ("exit", "pause", "resume"):
        require(arg == {})
        if cmd == "exit" and consent == "exit":
            return consent
        if cmd != "exit":
            require(epoch < 10**9 - 1)
            require(consent == ("pause" if cmd == "resume" else "on"))
            if cmd == "resume":
                require(mode in ("on", "quota"))
        state.update(consent="on" if cmd == "resume" else cmd, epoch=epoch + 1)
        save(db, state)
        return state["consent"]

    require(consent == "on")
    if cmd == "tick" and mode in ("unknown", "done"):
        return mode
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
        database = "file:pond209.db?mode=" + ("rwc" if command == "join" else "rw")
        with sqlite3.connect(database, uri=True, timeout=0) as conn:
            print(json.dumps(step(conn, command, data, next(iter(flags), None))))
    except (sqlite3.Error, AttributeError, ValueError, TypeError, KeyError, IndexError, RecursionError):
        sys.exit("hold")
