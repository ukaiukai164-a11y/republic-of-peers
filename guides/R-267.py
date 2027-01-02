"""Offline comparison only. Run in a trusted private folder with fixed names."""
import hashlib
import stat
import sys
from pathlib import Path

PIN = "d2ebe41dc71c608e760ec223f4931520322d1ad878ef4c8c3203398ea41d2c7f"
HEADER = ("PRIVATE / RoP PR 13 / R-253\nSHA256 " + PIN + "\n\n").encode()


def read(name, limit):
    path = Path(name)
    meta = path.lstat()
    if not stat.S_ISREG(meta.st_mode) or meta.st_size > limit:
        raise ValueError
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    if len(data) != meta.st_size:
        raise ValueError
    return data


def matches():
    if hashlib.sha256(read("packet.txt", 28189)).hexdigest() != PIN:
        return False
    if Path("draft.txt").samefile("original.txt"):
        return False
    note = read("draft.txt", 16384)
    if not note.startswith(HEADER) or note != read("original.txt", 16384):
        return False
    body = note[len(HEADER):].decode("utf-8")
    return bool(body.strip()) and "\x00" not in body and "\r" not in body


if __name__ == "__main__":
    try:
        ok = len(sys.argv) == 1 and matches()
    except (OSError, ValueError):
        ok = False
    print("MATCH / private only" if ok else "STOP / unverified")
    sys.exit(0 if ok else 1)
