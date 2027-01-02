"""Build from a trusted checkout. Only exact pinned bytes are accepted."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys
from zipfile import ZipFile, ZipInfo

PINS = {
    'R-330/handoff.py': '0faf06d247f10dcc1f3bd1737715ed3cd940db0738ff7f9ab4f8aafe67c34d29',
    'R-331/panel.py': '57adbacb869317861bdeadb977d7f4686ae831b81926c5799904d1c574d6931c',
    'R-331/check.py': 'cb4c1c93e1e519a9d75ec537ad28b0478b3a1342a74ed4a46d27da1b4839fa83',
    'LICENSE': 'ee7c70ab129f68f73bf77cd5fb6a82f245560d26ebe879f502c1b5464be42b58',
}
START = """Issue 5 • 手元で一度表示 / One local display

Linux + Python 3.9+ + Tk が必要です。別途確認した ZIP の SHA-256 と照合後、コードを確認し、展開先で次を実行します。
Check the archive digest independently and review the scripts. In the unpacked folder on Linux with Python 3.9+ and Tk run once:

python3 -I -B R-331/panel.py

自分だけの保存先 (0700) をキットの外に選択。新規のみ Init、再開は同じ場所と名前で Status。
全利用枠の観測時刻 (Unix 秒)、残量、下限、最大消費を手入力。不明なら中止。確認し同意した場合だけ Release。
表示は送信ではありません。消費済み・結果不明・停止時は再試行禁止。コピーや初期化で記録を回避しないでください。

Use a stable private parent (0700) outside the kit. Use Init only for a new session. For an existing session use Status with the same parent and name.
Enter all windows in order with observed Unix seconds, remaining, floor and maximum cost. Readings are uncertified. Stop if uncertain.
Confirm completeness and consent before Release. This only displays a historical public prompt. No AI or posting. Clear the form when finished.
Pause, Decline and Withdraw are terminal. Never retry after spent-unknown, written or uncertain output. Withdrawal cannot recall text.
Keep the session evidence. Copies and rollback cannot enforce a shared limit. Never reset a session by copying the kit.
Public prompt SHA-256 94ffd278e232dfa72a4b0d0cfc8a1221f66bcdc4f351085d1cbad18644070736
https://github.com/ukaiukai164-a11y/republic-of-peers/blob/eef75cd498bf78769e5c491743906004075d4950/guides/R-322/index.html
"""


def build(root):
    files = {}
    for name, pin in PINS.items():
        path = root / ('LICENSE' if name == 'LICENSE' else 'guides/' + name)
        with path.open('rb') as stream:
            data = stream.read(16385)
        if len(data) > 16384 or sha256(data).hexdigest() != pin:
            raise ValueError('Source mismatch')
        files[name] = data
    files['START.txt'] = START.encode()
    files['SHA256SUMS'] = ''.join(
        f'{sha256(files[k]).hexdigest()}  {k}\n' for k in sorted(files)).encode()
    buf = BytesIO()
    with ZipFile(buf, 'w', allowZip64=False) as z:
        for name in sorted(files):
            info = ZipInfo(name)
            info.create_system = 3
            info.external_attr = 0o100600 << 16
            z.writestr(info, files[name])
    return buf.getvalue()


def verify(path, expected):
    with path.open('rb') as stream:
        if stream.read(len(expected)+1) != expected:
            raise ValueError('Archive mismatch')


if __name__ == '__main__':
    data = build(Path(__file__).resolve().parents[2])
    mode, name = sys.argv[1:]
    if mode == 'build':
        with open(name, 'xb') as out:
            out.write(data)
    elif mode != 'verify':
        sys.exit('Use build or verify and a regular file path')
    verify(Path(name), data)
    print(len(data), sha256(data).hexdigest())
