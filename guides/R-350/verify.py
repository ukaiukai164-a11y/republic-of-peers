"""Read-only public ledger continuity. See README for trust assumptions."""
import hashlib
import json
import os
import re
import stat
import sys
from datetime import datetime, timedelta

# Reuse tools/rop.py through Board.apply at af591d5 (repository MIT).
LEASE = timedelta(minutes=90)
EVENTS = {"claim", "save", "done", "hold", "release", "retry"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def valid(value, maximum=1200):
    return (isinstance(value, str) and 0 < len(value) <= maximum
            and value == value.strip() and value.isprintable())


def stamp(value):
    when = datetime.fromisoformat(value)
    require(when.tzinfo is not None, "A UTC offset is required")
    return when


class Board:
    def __init__(self, tasks, paused=False):
        self.tasks = {}
        self.paused = paused
        self.active = None
        self.log = []
        require(isinstance(tasks, list), "queue must be an array")
        for item in tasks:
            require(isinstance(item, dict) and set(item) == {"id", "task", "accept"}
                    and all(valid(x) for x in item.values()), "invalid task")
            key = item["id"]
            require(re.fullmatch(r"R-[0-9]{3,8}", key) and key not in self.tasks,
                    "bad or duplicate id")
            self.tasks[key] = dict(item, status="ready", misses=0, last="")

    def live(self, now):
        return self.active is not None and now < self.active[2]

    def pick(self, now):
        if self.paused:
            return {"state": "paused"}
        if self.live(now):
            key, _, until = self.active
            return {"state": "busy", "id": key, "until": until.isoformat()}
        for key, task in self.tasks.items():
            if task["status"] != "ready":
                continue
            if self.active and self.active[0] == key and task["misses"] >= 1:
                continue
            return {"state": "available", **task}
        return {"state": "idle"}

    def apply(self, record):
        require(isinstance(record, dict) and set(record) == {"at", "id", "event", "run", "note"},
                "invalid entry")
        t, key, event, run, note = (record[k] for k in ("at", "id", "event", "run", "note"))
        now = stamp(t)
        require(not self.log or now >= stamp(self.log[-1]["at"]), "clock moved backwards")
        require(key in self.tasks and event in EVENTS and valid(note), "invalid job, event or evidence")
        task = self.tasks[key]
        if self.active and not self.live(now):
            old = self.tasks[self.active[0]]
            old["misses"] += 1
            if old["misses"] >= 2:
                old["status"] = "stalled"
            self.active = None
        if event == "claim":
            require(re.fullmatch("[0-9a-f]{16}", run)
                    and not any(e["run"] == run for e in self.log), "invalid or reused run")
            require(self.pick(now).get("state") == "available"
                    and self.pick(now)["id"] == key, "busy, unavailable or out of order")
            self.active = (key, run, now + LEASE)
        elif event == "retry":
            require(not self.active and task["status"] in {"hold", "stalled"} and run == "-",
                    "only a held or stalled item can be reopened while idle")
            task.update(status="ready", misses=0, last=note)
        else:
            require(self.live(now) and self.active[:2] == (key, run), "expired or wrong claim")
            task.update(last=note, misses=0)
            if event == "save":
                self.active = (key, run, now + LEASE)
            else:
                task["status"] = "ready" if event == "release" else event
                self.active = None
        self.log.append(record)


def unique(pairs):
    d = dict(pairs)
    require(len(d) == len(pairs), "duplicate")
    return d


def load(name):
    st = os.lstat(name)
    require(stat.S_ISREG(st.st_mode) and st.st_nlink == 1 and
            0 < st.st_size <= 1048576, "file")
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        require(os.fstat(fd) == st, "changed")
        data = stream.read(st.st_size + 1)
        end = os.fstat(fd)
    require(len(data) == st.st_size and st.st_ctime_ns == end.st_ctime_ns
            and os.path.samestat(st, os.lstat(name)), "changed")
    return data


def parse(data):
    return json.loads(data.decode("utf8"), object_pairs_hook=unique)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def inspect(q, e):
    require(q.endswith(b"\n]\n") and e.endswith(b"\n")
            and b"\r" not in q + e and e.count(b"\n") <= 4096, "format")
    tasks = parse(q)
    require(type(tasks) is list and 0 < len(tasks) <= 2048, "tasks")
    board = Board(tasks)
    for n, key in enumerate(board.tasks, 1):
        require(key == f"R-{n:03}", "order")
    for line in e[:-1].split(b"\n"):
        row = parse(line)
        require(type(row) is dict and all(type(x) is str for x in row.values())
                and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}\+00:00",
                                 row["at"]), "row")
        board.apply(row)
    return f"v1:{len(q)}:{len(tasks)}:{digest(q)}:{len(e)}:{len(board.log)}:{digest(e)}"


def verify(previous, qpin, epin):
    q, e = load("queue.json"), load("events.jsonl")
    require((digest(q), digest(e)) == (qpin, epin), "destination")
    token = inspect(q, e)
    if previous == "init":
        return "BASE", token
    _, size, count, _, length, lines, _ = previous.split(":")
    i, j = int(size) - 3, int(length)
    require(0 < i <= len(q)-3 and 0 < j <= len(e), "rollback")
    require(inspect(q[:i] + b"\n]\n", e[:j]) == previous, "prefix")
    if previous == token:
        return "UNCHANGED", token
    require(i == len(q)-3 or (q[i:i+2] == b",\n" and
            int(count) < int(token.split(":")[2])), "boundary")
    return "EXTENDED", token


if __name__ == "__main__":
    try:
        print(*verify(*sys.argv[1:]))
    except Exception:
        sys.exit("HOLD")
