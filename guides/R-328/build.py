"""Build from a trusted complete local repo. Never execute packaged content."""
import hashlib
import io
import os
import subprocess
import sys
import zipfile

MAIN = '7d92ab68d73c2c119d2087dfefc863af4f2f317e'
WORK = '07877e5fc5ec45f3c9df92ee7670728c471e4e58'
PIN = 'de88979d5a8f96af62ead6d4d27b21d02f98e7c86a1bd8721f23c48c6b085968'
TREE = 'ad649e59ab8acb7e35223c7959273e02d027ebf6'
START = f"""公開ソース固定版 / Historical public source
{MAIN}
Git tree {TREE}
MANIFEST.txt SHA256 {PIN}

別経路で外側の ZIP と照合値を確認し、専用フォルダーで作業してください。
検証用コードを確認してから次を実行します。中のソースは実行しません。
Check the outer digest independently before unpacking into a new directory.
Review the two verifiers and independently confirm the manifest pin.
Python 3.9+ is sufficient offline. Keep source.zip closed and run

python3 -I -B verify_zip.py source.zip {PIN}

Linux で別途用意した静止状態の公開版フォルダー copy を確認する場合
Optional Linux check of a separate stable public folder named copy
(no .git, links, mounts or concurrent writers)

python3 -I -B verify_folder.py copy {PIN}

照合は固定版の内容のみ。出所や最新版、安全性は保証しません。
Manifest lines give Git mode, SHA256 and path. Modes are reference values.
No atomic snapshot, origin, freshness, executable permission or safety proof.
"""


def require(value):
    if not value:
        raise ValueError('reference mismatch')


def git(*args):
    return subprocess.check_output(['git', '--no-replace-objects', *args],
                                   env=dict(os.environ, GIT_NO_LAZY_FETCH='1',
                                            GIT_ALLOW_PROTOCOL=''))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def build():
    require(git('rev-parse', MAIN + '^{tree}').strip().decode() == TREE)
    source = git('archive', '--format=zip', MAIN)
    require(len(source) == 35739 and sha(source) ==
            '0101db06b92ab7624a9e9e45bca630401aab59707ce63176492432bb9c6b9a6e')
    files = {}
    for line in git('ls-tree', '-rz', MAIN).split(b'\0')[:-1]:
        meta, name = line.split(b'\t')
        require(meta.startswith(b'100644 blob '))
        files[name.decode()] = git('cat-file', 'blob', meta.split()[2].decode())
    manifest = ''.join(f'100644 {sha(files[p])} {p}\n' for p in sorted(files)).encode()
    require(len(files) == 21 and sha(manifest) == PIN)
    with zipfile.ZipFile(io.BytesIO(source)) as z:
        require(z.comment == MAIN.encode() and len(z.infolist()) == 29)
        require({i.filename: z.read(i) for i in z.infolist() if not i.is_dir()} == files)
    parts = {'source.zip': source, 'START.txt': START.encode(),
             'MANIFEST.txt': manifest, 'LICENSE': files['LICENSE']}
    for n, kind, pin in [
        (326, 'zip', 'bd23907bb1c5bb3933dc525092d514d21f586665e351b5a2a83723c7a4937941'),
        (327, 'folder', '8bc939153587aa59c536d31b7dcfb84e491847eb2221a6989e22ea67e9b02daa')
    ]:
        script = git('cat-file', 'blob', f'{WORK}:guides/R-{n}/verify.py')
        require(sha(script) == pin)
        parts[f'verify_{kind}.py'] = script
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', allowZip64=False) as out:
        for name, data in sorted(parts.items()):
            info = zipfile.ZipInfo(name)
            info.create_system = 3
            info.external_attr = 0o100600 << 16
            out.writestr(info, data)
    return buf.getvalue()


if __name__ == '__main__':
    result = build()
    with open(sys.argv[1], 'xb') as output:
        output.write(result)
    print(len(result), sha(result))
