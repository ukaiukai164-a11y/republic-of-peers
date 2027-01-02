"""Development fixtures only. Requires local Git history."""
import hashlib
from pathlib import Path
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

cuts = [
    "b88d13e5ac10b6e8a0cb2e1a2b5248c98c3d29c4",
    "c46e42e169319b54d7137cf3a045f96ef6a0b9d7",
    "af591d571ef6fbc704d499191e5e7af22a6e8a4c",
]
pins = [
    ("958ac8ad7b2b1124ce3f5880fdb8a0b271eb8c228a98a47471046ac98fb647ac", "fc06e6527e06e1d7308e71149a4d654678407228c26c8c510db9671313d45da9"),
    ("68c4cf3742c15deffc46dad521260e14dbcef1a3c2c0da7097eb80c58912b297", "53da7c223f4a3f7f912eedf78c0f1c79578bbba09bfa14bae9730b7556aeb010"),
    ("4644b878a90943bd0d11bbd0ae39cf35358d8e8b6b3bff6fc6fd358b09edc0d4", "751d283803630900fb6c1d2f9de3a837e867ac819e4307cc24f2e554d2eeb709"),
]
names = ["queue.json", "events.jsonl"]
script = Path(__file__).with_name("verify.py").read_bytes()
holds = 0


def run(old, pair, expect="HOLD"):
    global holds
    result = sp.run([sys.executable, "-IB", "verify.py", old, *pair],
                    cwd=d, capture_output=True, timeout=8)
    if expect == "HOLD":
        assert result.returncode and not result.stdout and result.stderr == b"HOLD\n"
        holds += 1
        return
    assert not result.returncode and not result.stderr
    label, token = result.stdout.decode().strip().split()
    assert label == expect and token.split(":")[3::3] == list(pair)
    return token


with TemporaryDirectory() as root:
    last = "init"
    tokens = []
    for i, cut in enumerate(cuts):
        d = Path(root) / str(i)
        d.mkdir()
        (d / "verify.py").write_bytes(script)
        for name in names:
            (d / name).write_bytes(sp.check_output(["git", "show", cut + ":work/" + name]))
        last = run(last, pins[i], "EXTENDED" if i else "BASE")
        assert run(last, pins[i], "UNCHANGED") == last
        tokens.append(last)
        print(len(last), last)
    run(tokens[0], pins[2], "EXTENDED")
    run(last + "0", pins[2])
    run(tokens[1], pins[1])
    run(tokens[1], (pins[2][0], pins[1][1]))
    run(tokens[1], (pins[1][0], pins[2][1]))
    qpath, epath = (d / n for n in names)
    q, e = qpath.read_bytes(), epath.read_bytes()
    rows = e.splitlines(True)
    for a, b in [
        (q.replace(b'"task":', b'"task":"X","task":', 1), e),
        (q.replace(b'"id":', b'"extra":', 1), e),
        (q.replace(b'"task":', b'"task": ', 1), e),
        (q.replace(b'R-349', b'R-999'), e),
        (q, e.replace(b'"note":', b'"note":"X","note":', 1)),
        (q, e.replace(b'started', b'changed', 1)),
        (q, e.replace(b'"at":', b'"at": ', 1)),
        (q, e[:-1]), (q, e + rows[-1]), (q, b''.join(rows[:-2]+rows[-2:][::-1])),
        (q, b''.join(rows[:-2]+rows[-1:])), (q, e+b'\xff\n'),
        (q, b'x'*1048577),
    ]:
        qpath.write_bytes(a)
        epath.write_bytes(b)
        run(tokens[1], [hashlib.sha256(v).hexdigest() for v in (a, b)])
    epath.unlink()
    run(tokens[1], pins[2])
    epath.symlink_to(Path(root)/"1"/names[1])
    run(tokens[1], pins[2])
    d = Path(root)/"1"
    run(last, pins[1])
    print(holds, "refusals")
