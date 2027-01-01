"""Synthetic local tests. No real events or network."""
from dataclasses import replace
from pathlib import Path
import multiprocessing
import os
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gate import APPROVED, Snapshot, STAMP, simulate

if not __debug__:
    raise SystemExit("Run without optimization")

before = Snapshot(APPROVED, 1050, 1049, 1049, 1049, False, False,
                  True, True, True, True, True, True)
after = replace(before, now=1052, main_seen=1051, work_seen=1051, evidence_seen=1051)


def unexpected():
    raise AssertionError("Reached refresh without a unique spend")


def drift(**changes):
    return replace(before, request=replace(APPROVED, **changes))


bad = [drift(**{k: v + b"!"}) for k, v in vars(APPROVED).items()]
bad += [drift(body=bytearray(APPROVED.body)), drift(attempt=b"2"),
        drift(event_id=b"relabel", run_id=b"new-run"),
        replace(before, now=1200, main_seen=1199, work_seen=1199, evidence_seen=1199),
        replace(before, now=1050.0), replace(before, free_credit=1),
        replace(before, main_paused=0), None]
for key in ("main_seen", "work_seen", "evidence_seen"):
    bad.extend(replace(before, **{key: value}) for value in (1020, 1051, None))
for key, value in vars(before).items():
    if type(value) is bool:
        bad.extend(replace(before, **{key: other}) for other in (None, not value))

with TemporaryDirectory() as directory:
    root = Path(directory)
    for i, case in enumerate(bad):
        assert simulate(root, case, unexpected) == "hold", i
    assert not list(root.iterdir())

    def observe():
        marker, = root.iterdir()
        assert marker.read_bytes() == STAMP
        assert simulate(root, before, unexpected) == "hold"
        return after

    assert simulate(root, before, observe) == "simulated-only"
    assert simulate(root, before, unexpected) == "hold"
    assert simulate(root, drift(event_id=b"another"), unexpected) == "hold"
    marker, = root.iterdir()
    assert marker.read_bytes() == STAMP

post = [None, before, replace(after, grant_live=False), replace(after, free_credit=None),
        replace(after, work_paused=True), replace(after, paid_path_excluded=False),
        replace(after, now=1081), replace(after, work_seen=1050), replace(after, main_paused=True),
        replace(after, consent_live=False), replace(after, review_available=None),
        replace(after, request=replace(APPROVED, body=b"edited")),
        replace(after, now=1200, main_seen=1199, work_seen=1199, evidence_seen=1199)]
for case in post:
    with TemporaryDirectory() as directory:
        assert simulate(directory, before, lambda: case) == "hold"
        assert simulate(directory, before, unexpected) == "hold"

with TemporaryDirectory() as directory:
    with patch("gate.os.fsync", side_effect=OSError):
        assert simulate(directory, before, unexpected) == "hold"
    marker, = Path(directory).iterdir()
    for residue in (b"", b"damaged"):
        marker.write_bytes(residue)
        assert simulate(directory, before, unexpected) == "hold"
        assert marker.read_bytes() == residue

def unavailable():
    raise RuntimeError("fixture observation interrupted")


with TemporaryDirectory() as directory:
    assert simulate(directory, before, unavailable) == "hold"
    marker, = Path(directory).iterdir()
    assert marker.read_bytes() == STAMP
    assert simulate(directory, before, unexpected) == "hold"

with TemporaryDirectory() as directory:
    def damage():
        marker, = Path(directory).iterdir()
        marker.write_bytes(b"!" * len(STAMP))
        return after

    assert simulate(directory, before, damage) == "hold"
    assert simulate(directory, before, unexpected) == "hold"

with TemporaryDirectory() as directory:
    root = Path(directory)
    assert simulate(root / "missing", before, unexpected) == "hold"
    shared = root / "public"
    shared.mkdir()
    shared.chmod(0o755)
    assert simulate(shared, before, unexpected) == "hold"
    alias = root / "alias"
    alias.symlink_to(root)
    assert simulate(alias, before, unexpected) == "hold"

with TemporaryDirectory() as directory:
    sync = os.fsync
    calls = []

    def fail_directory(fd):
        calls.append(fd)
        if len(calls) == 2:
            raise OSError
        sync(fd)

    with patch("gate.os.fsync", side_effect=fail_directory):
        assert simulate(directory, before, unexpected) == "hold"
    assert len(calls) == 2
    assert simulate(directory, before, unexpected) == "hold"


with TemporaryDirectory() as directory:
    def substitute():
        marker, = Path(directory).iterdir()
        marker.unlink()
        marker.write_bytes(STAMP)
        return after

    assert simulate(directory, before, substitute) == "hold"
    assert simulate(directory, before, unexpected) == "hold"


def contender(path, start):
    start.wait(timeout=5)
    result = simulate(path, before, lambda: after)
    raise SystemExit({"simulated-only": 0, "hold": 2}[result])


# Linux only. Both processes use the same directory and authorization.
with TemporaryDirectory() as directory:
    ctx = multiprocessing.get_context("fork")
    barrier = ctx.Barrier(2)
    workers = [ctx.Process(target=contender, args=(directory, barrier)) for _ in range(2)]
    for worker in workers:
        worker.start()
    for worker in workers:
        worker.join(timeout=8)
    assert sorted(w.exitcode for w in workers) == [0, 2]
    marker, = Path(directory).iterdir()
    assert marker.read_bytes() == STAMP
    assert simulate(directory, before, unexpected) == "hold"
print("Shared directory race: one simulated pass, one hold. Storage checks passed.")
print("Simulated pass 1, pre-spend holds", len(bad), "post-spend holds", len(post))
print("Replay, nested attempt, observation interruption, sync failure and damaged marker checks passed.")
