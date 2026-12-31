"""Single-writer work log. Publish with a normal fast-forward Git push before acting."""
import argparse
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from secrets import token_hex

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import reserve

JST = timezone(timedelta(hours=9))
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

    def report(self, now):
        lines = ["RoP 日報　" + now.astimezone(JST).strftime("%Y-%m-%d %H:%M JST"),
                 "直近24時間の記録（完了は担当者の申告。審査・採択は別途確認）"]
        titles = {"done": "完了", "save": "中間保存", "hold": "保留", "release": "引継ぎ",
                  "retry": "再開", "claim": "着手"}
        items = [f'{r["id"]} {titles[r["event"]]}　{r["note"]}' for r in self.log
                 if now - timedelta(days=1) < stamp(r["at"]) <= now]
        lines.extend(items or ["記録なし"])
        for key, task in self.tasks.items():
            if task["status"] in {"hold", "stalled"}:
                lines.append(f'{key} 要確認 ({task["status"]})　{task["last"]}')
            if self.active and key == self.active[0] and not self.live(now):
                lines.append(f"{key} 期限切れ　" + ("連続2回のため停止" if task["misses"] else "再取得可"))
        decision = self.pick(now)
        lines.append("次の状態　" + decision["state"] + " " + decision.get("id", ""))
        return "\n".join(lines)


def load(root):
    work = root / "work"
    path = work / "events.jsonl"
    require(not work.is_symlink() and not path.is_symlink()
            and not (work / "queue.json").is_symlink(), "unexpected symlink")
    board = Board(json.loads((work / "queue.json").read_text(encoding="utf-8")))
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            board.apply(json.loads(line))
    board.paused = os.path.lexists(work / "PAUSE")
    return board


def write(root, board):
    work = root / "work"
    with tempfile.NamedTemporaryFile(mode="w", dir=work, delete=False, encoding="utf-8") as tmp:
        for item in board.log:
            tmp.write(json.dumps(item, ensure_ascii=False, separators=(",", ":")) + "\n")
        tmp.flush()
        os.fsync(tmp.fileno())
    os.replace(tmp.name, work / "events.jsonl")


def main(root=ROOT):
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="action", required=True)
    for name in ("check", "next", "report"):
        commands.add_parser(name)
    meter = commands.add_parser("budget")
    meter.add_argument("--reading-stdin", action="store_true")
    for event in sorted(EVENTS):
        sub = commands.add_parser(event)
        sub.add_argument("id")
        if event in ("claim", "save"):
            sub.add_argument("--reading-stdin", action="store_true")
        if event not in ("claim", "retry"):
            sub.add_argument("run")
        if event != "claim":
            sub.add_argument("note")
    args = cli.parse_args()
    board = load(root)
    now = datetime.now(timezone.utc).replace(microsecond=0)
    require(not board.log or stamp(board.log[-1]["at"]) <= now, "future entry")
    if args.action in ("budget", "claim", "save"):
        if board.paused:
            raise reserve.Wait("work/PAUSE is present")
        try:
            reserve.admit(sys.stdin if args.reading_stdin else None)
        except reserve.Wait:
            if args.action != "save":
                raise
            # Preserve the useful checkpoint, without extending a worker's lease.
            args.action = "release"
            print("WAIT: checkpoint released. Do not continue.", file=sys.stderr)
    if args.action == "budget":
        print("ALLOW one bounded step. Recheck before continuing.")
    elif args.action == "check":
        print(f"{len(board.tasks)} tasks, {len(board.log)} events, valid history")
    elif args.action == "next":
        print(json.dumps(board.pick(now), ensure_ascii=False))
    elif args.action == "report":
        print(board.report(now))
    else:
        require(not board.paused, "work/PAUSE is present")
        now = datetime.now(timezone.utc).replace(microsecond=0)
        entry = dict(at=now.isoformat(), id=args.id, event=args.action,
                     run=getattr(args, "run", "-" if args.action == "retry" else token_hex(8)),
                     note=getattr(args, "note", "started"))
        board.apply(entry)
        write(root, board)
        print(json.dumps(entry, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except reserve.Wait as error:
        print(f"WAIT: {error}", file=sys.stderr)
        sys.exit(3)
    except (ValueError, TypeError, OSError, KeyError) as error:
        print(f"STOP: {error}", file=sys.stderr)
        sys.exit(2)
