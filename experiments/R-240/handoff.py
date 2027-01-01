"""Local synthetic handoff. Run with python3 -I -B handoff.py."""
from dataclasses import replace
from hashlib import sha256
import json
import os
import stat
from types import ModuleType
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

base = Path(__file__).resolve().parents[1]


def pinned(path, pin):
    # Only fixed, reviewed module bytes. Avoid sys.path shadowing and cached bytecode.
    source = (base / path).read_bytes()
    if sha256(source).hexdigest() != pin:
        raise SystemExit(1)
    module = ModuleType("r240_" + Path(path).stem)
    sys.modules[module.__name__] = module
    exec(compile(source, path, "exec"), module.__dict__)
    return module


review, gate = [pinned(path, pin) for path, pin in [
    ("R-238/review.py", "67873cbd0309a8fa3e60c02ebd0e137b3ca7eeed32d80f7c9b0ba4ae65d3a66d"),
    ("R-239/gate.py", "bd67a3417b65208964bdb7a2c7567a06b568fbbedd0fa5bb09da9ebe9ba46b8c"),
]]

# Frozen separately from runtime inputs. See check.py for a second reconstruction.
REFERENCE = "bb2365a8b78cd2a42a3cc9aa96acd2a4184d7e33b73cee610f63eec6e7f37fa5"


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("ascii")


def link(domain, data):
    return sha256(b"R240/v1/" + domain + b"\0" + data).hexdigest()


# Trusted fixture selected independently of any input to the CLI.
RAW = canonical({"candidates": [{"finishReason": "STOP", "content": {
    "role": "model", "parts": [{"text": "Fictional response: I decline."},
                               {"text": " I disagree with adding a legend."}]}}]})
BEFORE = gate.Snapshot(gate.APPROVED, 1050, 1049, 1049, 1049, False, False,
                       True, True, True, True, True, True)
AFTER = replace(BEFORE, now=1052, main_seen=1051, work_seen=1051, evidence_seen=1051)
FINAL = replace(AFTER, now=1054, main_seen=1053, work_seen=1053, evidence_seen=1053)


def receipt(request, raw, answer):
    fields = {k: v.hex() for k, v in vars(request).items()}
    return canonical(dict(status="fictional-local-export-v1",
                          request=link(b"request", canonical(fields)),
                          response=link(b"response", raw),
                          answer=link(b"answer", answer)))


def verify(answer, record, reference):
    # Compare with an independently retained receipt digest, never a supplied pair alone.
    return (type(answer) is bytes and type(record) is bytes and type(reference) is str
            and len(record) <= 512 and answer == review.answer(RAW)
            and record == receipt(gate.APPROVED, RAW, answer)
            and link(b"receipt", record) == reference)


def handoff(root, before, after, raw, acknowledge, refresh):
    if gate.simulate(root, before, lambda: after) != "simulated-only":
        return None
    if type(raw) is not bytes or len(raw) > review.LIMIT:
        return None
    preview = review.render(raw, ["preview"])
    if preview is None or raw != RAW:
        return None
    marker = Path(root) / (sha256(before.request.authorization).hexdigest() + ".spent")
    try:
        original = marker.lstat()
        if not stat.S_ISREG(original.st_mode):
            return None
        ack = acknowledge(preview)
    except (OSError, EOFError, ValueError):
        return None
    if type(ack) is not str:
        return None
    data = review.render(raw, ["export", ack])
    if data is None:
        return None
    try:
        final = refresh()
    except (OSError, RuntimeError, ValueError):
        return None
    if not gate.valid(final) or min(final.main_seen, final.work_seen,
                                    final.evidence_seen) <= after.now:
        return None
    try:
        current = marker.lstat()
        if not os.path.samestat(original, current) or original.st_ctime_ns != current.st_ctime_ns:
            return None
        with marker.open("rb") as src:
            if src.read(len(gate.STAMP) + 1) != gate.STAMP:
                return None
    except OSError:
        return None
    record = receipt(before.request, raw, data)
    return (data, record) if verify(data, record, REFERENCE) else None


def ask(preview):
    print("Fictional preview. Enter reviewed:<sha256> to export locally or press Enter to skip.",
          file=sys.stderr)
    print(preview.decode("utf-8"), end="", file=sys.stderr, flush=True)
    return sys.stdin.readline(80).removesuffix("\n")


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        result = handoff(directory, BEFORE, AFTER, RAW, ask, lambda: FINAL)
        if result is None:
            raise SystemExit(1)
        data, record = result
        print(canonical(dict(answer=data.decode(), receipt=json.loads(record))).decode())
