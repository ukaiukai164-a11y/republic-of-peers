"""Run from the trusted repository root."""
import fcntl
import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path

script = Path(__file__).resolve().with_name('audit.py')
files = ['issue5.txt', '291.html', '300.html', '301.html']
holds = 0


def call(*args, refuse=False):
    global holds
    p = subprocess.run([sys.executable, '-I', '-B', script, *args],
                       cwd=root, capture_output=True, timeout=5)
    if refuse:
        assert p.returncode == 1 and p.stderr == b'HOLD\n' and not p.stdout
        holds += 1
        return
    assert p.returncode == 0 and not p.stderr
    pin = hashlib.sha256(state.read_bytes()).hexdigest()
    assert p.stdout == state.read_bytes().rstrip() + b' ' + pin.encode() + b'\n'
    return pin


with tempfile.TemporaryDirectory() as d:
    root = Path(d)
    state = root / '.progress'
    pin = call('init')
    first = state.read_bytes()
    call('init', refuse=True)
    call('step', pin, refuse=True)
    target = root / files[0]
    source = Path('guides/R-306/issue5.txt').resolve()
    target.symlink_to(source)
    call('step', pin, refuse=True)
    target.unlink()
    for bad in [b'x'*12175, b'x'*12176, b'']:
        target.write_bytes(bad)
        call('step', pin, refuse=True)
    assert state.read_bytes() == first
    state.write_bytes(b'bad')
    call('step', hashlib.sha256(b'bad').hexdigest(), refuse=True)
    state.write_bytes(first)
    root.chmod(0o755)
    call('step', pin, refuse=True)
    root.chmod(0o700)
    import os
    fd = os.open(root, os.O_DIRECTORY)
    fcntl.flock(fd, fcntl.LOCK_EX)
    call('stop', pin, refuse=True)
    os.close(fd)
    total = 0
    for i, name in enumerate(files, 1):
        raw = source.read_bytes() if i == 1 else Path(
            f'guides/R-{name[:3]}/index.html').read_bytes()
        (root / name).write_bytes(raw)
        total += len(raw)
        prior = pin
        pin = call('step', prior)
        assert state.read_text().endswith(f' {i} {total}\n')
        call('step', prior, refuse=True)
        print(name, len(raw))
    assert 'complete' in state.read_text()
    call('step', pin, refuse=True)
    state.write_bytes(first)
    call('step', pin, refuse=True)

with tempfile.TemporaryDirectory() as d:
    root = Path(d)
    state = root / '.progress'
    final = call('stop', call('init'))
    assert 'stopped' in state.read_text()
    (root / files[0]).write_bytes(source.read_bytes())
    call('step', final, refuse=True)
    call('init', refuse=True)
print(total, 'bytes verified, refusals', holds)
