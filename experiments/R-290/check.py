"""Historical R-283 equality only. Run at root of a trusted complete local clone."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

PATCH = Path('proposals/R-283.patch')
MANIFEST = Path(__file__).with_name('manifest.json')
GUIDE = 'guides/R-192.md'
BASE = '7d92ab68d73c2c119d2087dfefc863af4f2f317e'
TREE = '67774669d6ee17f2a3f8d06b8d55dddd47986d50'
PATCH_SHA = '680856b777392bc9a4903f92f562bf28bc90e5188772447801e8b1f0072d3ada'


def require(ok):
    if not ok:
        raise ValueError


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    require(path.is_file() and not path.is_symlink())
    with path.open('rb') as stream:
        raw = stream.read(8193)
    require(0 < len(raw) <= 8192)
    return raw


def rebuild(patch):
    with tempfile.TemporaryDirectory() as tmp:
        objects = Path(tmp) / 'objects'
        objects.mkdir()
        env = dict(PATH=os.environ['PATH'], GIT_INDEX_FILE=tmp + '/index',
                   GIT_OBJECT_DIRECTORY=str(objects),
                   GIT_ALTERNATE_OBJECT_DIRECTORIES=str(Path('.git/objects').resolve()),
                   GIT_ALLOW_PROTOCOL='', GIT_NO_LAZY_FETCH='1',
                   GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull)

        def git(*args, data=b''):
            return subprocess.check_output(
                ['git', '--no-replace-objects', '-c', 'core.hooksPath=/dev/null', *args],
                input=data, stderr=subprocess.DEVNULL, env=env)

        require(Path('.git/objects').is_dir())
        require(git('cat-file', '-t', BASE) == b'commit\n')
        git('read-tree', BASE)
        git('apply', '--cached', '--whitespace=error', '-', data=patch)
        tree = git('write-tree').decode().strip()
        require(git('diff-tree', '--no-commit-id', '-r', '--no-renames', '--name-only',
                    '-z', BASE, tree) == GUIDE.encode() + b'\0')

        def entry(rev):
            mode, kind, blob, path = git('ls-tree', rev, '--', GUIDE).decode().split()
            require((mode, kind, path) == ('100644', 'blob', GUIDE))
            return dict(blob=blob, sha256=sha(git('cat-file', 'blob', blob)))

        before, after = entry(BASE), entry(tree)
        require(tree == TREE and sha(patch) == PATCH_SHA)
        return dict(version='R283-static-v1', base=BASE, tree=tree, path=GUIDE,
                    mode='100644', patch_sha256=PATCH_SHA, before=before, after=after)


def check(pin, base, tree, manifest, patch):
    require(base == BASE and tree == TREE and sha(manifest) == pin and sha(patch) == PATCH_SHA)
    expected = rebuild(patch)
    require(manifest == (json.dumps(expected, indent=2) + '\n').encode())


if __name__ == '__main__':
    try:
        pin, base, tree = sys.argv[1:]
        check(pin, base, tree, read(MANIFEST), read(PATCH))
    except (OSError, ValueError, subprocess.SubprocessError):
        sys.exit('HOLD / evidence absent or unequal')
    print('STATIC EQUALITY ONLY / NOT APPROVED / no head or live status verified')
