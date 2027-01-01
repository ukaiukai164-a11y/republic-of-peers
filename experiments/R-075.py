"""Offline fictional notes, fixed independent inventory, two CLI comparisons."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unicodedata

TOOLS = Path(__file__).resolve().parents[1] / "tools"
ROWS = [["星", "雪🌙\nCafé"], ["空", "青"]]


def encode(rows, **kwargs):
    return json.dumps(rows, ensure_ascii=False, **kwargs).encode()


def inventory(rows):
    return (json.dumps([[key, sha256(body.encode()).hexdigest()]
                        for key, body in rows]) + "\n").encode("ascii")


def cli(name, *paths):
    return subprocess.run([sys.executable, "-I", TOOLS / (name + ".py"), *paths],
                          capture_output=True, timeout=5)


def main():
    original = encode(ROWS)
    reference = inventory(ROWS)
    # Expected checker status, generator status, and raw digest equality.
    cases = [
        ("literal", original, (0, 0, True)),
        ("indent", encode(ROWS, indent=2), (0, 0, False)),
        ("ascii", json.dumps(ROWS).encode(), (0, 0, False)),
        ("NFD", unicodedata.normalize("NFD", original.decode()).encode(), (1, 0, False)),
        ("CRLF", original.replace(br"\n", br"\r\n"), (1, 0, False)),
        ("reverse", encode(ROWS[::-1]), (1, 0, False)),
        ("surrogate-ID", original.replace("空".encode(), br"\ud800"), (2, 1, False)),
        ("surrogate-body", original.replace("青".encode(), br"\udc00"), (2, 1, False)),
        ("bad-UTF8", original.replace("青".encode(), b"\xff"), (2, 1, False)),
    ]
    errors = 0
    with tempfile.TemporaryDirectory() as folder:
        ref = Path(folder) / "fixed"
        sample = Path(folder) / "sample"
        ref.write_bytes(reference)
        for name, raw, expected in cases:
            sample.write_bytes(raw)
            check = cli("check_export", ref, sample)
            make = cli("make_inventory", sample)
            observed = (check.returncode, make.returncode,
                        sha256(raw).digest() == sha256(original).digest())
            out = inventory(json.loads(raw)) if expected[1] == 0 else b""
            err = (b"Expected one valid, nonempty public notes file with unique IDs.\n"
                   if expected[1] else b"")
            status = (b"match\n", b"mismatch\n", b"unverifiable\n")[expected[0]]
            ok = (expected == observed and check.stdout == status and not check.stderr
                  and make.stdout == out and make.stderr == err
                  and ref.read_bytes() == reference and sample.read_bytes() == raw)
            print(name, expected, observed, sha256(raw).hexdigest(),
                  check.stdout.strip(), len(make.stdout), make.stderr.strip(), ok)
            errors += not ok
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
