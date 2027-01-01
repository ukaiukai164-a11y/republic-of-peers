"""Disposable Linux checks for the offline kit. No display required."""
from io import BytesIO
from hashlib import sha256
import json
from unittest.mock import patch
from pathlib import Path
import subprocess
import sys
import tempfile
import warnings
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit


def cli(*args, success=True):
    proc = subprocess.run([sys.executable, "-I", "-B", kit.__file__, *args],
                          capture_output=True, timeout=5)
    assert (proc.returncode == 0) == success, proc.stderr


def changed(files, change):
    buf = BytesIO()
    with zipfile.ZipFile(buf, "w") as archive:
        for name, data in files.items():
            if change == "missing" and name == "LICENSE":
                continue
            if change == "tamper" and name == "R-210/panel.py":
                data += b"# changed"
            entry = zipfile.ZipInfo(name)
            entry.external_attr = 0o100644 << 16
            if change == "link" and name == "START.txt":
                entry.external_attr = 0o120777 << 16
                data = b"../outside"
            archive.writestr(entry, data)
        if change in ("duplicate", "extra", "../outside", "/absolute"):
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", UserWarning)
                archive.writestr("LICENSE" if change == "duplicate" else change, b"x")
    return buf.getvalue()


def packaging(root):
    a, b = root / "a.zip", root / "b.zip"
    for target in (a, b):
        cli("build", target)
        cli("verify", target)
    raw = a.read_bytes()
    cli("build", a, success=False)
    assert raw == a.read_bytes() == b.read_bytes()
    files = kit.verify(raw)
    assert len(files) == 7 and files["MANIFEST-v1.sha256"] == kit.MANIFEST
    assert sha256(files["MANIFEST-v1.sha256"]).hexdigest() == (
        "8f3377caa868af9c2e735267dcf5073e06034384c4039cb6023ab21ea96e38f7")
    assert changed(files, "unchanged") == raw
    source = root / "source"
    for name in kit.PINS:
        f = (source if name == "LICENSE" else source / "experiments") / name
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(files[name])
    with patch.object(kit, "ROOT", source):
        assert kit.build() == raw
        f.write_bytes(files[name] + b"# altered")
        try:
            kit.build()
        except ValueError:
            pass
        else:
            raise AssertionError("modified source accepted")
    print("manifest pin and modified source checks OK")
    for change in ("missing", "tamper", "link", "extra", "duplicate", "../outside", "/absolute"):
        bad = root / "bad.zip"
        bad.write_bytes(changed(files, change))
        cli("extract", bad, root / "bad", success=False)
        assert not (root / "bad").exists() and not (root / "outside").exists()
    alias = root / "alias"
    alias.symlink_to(root, target_is_directory=True)
    cli("extract", a, alias / "unexpected", success=False)
    assert not (root / "unexpected").exists()
    targets = [root / "first", root / "other place"]
    for target in targets:
        cli("extract", a, target)
        cli("extract", a, target, success=False)
        assert {p.relative_to(target).as_posix(): p.read_bytes()
                for p in target.rglob("*") if p.is_file()} == files
    print("identical builds, exact contents, rejection and extraction OK", len(raw), kit.ZIP_PIN)
    return targets


# Each invocation imports only the selected extraction's controller.
PROBE = """
from pathlib import Path
import sys, json, subprocess
from unittest.mock import patch

sys.path.insert(0, str(Path.cwd() / 'R-210'))
import controller
assert controller.RUNNER == Path.cwd() / 'R-209' / 'runner.py'
folder = Path(sys.argv[1])
step = sys.argv[2]
c = controller.Controller(folder)
assert c.state is None and not c.allowed()
if step == 'start':
    assert not list(folder.iterdir())
assert c.act(0, 'inspect')
if step == 'start':
    assert not list(folder.iterdir())
    assert c.act(1, 'join', floors=[6,12,2])
    assert c.act(2, 'tick', low=True) and c.state['mode'] == 'quota'
    assert c.act(3, 'pause')
elif step == 'resume':
    assert c.state['consent'] == 'pause'
    assert c.act(1, 'resume')
    assert c.act(2, 'tick', low=False)
    assert c.state['draft'] == [['C2', 'Paper can vanish.']]
elif step == 'lost':
    real = subprocess.run
    def lose(argv, **options):
        return real(argv + (['lost'] if argv[-1] == 'tick' else []), **options)
    with patch('subprocess.run', lose):
        assert not c.act(1, 'tick', low=False)
    assert c.state is None and not c.allowed()
    assert c.act(2, 'inspect')
    assert c.state['mode'] == 'unknown' and c.allowed() == {'exit'}
elif step == 'leave':
    assert c.allowed() == {'exit'}
    assert c.act(1, 'exit')
elif step == 'blocked':
    assert not c.allowed()
    assert not c.act(1, 'join', floors=[6,12,2])
    assert c.act(2, 'inspect')
    assert not c.act(3, 'tick', low=False)
    assert c.act(4, 'inspect')
print(json.dumps(c.state))
"""


def relocate(root, targets):
    workspace = root / "practice"
    workspace.mkdir()

    def probe(index, step):
        out = subprocess.check_output(
            [sys.executable, "-I", "-B", "-c", PROBE, str(workspace), step],
            cwd=targets[index], timeout=15)
        return json.loads(out)

    assert probe(0, "start")["consent"] == "pause"
    first = probe(1, "resume")
    uncertain = probe(0, "lost")
    assert uncertain["draft"] == first["draft"] and uncertain["progress"] == 1
    assert uncertain["claim"] == "pond-v1/3/B3"
    assert probe(1, "inspect") == uncertain
    withdrawn = probe(1, "leave")
    assert withdrawn == dict(uncertain, consent="exit", epoch=4)
    assert probe(0, "blocked") == withdrawn
    for target in targets:
        assert {p.relative_to(target).as_posix(): sha256(p.read_bytes()).hexdigest()
                for p in target.rglob("*") if p.is_file()} == kit.HASHES
    print("six fresh processes, two kits, one workspace, uncertainty and exit preserved")


if __name__ == "__main__":
    if not __debug__:
        sys.exit("enable assertions")
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        relocate(root, packaging(root))
