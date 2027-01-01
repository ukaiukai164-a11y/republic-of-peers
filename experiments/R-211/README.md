# Pond v1 · Offline practice kit

Linux desktop with Python 3.10+, Tk and SQLite already available. This experiment builds a local source ZIP. No release is hosted. Use only fictional examples. No provider, login or installation is needed by the kit.

## Open a verified kit

Start in a trusted private folder containing pond.zip and a separately trusted kit.py. Verify the verifier itself against an independently retained trusted source before executing it. A hash supplied only by the sender of the ZIP cannot establish origin. If trust is missing, stop.

    python3 -I -B kit.py extract pond.zip Pond

This checks the entire archive against a pinned digest before parsing, verifies the exact files, then writes a new folder. Use a fresh destination under an existing trusted directory without symlinks or concurrent changes. On failure stop and leave any partial output unused. Never merge into an old installation.

Launch from the same terminal with one command.

    python3 -I -B Pond/R-210/panel.py

Choose an existing dedicated local practice folder **outside Pond**. Click Inspect. For a first session, review the three reserves and choose Join once. Low balance and Normal each request one fictional step. No timer runs. Close keeps the session. Leave ends it and preserves the last attempt.

After moving the kit, select the same original practice folder and inspect again. If records are missing, stop. Never join again or retry to resolve an uncertain result. See START.txt in the extracted folder.

キットの外にある専用フォルダを毎回選び「確認」を押します。移動後も同じフォルダを選び、記録が見つからない場合は再参加せず停止してください。結果不明のままでも退出できます。

## Reproduce locally

With the pinned source tree available, run these from its root. Use a new output path in a trusted temporary folder for the build.

    python3 -I -B experiments/R-211/check.py
    python3 -I -B experiments/R-211/kit.py build /path/to/new/pond.zip

Use an actual existing parent directory in place of /path/to/new. The verifier also supports `verify pond.zip` without extraction. Only the builder needs the source tree. Do not commit the generated ZIP or any workspace data.
