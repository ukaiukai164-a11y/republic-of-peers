"""Fixed synthetic fixtures only. Keep comparison results local."""
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1] / "tools"


def parse(raw):
    rows = json.loads(raw.decode("utf-8"))
    if not isinstance(rows, list) or not rows:
        raise ValueError
    result = {}
    for row in rows:
        if not isinstance(row, list) or len(row) != 2:
            raise ValueError
        key, digest = row
        if not isinstance(key, str) or not key.strip() or key in result:
            raise ValueError
        key.encode("utf-8")
        if not isinstance(digest, str) or not re.fullmatch("[0-9a-f]{64}", digest):
            raise ValueError
        result[key] = digest
    return result


def compare(old, new):
    try:
        a, b = parse(old), parse(new)
    except (ValueError, RecursionError):
        return None
    common = a.keys() & b.keys()
    order = [k for k in a if k in common] != [k for k in b if k in common]
    return (len(b.keys() - a.keys()), len(a.keys() - b.keys()),
            sum(a[k] != b[k] for k in common), int(order))


def cli(tool, *paths):
    return subprocess.run([sys.executable, "-I", "-B", TOOLS / tool, *paths],
                          timeout=5, capture_output=True)


def encode(data):
    return json.dumps(data).encode()


def run(root):
    ref, export, newer = [root / name for name in ("old", "notes", "new")]
    a, b, c, d = [["item-" + x, "fiction-" + x] for x in "abcd"]
    edit = [b[0], "revised"]
    base = [a, b, c]
    export.write_bytes(encode(base))
    initial = cli("make_inventory.py", export)
    assert initial.returncode == 0 and export.read_bytes() == encode(base)
    old = initial.stdout
    rows = json.loads(old)
    cases = [
        ("same", base, old, (0, 0, 0, 0)),
        ("insert", [d, a, b, c], old, (1, 0, 0, 0)),
        ("delete", [b, c], old, (0, 1, 0, 0)),
        ("edit", [a, edit, c], old, (0, 0, 1, 0)),
        ("swap", [b, a, c], old, (0, 0, 0, 1)),
        ("replace", [d, b, c], old, (1, 1, 0, 0)),
        ("mixed", [c, d, edit], old, (1, 1, 1, 1)),
        ("empty", base, b"[]", None),
        ("duplicate", base, encode(rows + rows[:1]), None),
        ("bad-hash", base, encode([[a[0], "g"*64]]), None),
        ("ambiguous", base, encode(rows + [[a[0], rows[1][1]]]), None),
        ("wrong-shape", base, b"{}", None),
        ("bad-utf8", base, bytes([255]), None),
    ]
    errors = false_order = 0
    for label, notes, retained, expected in cases:
        ref.write_bytes(retained)
        export.write_bytes(encode(notes))
        made = cli("make_inventory.py", export)
        assert made.returncode == 0
        newer.write_bytes(made.stdout)
        before = {ref: retained, export: encode(notes), newer: made.stdout}
        status = cli("check_export.py", ref, export).returncode
        want = 2 if expected is None else int(any(expected))
        observed = compare(ref.read_bytes(), newer.read_bytes())
        if expected is None:
            assert compare(made.stdout, retained) is None
        assert {p: p.read_bytes() for p in root.iterdir()} == before
        errors += int(status != want or observed != expected)
        if label in ("insert", "delete", "replace"):
            false_order += int(observed is None or observed[-1] != 0)
        print(label, want, status, expected, observed)
    print("cases", len(cases), "errors", errors, "false-order", false_order)
    assert errors == false_order == 0


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Enable assertions")
    with TemporaryDirectory() as folder:
        run(Path(folder))
