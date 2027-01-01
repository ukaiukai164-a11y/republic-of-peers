"""Pond v1. Use an independently trusted copy of this file on Linux."""
import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parent.parent.parent
PINS = {
    "LICENSE": "ee7c70ab129f68f73bf77cd5fb6a82f245560d26ebe879f502c1b5464be42b58",
    "R-209/runner.py": "7f46cfb286a1b916d006ef0e2175c814eedc776894646474e1957f5392a0aa89",
    "R-210/README.md": "988f03e28f7263a090fb57359a6d50b7f79b6723ba7285287ab41a078a8be2da",
    "R-210/controller.py": "1fe27901582dbb0197c04cfad7c69fc803166b61834231341251c6c7a8936d86",
    "R-210/panel.py": "10f93c6040bf89370836b8f5d18d661d1a425ffdf8b64a377fdbdc965ca60c74",
}
ZIP_PIN = "edaf6a045a386f07ce3bed3b73f6e75158f65ba9d35fd50544a85a505d87c33c"
START = """Pond v1 / Offline fictional practice
Use Linux with Python 3.10+, Tk, SQLite and a desktop. Nothing is installed.
After trusted verification and extraction, open a terminal in this folder and run
python3 -I -B R-210/panel.py

Choose a dedicated trusted local practice folder OUTSIDE this kit.
Use one window. Select that same folder again even if the kit moves.
Inspect first. Only Join for a new session. Stop if expected evidence is absent.
Never reset, rejoin or resend to resolve uncertainty. Leave preserves evidence.
See R-210/README.md for the controls. Developer checks there require the source tree.

架空の練習専用。キットの外に専用フォルダを用意し、毎回同じ場所を選びます。
最初に「確認」。既存の記録が見つからない時は参加し直さず停止してください。
""".encode("utf-8")
HASHES = dict(PINS, **{"START.txt": sha256(START).hexdigest()})
MANIFEST = "".join(f"{HASHES[n]}  {n}\n" for n in sorted(HASHES)).encode("ascii")
HASHES["MANIFEST-v1.sha256"] = sha256(MANIFEST).hexdigest()
LIMIT = 128 * 1024


def require(condition):
    if not condition:
        raise ValueError("kit mismatch")


def checked_path(path):
    path = Path(path)
    require(".." not in path.parts and path.name)
    require(not any(p.is_symlink() for p in (path, *path.parents)))
    return path


def read(path):
    path = checked_path(path)
    require(path.is_file())
    with path.open("rb") as stream:
        data = stream.read(LIMIT + 1)
    require(len(data) <= LIMIT)
    return data


def build():
    data = {"START.txt": START, "MANIFEST-v1.sha256": MANIFEST}
    for name, digest in PINS.items():
        parent = ROOT if name == "LICENSE" else ROOT / "experiments"
        data[name] = read(parent / name)
        require(sha256(data[name]).hexdigest() == digest)
    buf = BytesIO()
    with zipfile.ZipFile(buf, "w") as archive:
        for name in sorted(data):
            entry = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, data[name], compress_type=zipfile.ZIP_STORED)
    return buf.getvalue()


def verify(raw):
    # Reject every change, including metadata and paths, before parsing ZIP.
    require(len(raw) <= LIMIT and sha256(raw).hexdigest() == ZIP_PIN)
    files = {}
    with zipfile.ZipFile(BytesIO(raw)) as archive:
        require(archive.namelist() == sorted(HASHES))
        for entry in archive.infolist():
            name = entry.filename
            require(entry.orig_filename == name and entry.external_attr == 0o100644 << 16)
            require(entry.compress_type == zipfile.ZIP_STORED and entry.file_size <= LIMIT)
            files[name] = archive.read(entry)
            require(sha256(files[name]).hexdigest() == HASHES[name])
    return files


def extract(raw, target):
    files = verify(raw)
    target = checked_path(target)
    target.mkdir(mode=0o700)
    for folder in ("R-209", "R-210"):
        (target / folder).mkdir(mode=0o700)
    for name in HASHES:
        with (target / name).open("xb") as out:
            out.write(files[name])
        require(read(target / name) == files[name])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("build", "verify", "extract"))
    parser.add_argument("archive", type=Path)
    parser.add_argument("destination", type=Path, nargs="?")
    args = parser.parse_args()
    require((args.command == "extract") == (args.destination is not None))
    if args.command == "build":
        raw = build()
        verify(raw)
        with checked_path(args.archive).open("xb") as out:
            out.write(raw)
        require(read(args.archive) == raw)
    elif args.command == "extract":
        extract(read(args.archive), args.destination)
    else:
        verify(read(args.archive))
    print("Pond v1 verified", ZIP_PIN)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, zipfile.BadZipFile):
        raise SystemExit("Stop. Do not use an incomplete or unverified kit.")
