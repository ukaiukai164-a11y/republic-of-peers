"""Copy a single approved snapshot of reviewed public notes offline."""
from hashlib import sha256
import json
from pathlib import Path
import sys


def validate(snapshot):
    rows = json.loads(snapshot.decode("utf-8"))
    if not isinstance(rows, list) or not rows:
        raise ValueError
    seen = set()
    for row in rows:
        if not isinstance(row, list) or len(row) != 2:
            raise ValueError
        key, body = row
        if not isinstance(key, str) or not key.strip() or key in seen:
            raise ValueError
        if not isinstance(body, str):
            raise ValueError
        key.encode("utf-8")
        body.encode("utf-8")
        seen.add(key)


def copy_approved(args):
    source, destination, decision, digest = args
    if decision != "--approve" or not Path(source).is_file():
        raise ValueError
    snapshot = Path(source).read_bytes()
    if sha256(snapshot).hexdigest() != digest:
        raise ValueError
    validate(snapshot)
    with open(destination, "xb") as target:
        if target.write(snapshot) != len(snapshot):
            raise OSError


if __name__ == "__main__":
    try:
        copy_approved(sys.argv[1:])
    except (ValueError, RecursionError):
        sys.exit("Approval, digest or public notes invalid.")
    except FileExistsError:
        sys.exit("Destination already exists.")
    except OSError:
        sys.exit("File error. Check for incomplete output.")
