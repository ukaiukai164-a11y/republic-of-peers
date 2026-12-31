"""Private admission check. No snapshots, credentials or account data are persisted."""
import json
import math
import os
import subprocess
import tempfile
import time

MIN_REMAINING = 10
HEADROOM = 5
MAX_AGE = 120


class Wait(ValueError):
    pass


def decide(sample, now):
    """The coordinator can provide a fresh reading of all applicable windows via stdin."""
    if not isinstance(sample, dict) or set(sample) != {"observedAt", "remaining"}:
        raise Wait("usage reading unavailable")
    observed = sample["observedAt"]
    windows = sample["remaining"]
    if type(observed) is not int or not 0 <= now - observed <= MAX_AGE:
        raise Wait("stale or invalid usage reading")
    if not isinstance(windows, list) or not windows or any(
        type(n) not in (int, float) or not 0 <= n <= 100 or not math.isfinite(n)
        for n in windows
    ):
        raise Wait("invalid usage reading")
    if min(windows) <= MIN_REMAINING + HEADROOM:
        raise Wait("preserve the founder's reserve")


def sample_from_response(result, now):
    if not isinstance(result, dict):
        raise Wait("no usage limits")
    bucket = result.get("rateLimits")
    if not isinstance(bucket, dict) or bucket.get("limitId") not in (None, "codex"):
        raise Wait("no general Codex usage limits")
    if bucket.get("rateLimitReachedType") is not None or not bucket.get("primary"):
        raise Wait("usage limited or unavailable")
    remaining = []
    for name in ("primary", "secondary"):
        window = bucket.get(name)
        if name == "secondary" and window is None:
            continue
        if not isinstance(window, dict):
            raise Wait("missing usage window")
        used, reset = window.get("usedPercent"), window.get("resetsAt")
        if type(used) not in (int, float) or not 0 <= used <= 100:
            raise Wait("invalid usage window")
        if type(reset) is not int or reset <= now:
            raise Wait("reset time unavailable or reached")
        remaining.append(100 - used)
    return {"observedAt": now, "remaining": remaining}


def measure():
    """Read-only Codex App Server RPC. Never start a model turn or redeem a credit."""
    messages = [
        {"id": 1, "method": "initialize", "params": {
            "clientInfo": {"name": "rop_meter", "title": "RoP", "version": "1.0"}}},
        {"method": "initialized", "params": {}},
        {"id": 2, "method": "account/rateLimits/read", "params": {}},
    ]
    # One short-lived local process. Keep the project checkout out of tool configuration.
    import selectors
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, CODEX_SQLITE_HOME=tmp)
        command = ["codex", "app-server", "-c", "log_dir=" + json.dumps(tmp), "--listen", "stdio://"]
        server = subprocess.Popen(command, cwd=tmp, env=env, stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=0)
        try:
            with selectors.DefaultSelector() as sel:
                sel.register(server.stdout, selectors.EVENT_READ)
                deadline = time.monotonic() + 15
                pending = b""
                for msg in messages:
                    server.stdin.write((json.dumps(msg) + "\n").encode())
                    if "id" not in msg:
                        continue
                    while True:
                        if time.monotonic() >= deadline:
                            raise Wait("meter timeout")
                        if b"\n" not in pending:
                            if not sel.select(max(0, deadline - time.monotonic())):
                                raise Wait("meter timeout")
                            data = os.read(server.stdout.fileno(), 65536)
                            if not data or len(pending) > 1048576:
                                raise Wait("meter unavailable")
                            pending += data
                            continue
                        raw, pending = pending.split(b"\n", 1)
                        reply = json.loads(raw)
                        if not isinstance(reply, dict) or reply.get("id") != msg["id"]:
                            continue
                        if "result" not in reply:
                            raise Wait("meter rejected request")
                        if msg["id"] == 2:
                            return sample_from_response(reply["result"], int(time.time()))
                        break
        finally:
            server.stdin.close()
            server.stdout.close()
            server.terminate()
            try:
                server.wait(timeout=2)
            except subprocess.TimeoutExpired:
                server.kill()
                server.wait()
    raise Wait("meter unavailable")


def admit(stream=None):
    try:
        sample = json.loads(stream.read(8192)) if stream is not None else measure()
        decide(sample, int(time.time()))
    except Wait:
        raise
    except (OSError, TypeError, ValueError, OverflowError, subprocess.SubprocessError) as error:
        raise Wait("no usable usage reading") from error
