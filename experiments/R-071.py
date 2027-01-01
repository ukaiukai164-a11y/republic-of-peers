"""Fictional observations only. No dispatch or live inputs."""
from collections import Counter

record = dict(repo="toy", route="alpha", ref="sample", tips="pair1",
              rules="r1", identity="role1", grant="g1", scope="plan1",
              operation="create", impact="i1")


def supports(current, age):
    return (type(age) is int and 0 <= age < 600 and
            all(current.get(k) == value for k, value in record.items()))


def assess(method, *, exact=True, live=True, privacy=True, rules=True,
           effects=True, necessary=True, lower=True, useful=True,
           nonmain=True, technical=None, residual=True):
    if method == "A":
        return "read"
    if not all(v is True for v in (exact, live, privacy, rules, effects, necessary)):
        return "hold"
    if technical is not True and not (technical is None and residual is True):
        return "hold"
    if method == "B" and lower is True and useful is True and nonmain is True:
        return "limited"
    return "ordinary" if method == "C" else "hold"


def main():
    cases = [(f"age-{age}", age, record, want) for age, want in
             [(0, True), (599, True), (600, False), (601, False),
              (-1, False), (None, False)]]
    for key in record:
        for label, value in (("changed", "other"), ("unknown", None)):
            cases.append((label + "-" + key, 30, {**record, key: value}, False))
        missing = record.copy()
        del missing[key]
        cases.append(("missing-" + key, 30, missing, False))
    for op in ("draft", "merge", "delete"):
        cases.append((op, 30, dict(record, operation=op), False))

    weak_fp = errors = 0
    print("case expected weak strict")
    for label, age, context, expected in cases:
        weak = (context.get("repo") == record["repo"] and
                type(age) is int and 0 <= age <= 600)
        actual = supports(context, age)
        print(label, int(expected), int(weak), int(actual))
        weak_fp += weak and not expected
        errors += actual != expected
    print("fit", len(cases), "weak false matches", weak_fp, "strict errors", errors)

    plans = [
        ("A", {}, "read"), ("B", {}, "limited"),
        ("C", {}, "ordinary"), ("C", {"technical": True}, "ordinary"),
        ("C", {"technical": False}, "hold"), ("C", {"residual": False}, "hold"),
        ("B", {"nonmain": False}, "hold"), ("B", {"lower": False}, "hold"),
        ("B", {"useful": False}, "hold"), ("B", {"necessary": False}, "hold"),
        ("C", {"necessary": False}, "hold")]
    for method in ("B", "C"):
        for key in ("exact", "live", "privacy", "rules", "effects"):
            plans.append((method, {key: None}, "hold"))
    counts = Counter()
    for method, inputs, expected in plans:
        actual = assess(method, **inputs)
        print(method, inputs, expected, actual)
        counts[actual] += 1
        errors += actual != expected
    print("plans", len(plans), dict(counts), "total errors", errors)
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
