"""Two offline, synthetic first-parent revert cases. No input repository."""
from os import defpath, devnull
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory


def rehearse(root, conflict):
    source, candidate = root / "source", root / "candidate"
    source.mkdir()
    env = dict(PATH=defpath, HOME=str(root), LC_ALL="C", GIT_CONFIG_NOSYSTEM="1",
               GIT_CONFIG_GLOBAL=devnull, GIT_TERMINAL_PROMPT="0",
               GIT_ALLOW_PROTOCOL="", GIT_CEILING_DIRECTORIES=str(root))

    def git(*args, cwd=source, expected=0):
        assert cwd in (source, candidate)
        settings = env.copy()
        if args[0] in ("commit", "merge", "revert"):
            for role in ("AUTHOR", "COMMITTER"):
                settings[f"GIT_{role}_NAME"] = "RoP Worker"
                settings[f"GIT_{role}_EMAIL"] = "worker@rop.invalid"
        result = run(["git", *args], cwd=cwd, env=settings, capture_output=True,
                     text=True, timeout=10)
        if result.returncode != expected:
            raise RuntimeError(args, result.returncode, result.stderr)
        return result.stdout.strip()

    def save(label):
        git("add", ".")
        git("commit", "-m", label)
        return git("rev-parse", "HEAD")

    def snapshot(folder):
        return {f.name: f.read_bytes() for f in folder.iterdir() if f.name != ".git"}

    git("init", "--template=", "-b", "original")
    assert not git("remote")
    before = {"map.md": b"Gate: north\n", "menu.md": b"Fruit: pear\n"}
    for name, content in before.items():
        (source / name).write_bytes(content)
    save("Fictional opening")
    git("switch", "-c", "proposal")
    (source / "map.md").write_bytes(b"Gate: east\n")
    (source / "menu.md").write_bytes(b"Fruit: plum\n")
    head = save("Change gate and fruit")
    git("switch", "original")
    (source / "decision.txt").write_bytes(b"Fictional decision: east and plum\n")
    base = save("Keep decision on first parent")
    git("merge", "--no-ff", "-m", "Merge proposal", "proposal")
    merge = git("rev-parse", "HEAD")
    assert git("show", "-s", "--format=%P", merge).split() == [base, head]
    (source / "later.txt").write_bytes(b"Keep the new sign\n")
    tip = save("Add unrelated sign")
    if conflict:
        (source / "map.md").write_bytes(b"Gate: west\n")
        tip = save("Change the same gate line")

    original = snapshot(source)
    git("worktree", "add", "-b", "undo", str(candidate), tip)
    git("revert", "--no-edit", "-m", "1", merge, cwd=candidate, expected=int(conflict))
    if conflict:
        assert git("rev-parse", "undo") == tip
        assert git("diff", "--name-only", "--diff-filter=U", cwd=candidate) == "map.md"
        assert git("rev-parse", "REVERT_HEAD", cwd=candidate) == merge
        outcome = "exit 1, map.md unresolved, no commit"
    else:
        assert git("rev-parse", "undo^") == tip
        git("merge-base", "--is-ancestor", merge, "undo")
        assert git("diff", merge, base) == git("diff", tip, "undo")
        assert git("diff", tip, "undo").count("\n@@ ") == 2
        assert snapshot(candidate) == {**original, **before}
        assert not git("status", "--porcelain", cwd=candidate)
        outcome = "exit 0, exact inverse, two hunks, history retained"
    assert git("rev-parse", "original") == tip
    assert not git("status", "--porcelain") and snapshot(source) == original
    print(outcome, "| original tip and files unchanged")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    for collision in (False, True):
        with TemporaryDirectory() as directory:
            rehearse(Path(directory).resolve(), collision)
