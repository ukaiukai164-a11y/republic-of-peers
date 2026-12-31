"""Exhaustive comparison over a fixed synthetic domain, in one process."""
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from itertools import combinations, permutations, product
import json
from pathlib import Path
import re
import runpy
from tempfile import TemporaryDirectory
from time import perf_counter

TOOL = Path(__file__).resolve().parents[1] / "tools/compare_inventories.py"
FORMAT = re.compile(r"added=([0-3]) removed=([0-3]) changed=([0-3]) reordered=([01])\n")


def domain():
    for length in range(1, 4):
        for order in permutations(("fiction-a", "fiction-b", "fiction-c"), length):
            for values in product(("a" * 64, "b" * 64), repeat=length):
                yield tuple(zip(order, values))


def oracle(left, right):
    a = [key for key, _ in left]
    b = [key for key, _ in right]
    shared = set(a).intersection(b)
    changed = len(shared) - len(set(left).intersection(right))
    inverted = any((a.index(x) < a.index(y)) != (b.index(x) < b.index(y))
                   for x, y in combinations(shared, 2))
    return len(set(b) - set(a)), len(set(a) - set(b)), changed, int(inverted)


def run(root):
    main = runpy.run_path(str(TOOL))["main"]
    fixtures = list(domain())
    if len(set(fixtures)) != 78 or len(fixtures) != 78:
        raise RuntimeError("incomplete domain")
    paths = [root / str(i) for i in range(len(fixtures))]
    original = {p: json.dumps(f).encode() for p, f in zip(paths, fixtures)}
    for path, raw in original.items():
        path.write_bytes(raw)

    start = perf_counter()
    results = {}
    status_errors = summary_errors = output_errors = identity_errors = 0
    for i, j in product(range(len(paths)), repeat=2):
        left, right = fixtures[i], fixtures[j]
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main([str(paths[i]), str(paths[j])])
        match = FORMAT.fullmatch(out.getvalue())
        actual = tuple(map(int, match.groups())) if match else None
        results[i, j] = (code, actual)
        output_errors += int(match is None or bool(err.getvalue()))
        status_errors += int(code != int(left != right))
        summary_errors += int(actual != oracle(left, right))
        if i == j:
            identity_errors += int((code, actual) != (0, (0, 0, 0, 0)))

    reverse_errors = 0
    for (i, j), (code, fields) in results.items():
        if i < j:
            reverse_errors += int(fields is None or results[j, i] !=
                                  (code, (fields[1], fields[0], *fields[2:])))
    elapsed = perf_counter() - start
    unchanged = {p: p.read_bytes() for p in root.iterdir()} == original
    print("fixtures", len(paths), "pairs", len(results), "seconds", round(elapsed, 4))
    print("exit0", sum(code == 0 for code, _ in results.values()),
          "exit1", sum(code == 1 for code, _ in results.values()))
    print("status errors", status_errors, "summary errors", summary_errors,
          "output errors", output_errors, "identity errors", identity_errors,
          "reverse errors", reverse_errors, "unchanged", unchanged)
    if any((status_errors, summary_errors, output_errors, identity_errors,
            reverse_errors, not unchanged, len(results) != 6084)):
        raise SystemExit(1)


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        run(Path(folder).resolve())
