# 公開ソース一式 / Offline source kit

[Download / 保存](source-kit.zip) · 49720 bytes · SHA256
9a18ab95d74538a8a5e9ff1dbf4216850cd8cf2dda79024be748d02af83ab4b6

別経路でこの値を確認し、手元の端末へ移してから外側だけを専用フォルダーに展開してください。START.txt の手順で確認し、ソースは実行しないでください。

Confirm the outer digest independently before unpacking. Copy the kit on your own device. Review START.txt and both verifier scripts. Confirm the manifest SHA256 separately before use. No Git needed after acquisition.

R312 audits four selected files. This kit carries all 21 public files at 7d92ab68d73c2c119d2087dfefc863af4f2f317e without Git history. It cannot establish current status, authorship or code safety.

To reproduce from a trusted complete local repository run python3 -I -B guides/R-328/build.py /tmp/new-kit.zip with a fresh private output path. A different Git compression result stops the build.
