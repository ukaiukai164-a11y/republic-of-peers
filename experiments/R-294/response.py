"""Offline candidate. No transport, authority, persistence or logging."""
import base64
import hashlib
import html
import json
import math
import re
import unicodedata


def need(condition):
    if not condition:
        raise ValueError


def unique(items):
    result = dict(items)
    need(len(result) == len(items))
    return result


def fields(obj, allowed):
    need(type(obj) is dict and obj.keys() <= set(allowed.split()))


def valid_json(value):
    if isinstance(value, dict):
        for k, v in value.items():
            valid_json(k)
            valid_json(v)
    elif isinstance(value, list):
        for v in value:
            valid_json(v)
    elif isinstance(value, str):
        value.encode("utf-8")
    elif isinstance(value, float):
        need(math.isfinite(value))


def ratings(obj):
    items = obj.get("safetyRatings", [])
    need(type(items) is list)
    for item in items:
        fields(item, "category probability blocked")
        need(item.get("blocked", False) is False)
        need(all(type(item[k]) is str for k in ("category", "probability")))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def screen(text):
    need(all(c == "\n" or c.isprintable() for c in text))
    need(not any(c in "\u115f\u1160\u2800\u3164\uffa0" for c in text))
    need(any(unicodedata.category(c)[0] in "LNPS" for c in text))
    need(not re.search(r"[a-zA-Z0-9_/-]{32,}", text))
    folded = "".join(text.casefold().split())
    need(not re.search(
        r"@|&#|&commat|https?://|(?:\d[.()+-]*){7}|bearer|"
        r"(?:api[-_]?key|password|secret|token)[:=]|github_pat_|gh[pousr]_|"
        r"aiza[\w-]{12}|sk-[\w-]{12}|-----begin", folded))


def visible(data):
    need(type(data) is bytes and 0 < len(data) <= 8192)
    text = data.decode("utf-8")
    # Screen each layer, including before normalization. Never rewrite output.
    for _ in range(4):
        screen(text)
        normalized = unicodedata.normalize("NFKC", text)
        screen(normalized)
        decoded = html.unescape(normalized)
        if decoded == normalized:
            return
        text = decoded
    raise ValueError


def extract(raw):
    """Return exact private bytes and digest or None. Trusted local caller only."""
    try:
        need(type(raw) is bytes and 0 < len(raw) <= 65536)
        obj = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
        valid_json(obj)
        fields(obj, "candidates promptFeedback usageMetadata modelVersion responseId")
        for name in ("modelVersion", "responseId"):
            need(type(obj.get(name, "")) is str)
        need(type(obj.get("usageMetadata", {})) is dict)
        feedback = obj.get("promptFeedback", {})
        fields(feedback, "safetyRatings")
        ratings(feedback)
        candidates = obj["candidates"]
        need(type(candidates) is list and len(candidates) == 1)
        c = candidates[0]
        fields(c, "index content finishReason safetyRatings avgLogprobs")
        need(type(c.get("index", 0)) is int and c.get("index", 0) == 0)
        need(type(c.get("avgLogprobs", 0)) in (int, float))
        need(c["finishReason"] == "STOP")
        ratings(c)
        body = c["content"]
        fields(body, "role parts")
        need(body["role"] == "model")
        parts = body["parts"]
        need(type(parts) is list and 1 <= len(parts) <= 128)
        answer = []
        for p in parts:
            fields(p, "text thought thoughtSignature")
            need(type(p["text"]) is str and type(p.get("thought", False)) is bool)
            if "thoughtSignature" in p:
                sig = p["thoughtSignature"]
                need(type(sig) is str and base64.b64decode(sig, validate=True))
            if not p.get("thought", False):
                answer.append(p["text"])
        data = "".join(answer).encode()
        visible(data)
        return data, digest(data)
    except (ValueError, TypeError, KeyError, RecursionError, OverflowError):
        return None


def simulate(phase, pinned, observed, proof, now, data):
    """Pure synthetic comparison. No success path to a real dispatch."""
    try:
        need(phase in ("send", "publish"))
        need(type(pinned) is dict and type(observed) is dict and pinned == observed)
        need(set(pinned) == set("case event run scope request destination phase hash".split()))
        need(all(type(v) is str and v.strip() for v in pinned.values()))
        need(pinned["phase"] == phase and pinned["scope"] == "public-fixed")
        need(re.fullmatch("[0-9a-f]{64}", pinned["request"]))
        need(type(data) is bytes and data and digest(data) == pinned["hash"])
        need(type(proof) is dict)
        need(proof["main_pause"] is False and proof["work_pause"] is False)
        need(type(proof["attempt"]) is int and proof["attempt"] == 1)
        need(all(type(t) is int for t in (now, proof["checked"], proof["expires"])))
        need(0 <= now - proof["checked"] < 120 and now < proof["expires"])
        required = "consent free independent approved prior_spend dispatch common_once"
        need(all(proof[k] is True for k in required.split()))
        need(proof["binding"] == pinned and proof["replay"] is False)
        if phase == "send":
            need(pinned["request"] == digest(data) and proof["private_return"] is True)
        else:
            visible(data)
            need(proof["reviewed"] == digest(data) and proof["review_destination"] == pinned["destination"])
        return "FIXTURE_ONLY"
    except (TypeError, ValueError, KeyError, RecursionError):
        return "HOLD"
