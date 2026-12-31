"""Read-only comparison of R-006 public note files."""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys


def pairs(path):
    if not path.is_file():
        raise ValueError
    rows = json.loads(path.read_bytes().decode("utf-8"))
    if not isinstance(rows, list):
        raise ValueError
    for row in rows:
        if not isinstance(row, list) or len(row) != 2:
            raise ValueError
        key, value = row
        if not isinstance(key, str) or not key.strip() or not isinstance(value, str):
            raise ValueError
        key.encode("utf-8")  # Reject unpaired escaped surrogates.
    return rows


def check(paths):
    try:
        reference, export = map(Path, paths)
        expected = pairs(reference)
        seen = set()
        for key, digest in expected:
            if key in seen or not re.fullmatch("[0-9a-f]{64}", digest):
                return 2
            seen.add(key)
        if not seen:
            return 2
        actual = [[key, sha256(body.encode("utf-8")).hexdigest()]
                  for key, body in pairs(export)]
    except (ValueError, OSError, RecursionError):
        return 2
    return 0 if actual == expected else 1


if __name__ == "__main__":
    status = check(sys.argv[1:])
    print(("match", "mismatch", "unverifiable")[status])
    sys.exit(status)
