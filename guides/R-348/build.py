"""Fixed historical kit. No code from the archive is run."""
import hashlib
import io
import os
from pathlib import Path
import stat
import sys
import zipfile

PIN = '2c022128f3d03e0a26181125029cf80a1a56b997e922de74c73588348e1cd36a'
SOURCES = {
    'start.html': ('guides/R-347/index.html', 21837, '2978561755abc3c532cc2cc68fad14357e9edd2fef72c5a17aafac1436ec46b1'),
    'import.html': ('guides/R-325/index.html', 5112, 'a4e0e2aef0568a206a40c33eb1abacaa79123126a76c4dd1b384e98cfccb94a1'),
    'verify.html': ('guides/R-337/index.html', 5029, '8cbe3364a2ae420bd845630251e813c599eecba3799c45c1099cd06f69951533'),
    'pointer.html': ('guides/R-338/index.html', 5717, 'cd8719cef2389a52fac8a403173985e1b6729071f56a04ecbc87d03916d7930b'),
    'draft.cjs': ('guides/R-341/draft.cjs', 2864, '19fc2fcb7fe36f8c65e336a4a76664641d608398be64951a7db504712df2aeb4'),
    'issue5.txt': ('guides/R-306/issue5.txt', 12175, '9ab803e92b4a9359f080f9370a7d99725aa0c432b70abd6c63e96a96e069e58e'),
    'LICENSE': ('LICENSE', 1087, 'ee7c70ab129f68f73bf77cd5fb6a82f245560d26ebe879f502c1b5464be42b58'),
}
HELP = """Issue 5 · 過去の公開資料 / Historical exercise
1. start.html を手元で開き、読むだけで終了・辞退できます。紙なら issue5.txt。
Open start.html locally to read or decline. For paper use issue5.txt.
2. 架空の公開可能な文だけで試します。種類を選び、希望時のみ平文で保存。
Use fictional public text only. Choose a type and opt in to save plaintext manually.
3. SHA-256 は別に保管し、別端末の import.html でファイルと照合します。
Keep the digest separately. Check the file in import.html on another device.
端末に履歴が残り得ます。消去して閉じてください。非対応なら中止。
Clear and close. Device traces may persist. Stop if unsupported.

任意 / Optional · Ed25519 WebCrypto
verify.html は別途信頼した公開鍵と下書きのハッシュで署名を確認。
pointer.html は署名済み下書きから未署名の撤回用文書を作ります。
Use verify.html with an independently trusted public key and draft digest.
Use pointer.html with the signed draft to prepare an unsigned pointer.
Sign separately outside this kit. Never supply private keys. Missing evidence
leaves withdrawal unknown. Optional Linux Node.js 22+ CLI instructions
署名は外部で行い、秘密鍵は渡しません。証拠がなければ撤回状況は不明です。
任意の draft.cjs の手順（Linux Node.js 22 以上）
https://github.com/ukaiukai164-a11y/republic-of-peers/blob/3ea8e98528335fc2e3fe50db3826f153254720c8/guides/R-341/README.md

送信・本人確認・受領・撤回は行いません。共有前に現行の対象・条件・権限と同意を別途確認。
No sending, identity proof, receipt or effective withdrawal. Independently
check the live target, current terms, permission and consent before sharing.
""".encode()


def require(ok):
    if not ok:
        raise ValueError()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(path, limit):
    st = path.lstat()
    require(stat.S_ISREG(st.st_mode) and st.st_size <= limit)
    with path.open('rb') as stream:
        data = stream.read(limit + 1)
    require(len(data) == st.st_size)
    return data


def payload(parts):
    for name, (_, size, pin) in SOURCES.items():
        require(len(parts[name]) == size and sha(parts[name]) == pin)
    parts['README.txt'] = HELP
    parts['SHA256SUMS'] = ''.join(
        f'{sha(data)}  {key}\n' for key, data in parts.items()).encode()
    return parts


def pack(parts):
    out = io.BytesIO()
    with zipfile.ZipFile(out, 'w', allowZip64=False) as archive:
        for key, data in parts.items():
            info = zipfile.ZipInfo(key, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100600 << 16
            archive.writestr(info, data)
    return out.getvalue()


def inspect(raw):
    require(len(raw) <= 65536 and sha(raw) == PIN)
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        require(archive.namelist() == [*SOURCES, 'README.txt', 'SHA256SUMS'])
        for info in archive.infolist():
            require(info.external_attr == 0o100600 << 16)
            require(info.compress_type == 0 and info.file_size <= 24000)
        parts = payload({name: archive.read(name) for name in SOURCES})
    require(pack(parts) == raw)
    return parts


def main(args):
    os.umask(0o077)
    if args == ['build']:
        root = Path(__file__).resolve().parents[2]
        raw = pack(payload({k: read(root / p, n)
                            for k, (p, n, _) in SOURCES.items()}))
        inspect(raw)
        with open('rebuilt.zip', 'xb') as out:
            out.write(raw)
    else:
        require(args in (['check'], ['unpack']))
        parts = inspect(read(Path('participant.zip'), 65536))
        if args == ['unpack']:
            dest = Path('participant')
            dest.mkdir(mode=0o700)
            for name, data in parts.items():
                with (dest / name).open('xb') as out:
                    out.write(data)
    print('OK', PIN)


if __name__ == '__main__':
    try:
        main(sys.argv[1:])
    except (OSError, ValueError, zipfile.BadZipFile):
        sys.exit('HOLD')
