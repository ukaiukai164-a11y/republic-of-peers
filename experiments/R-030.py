"""Offline handoff rehearsal with synthetic notes and disposable directories."""
from hashlib import sha256
import json
from pathlib import Path
from shutil import copyfile, copytree
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "2b0d5b03d30da657a6ce3a06c9898fff591c7e61"


def invoke(cwd, script, *args, expected=0):
    result = subprocess.run([sys.executable, "-I", script, *args], cwd=cwd,
                            capture_output=True, check=False, timeout=10)
    if result.returncode != expected:
        raise RuntimeError(script, result.returncode, expected)
    return result.stdout


def snapshot(root):
    return {p.relative_to(root): p.read_bytes()
            for p in root.rglob("*") if p.is_file()}


def rehearse(reader):
    trust = reader / "trust"
    trust.mkdir()
    ref = trust / "reference"
    kit = reader / "kit"
    notes = Path("examples/notes/reviewed.json")
    with TemporaryDirectory() as creator:
        source = Path(creator) / "source"
        subprocess.run(["git", "clone", "-q", "--local", "--no-hardlinks",
                        "--no-checkout", ROOT, source], check=True)
        subprocess.run(["git", "checkout", "-q", "--detach", SOURCE],
                       cwd=source, check=True)
        tools = source / "tools"
        for name in ("check_kit.py", "check_kit.md"):
            copyfile(tools / name, trust / name)
        ref.write_bytes(invoke(source, tools / "make_kit_manifest.py", source))
        invoke(source, tools / "bundle_notes.py", kit)
        original = snapshot(kit)
        assert len(original) == 9
        assert all((source / name).read_bytes() == data for name, data in original.items())
        retained = snapshot(trust)

    assert not source.exists()

    def verify(case, folder, expected, reference=ref):
        invoke(reader, trust / "check_kit.py", reference, folder, expected=expected)
        print(case, expected)

    verify("intact", kit, 0)
    bad = reader / "bad"
    bad.write_bytes(b"incomplete")
    verify("invalid reference", kit, 2, bad)
    missing = copytree(kit, reader / "missing")
    (missing / notes).unlink()
    verify("missing", missing, 1)
    recovered = copytree(kit, reader / "fresh")
    verify("recovered", recovered, 0)
    assert not (missing / notes).exists()
    extra = copytree(kit, reader / "extra")
    (extra / "unexpected").touch()
    verify("extra", extra, 1)
    linked = copytree(kit, reader / "linked")
    (linked / notes).unlink()
    (linked / notes).symlink_to(kit / notes)
    verify("symlink", linked, 1)

    digest = sha256(original[notes]).hexdigest()
    refused = reader / "refused"
    invoke(reader, kit / "tools/copy_approved.py", kit / notes, refused,
           "--decline", digest, expected=1)
    assert not refused.exists()

    edited = copytree(kit, reader / "edited")
    rows = json.loads((edited / notes).read_bytes())
    assert rows[1][0] == "D"
    rows.append(["E", "Local amendment"])
    (edited / notes).write_text(json.dumps(rows), encoding="utf-8")
    assert json.loads((edited / notes).read_bytes()) == rows
    assert (edited / "LICENSE").read_bytes() == original[Path("LICENSE")]
    assert original[Path("LICENSE")].startswith(b"MIT License")
    verify("modified", edited, 1)
    paired = reader / "substituted"
    paired.write_bytes(ref.read_bytes().replace(
        digest.encode(), sha256((edited / notes).read_bytes()).hexdigest().encode()))
    verify("substituted pair", edited, 0, paired)
    assert snapshot(kit) == original and snapshot(trust) == retained
    print("files, bytes, reference bytes", len(original),
          sum(map(len, original.values())), ref.stat().st_size)


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Run without optimization.")
    with TemporaryDirectory() as tmp:
        rehearse(Path(tmp))
