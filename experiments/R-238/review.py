"""Offline experiment for synthetic text fixtures only. No publishing route."""
import hashlib
import html
import json
import re
import sys
import unicodedata

LIMIT = 32768
FLAG = re.compile(
    r"&#|@|(?:\d[ .()+-]*){7}|-----begin|bearer\s+|gh[pousr]_|github_pat_|"
    r"sk-|aiza|(?:token|password|secret|api[ _-]?key)\s*[:=]|"
    r"[a-z0-9_/-]{32,}|https?://", re.I)


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError
    return obj


def exact(obj, keys):
    return type(obj) is dict and obj.keys() == set(keys.split())


def answer(raw):
    """Strict synthetic subset. Reject all extra fields, including block metadata."""
    if type(raw) is not bytes or not 0 < len(raw) <= LIMIT:
        return None
    try:
        obj = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
        if not exact(obj, "candidates"):
            return None
        candidates = obj["candidates"]
        if type(candidates) is not list or len(candidates) != 1:
            return None
        c = candidates[0]
        if not exact(c, "finishReason content") or c["finishReason"] != "STOP":
            return None
        content = c["content"]
        if not exact(content, "role parts") or content["role"] != "model":
            return None
        parts = content["parts"]
        if type(parts) is not list or not 1 <= len(parts) <= 64:
            return None
        visible = []
        for part in parts:
            if not (exact(part, "text") or exact(part, "text thought")):
                return None
            thought = part.get("thought", False)
            text = part["text"]
            if type(thought) is not bool or type(text) is not str or not text:
                return None
            text.encode("utf-8")  # reject unpaired surrogates even in skipped parts
            if not thought:
                visible.append(text)
        value = "".join(visible)
        # Screen across boundaries. Never rewrite the bytes being reviewed.
        screen = unicodedata.normalize("NFKC", html.unescape(value))
        if not any(unicodedata.category(ch)[0] in "LNPS"
                   and ch not in "\u115f\u1160\u2800\u3164\uffa0" for ch in screen):
            return None
        if FLAG.search(screen) or FLAG.search(value):
            return None
        if any(ch != "\n" and not ch.isprintable() for ch in value + screen):
            return None
        return value.encode("utf-8")
    except (ValueError, RecursionError, OverflowError):
        return None


def render(raw, args):
    data = answer(raw)
    if data is None:
        return None
    digest = hashlib.sha256(data).hexdigest()
    if args == ["preview"]:
        return (json.dumps({"state": "needs_review", "sha256": digest,
                            "utf8_bytes": len(data), "text": data.decode("utf-8")},
                           ensure_ascii=False) + "\n").encode("utf-8")
    if args == ["export", "reviewed:" + digest]:
        return data
    return None


def run(source, sink, args):
    try:
        output = render(source.read(LIMIT + 1), args)
        if output is None:
            return 1
        if sink.write(output) != len(output):
            return 1
        sink.flush()
        return 0
    except OSError:
        return 1


if __name__ == "__main__":
    sys.exit(run(sys.stdin.buffer, sys.stdout.buffer, sys.argv[1:]))
