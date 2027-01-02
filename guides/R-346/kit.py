"""Fixed historical kit. No code from the archive is run."""
import hashlib
import io
import os
from pathlib import Path
import stat
import sys
import zipfile

PIN = 'b3bb5d0b9753f782c305194c3d342be640a87cb66d30a0281f326494cc82a928'
SOURCES = {
    'compare.html': ('guides/R-291/index.html', 5314, '1f204709ab155ec2405c0856656cd76ecd6a06c579d639edf779fe574d7dfda5'),
    'images.html': ('guides/R-317/index.html', 7300, 'da50c8a3251746be259820a877d01f13b2784f794a2888d42a2c8d7a1d04e8d5'),
    'draft.html': ('guides/R-335/index.html', 7769, '05acbce7e01409910dcb762b317ab31a70b1903a4ff48e89313e2bc3df251c62'),
    'verify.html': ('guides/R-310/index.html', 3925, '96d6c791390af1191750dc434670897a1026bff13ab3b89c15a47c7768e9cd4f'),
    'url.html': ('guides/R-342/index.html', 4782, '6d5f9795d4c080652152a5e174179ee1e7460d08434f9e0a30fd8f1aba223614'),
    'png.html': ('guides/R-343/index.html', 5903, '146110069f1a8350f29d1e7c3955540c6b89b473f4c730d0ceef5a8023a0da3f'),
    'jpeg.html': ('guides/R-344/index.html', 6556, '0ead9f74978fd8ebecd8585f42dc361e8f482763c919a6549318baea1e87bbad'),
    'LICENSE': ('LICENSE', 1087, 'ee7c70ab129f68f73bf77cd5fb6a82f245560d26ebe879f502c1b5464be42b58'),
}
HELP = """Offline privacy tools / オフラインで確認する
Verify the ZIP against a trusted independent SHA-256 before opening any page.
Open one HTML locally in a trusted browser. Try a sample first. No installation.
別途信頼できる SHA-256 と ZIP を照合後、信頼できるブラウザで
必要な HTML を開きます。まず架空のデータで試してください。

compare.html  Compare bytes or check SHA-256. Same pixels can have different bytes.
ファイルの一致やハッシュを確認。画像の見た目の判定はできません。
images.html   Find selected PNG or baseline JPEG metadata markers. No removal.
画像の一部の付加情報の有無を確認。削除や匿名化はしません。
draft.html    Scan a revision for patterns, terms and selected invisible controls.
Only reveal changes on a private screen. Removed text may appear. Controls can be legitimate. Zero hits cannot prove safety.
修正後の文のパターン・語句・一部の不可視文字を集計。正当な用途もあります。
差分には削除内容が出ます。周囲に注意し、0件でも安全と判断しないでください。
verify.html   Verify Ed25519 with a trusted public key. Never enter a private key.
信頼できる公開鍵で署名を検証。秘密鍵は入力禁止。本人確認は別途必要です。

url.html      Inspect an HTTP(S) origin and preview selected query omissions.
Remaining values are visible on reveal. Links may break. Avoid secrets.
URLの接続先を確認し、番号で指定した項目だけを除く候補を表示します。
残る値は見え、リンクが壊れることもあります。秘密は入力しないでください。
png.html      Remove selected PNG text types.
jpeg.html     Remove Exif-prefixed APP1 or comments from supported baseline JPEGs.
Select types, Prepare, then Save copy separately. Keep the original.
PNGのテキスト種別やJPEGのExif識別子付きAPP1・コメントを選択し、
コピー作成後、元画像とは別名で手動保存します。著作権情報に注意。
Exif removal can change orientation. Attribution may be lost. Other metadata,
visible identifiers and hidden data can remain. No anonymity guarantee.
Exifを除くと表示方向が変わり得ます。画像や他の情報は残り、匿名化は保証されません。
R345: Pillow matched raw pixels in ten synthetic copies only. With Exif
removed, oriented JPEG dimensions changed from 5x9 to 9x5. No native test.
合成10例で復号画素が一致しても、向き補正後の寸法は変わりました。実ブラウザ未検証。
https://github.com/ukaiukai164-a11y/republic-of-peers/blob/87e4cca4922ab0f07bebe0d18a0dd2eaedc2fe01/experiments/R-345/README.md

If unsupported, stop. Clear and close after use. Browser or OS traces can remain.
非対応なら中止。使用後は消去して閉じてください。端末に履歴が残ることがあります。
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
            require(info.compress_type == 0 and info.file_size <= 13000)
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
        parts = inspect(read(Path('privacy-v3.zip'), 65536))
        if args == ['unpack']:
            dest = Path('privacy-v3')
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
