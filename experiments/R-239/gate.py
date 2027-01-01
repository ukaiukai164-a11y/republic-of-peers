"""One fictional authorization, one trusted local directory. No sender."""
from dataclasses import dataclass
from hashlib import sha256
import os
from pathlib import Path
import stat


@dataclass(frozen=True)
class Request:
    authorization: bytes
    repository: bytes
    issue_id: bytes
    version: bytes
    main: bytes
    work: bytes
    event_id: bytes
    run_id: bytes
    attempt: bytes
    trigger: bytes
    model: bytes
    title: bytes
    body: bytes
    constitution_excerpt: bytes
    declaration_excerpt: bytes
    reviewer_prompt: bytes
    output: bytes


# Trusted synthetic reference. Never built from the incoming event.
APPROVED = Request(
    b"fixture-grant-1", b"fiction/demo", b"issue-17", b"revision-1",
    b"a" * 40, b"b" * 40, b"label-event-7", b"job-3", b"1",
    b"issues.labeled:demo-review", b"offline-model",
    b"Map legend", b"Should the imaginary map include a legend?",
    b"Allow dissent.", b"Participation is optional.",
    b"Review the fictional question. You may decline.", b"local-review-only")
START, END = 1000, 1200  # fictional seconds, exclusive end
STAMP = b"spent-v1\n"


@dataclass(frozen=True)
class Snapshot:
    request: Request
    now: int
    main_seen: int
    work_seen: int
    evidence_seen: int
    main_paused: bool
    work_paused: bool
    grant_live: bool
    consent_live: bool
    free_only_attested: bool
    paid_path_excluded: bool
    free_credit: bool
    review_available: bool


def valid(s):
    if type(s) is not Snapshot or type(s.request) is not Request:
        return False
    if any(type(x) is not bytes for x in vars(s.request).values()):
        return False
    if s.request != APPROVED or type(s.now) is not int or not START <= s.now < END:
        return False
    for seen in (s.main_seen, s.work_seen, s.evidence_seen):
        if type(seen) is not int or not START <= seen <= s.now or s.now - seen >= 30:
            return False
    return (s.main_paused is False and s.work_paused is False
            and s.grant_live is True and s.consent_live is True
            and s.free_only_attested is True and s.paid_path_excluded is True
            and s.free_credit is True and s.review_available is True)


def simulate(directory, before, refresh):
    """Trusted harness supplies fresh evidence after spend. Never reclaim a marker."""
    if not valid(before):
        return "hold"
    name = sha256(APPROVED.authorization).hexdigest() + ".spent"
    try:
        root = Path(directory)
        info = root.lstat()
        if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
            return "hold"
        marker = root / name
        with marker.open("xb") as out:
            original = os.fstat(out.fileno())
            if out.write(STAMP) != len(STAMP):
                return "hold"
            out.flush()
            os.fsync(out.fileno())
            fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
            with marker.open("rb") as saved:
                if saved.read(len(STAMP) + 1) != STAMP:
                    return "hold"
            try:
                after = refresh()
            except AssertionError:
                raise  # expose synthetic harness failures
            except Exception:
                # An unavailable observer cannot clear a spent authorization.
                return "hold"
            if not valid(after) or after.now <= before.now:
                return "hold"
            if min(after.main_seen, after.work_seen, after.evidence_seen) <= before.now:
                return "hold"
            current = marker.lstat()
            if not os.path.samestat(original, current) or current.st_size != len(STAMP):
                return "hold"
            with marker.open("rb") as saved:
                if saved.read(len(STAMP) + 1) != STAMP:
                    return "hold"
        return "simulated-only"
    except (OSError, ValueError, TypeError):
        return "hold"
