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
    state = root / '.audit313'
    pin = call('init')
    first = state.read_bytes()
    call('init', refuse=True)
    call('check', '306', pin, refuse=True)
    target = root / files[0]
    source = Path('guides/R-306/issue5.txt').resolve()
    target.symlink_to(source)
    call('check', '306', pin, refuse=True)
    target.unlink()
    for bad in [b'x'*12175, b'x'*12176, b'']:
        target.write_bytes(bad)
        call('check', '306', pin, refuse=True)
    assert state.read_bytes() == first
    state.write_bytes(b'bad')
    call('check', '306', hashlib.sha256(b'bad').hexdigest(), refuse=True)
    state.write_bytes(first)
    root.chmod(0o755)
    call('check', '306', pin, refuse=True)
    root.chmod(0o700)
    import os
    fd = os.open(root, os.O_DIRECTORY)
    fcntl.flock(fd, fcntl.LOCK_EX)
    call('stop', pin, refuse=True)
    os.close(fd)
    target.unlink()
    for name in files[1:]:
        (root / name).write_bytes(Path(f'guides/R-{name[:3]}/index.html').read_bytes())
    call('check', '../291', pin, refuse=True)
    call('skip', '999', pin, refuse=True)
    prior = pin
    pin = call('check', '300', pin)
    assert 'PPVP' in state.read_text() and '300=V/4512' in state.read_text()
    call('check', '291', prior, refuse=True)
    call('skip', '300', pin, refuse=True)
    call('check', '300', pin, refuse=True)
    pin = call('skip', '306', pin)
    target.write_bytes(source.read_bytes())
    call('check', '306', pin, refuse=True)
    pin = call('check', '301', pin)
    pin = call('check', '291', pin)
    assert 'partial SVVV 306=S/0' in state.read_text()
    assert state.read_text().endswith(' 3 14787\n')
    print(state.read_text().strip())
    call('stop', pin, refuse=True)
    state.write_bytes(first)
    call('check', '306', pin, refuse=True)

with tempfile.TemporaryDirectory() as d:
    root = Path(d)
    state = root / '.audit313'
    pin = call('init')
    for key in ['301', '291', '306', '300']:
        dest = 'issue5.txt' if key == '306' else key + '.html'
        data = source if key == '306' else Path(f'guides/R-{key}/index.html')
        (root / dest).write_bytes(data.read_bytes())
        pin = call('check', key, pin)
    assert 'complete VVVV' in state.read_text()
    assert state.read_text().endswith(' 4 26962\n')
    print(state.read_text().strip())
    call('skip', '300', pin, refuse=True)

with tempfile.TemporaryDirectory() as d:
    root = Path(d)
    state = root / '.audit313'
    pin = call('stop', call('skip', '301', call('init')))
    assert 'stopped PPPS' in state.read_text()
    call('skip', '306', pin, refuse=True)
    call('init', refuse=True)
print('refusals', holds)
