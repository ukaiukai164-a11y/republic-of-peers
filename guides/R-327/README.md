# 公開フォルダーの照合 / Check a local source copy

Linux と Python 3.9+ 用です。信頼できる親ディレクトリ直下に公開版だけを置き、検証コードと照合値を別経路で確認してください。個人用フォルダーには使わないでください。

Use a quiet, trusted local filesystem. Put the verifier outside a dedicated folder named copy with the exact public files of Git commit 7d92ab68d73c2c119d2087dfefc863af4f2f317e. No .git or extra files. From its trusted parent run

    python3 -I -B verify.py copy de88979d5a8f96af62ead6d4d27b21d02f98e7c86a1bd8721f23c48c6b085968

Confirm the verifier and R-326 manifest independently. Only a direct child name is accepted. The optional test command is python3 -I -B check.py copy with the same trusted public sample. Tests modify a disposable second copy.

Unlike the fixed R-326 ZIP, different packaging and stable local permissions or timestamps are acceptable. The manifest uses Git mode 100644, space, lowercase SHA256, space, path and LF per file sorted by path bytes. Git modes are reference values. MATCH says nothing about executable bits, origin, author, current status or safety.

The verifier checks the exact 21 files and eight subdirectories before reading contents. It checks descriptors before and after bounded reads and repeats the inventory. These checks can detect changes but cannot guarantee an atomic snapshot or protect against a hostile filesystem, concurrent writers or mount substitution. Use a stable public copy without submounts. REFUSED covers errors and mismatches without reporting paths.
