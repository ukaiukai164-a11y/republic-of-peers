"""Build an independent reference from reviewed public notes (Linux, Python 3.10+)."""
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys


def generate(source):
    # Trust both scripts. Use the same reader and row rules as the comparator.
    checker = runpy.run_path(str(Path(__file__).with_name("R-088.py")))
    notes = checker["rows"](checker["read_file"](source))
    if not notes or len(dict(notes)) != len(notes):
        raise ValueError
    # Match tools/make_inventory.py serialization, including its final LF.
    pairs = [[key, sha256(body.encode("utf-8")).hexdigest()] for key, body in notes]
    data = json.dumps(pairs).encode("ascii") + b"\n"
    if len(data) > checker["LIMIT"]:
        raise ValueError
    return data


if __name__ == "__main__":
    try:
        source, name = sys.argv[1:]
        if not name or "/" in name:
            raise ValueError
        data = generate(source)
        with open(name, "xb") as output:
            output.write(data)
    except (ValueError, OSError, RecursionError, AttributeError, NotImplementedError):
        print("Cannot save reference. Check input, size and fresh output name.", file=sys.stderr)
        sys.exit(2)
