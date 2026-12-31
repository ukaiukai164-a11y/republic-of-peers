"""Build an ordered inventory from one reviewed public JSON file."""
from hashlib import sha256
import json
from pathlib import Path
import sys


def inventory(path):
    if not path.is_file():
        raise ValueError
    rows = json.loads(path.read_bytes().decode("utf-8"))
    if not isinstance(rows, list) or not rows:
        raise ValueError
    seen = set()
    result = []
    for row in rows:
        if not isinstance(row, list) or len(row) != 2:
            raise ValueError
        key, body = row
        if not isinstance(key, str) or not key.strip() or key in seen:
            raise ValueError
        if not isinstance(body, str):
            raise ValueError
        key.encode("utf-8")  # Reject escaped unpaired surrogates.
        seen.add(key)
        result.append([key, sha256(body.encode("utf-8")).hexdigest()])
    return result


if __name__ == "__main__":
    try:
        source, = sys.argv[1:]
        output = json.dumps(inventory(Path(source)))
    except (ValueError, OSError, RecursionError):
        sys.exit("Expected one valid, nonempty public notes file with unique IDs.")
    sys.stdout.buffer.write(output.encode("ascii") + b"\n")
