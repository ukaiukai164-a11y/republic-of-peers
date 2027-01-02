# 手元で照合 · Local file check

Save only index.html as a raw file. Check the page itself against an independently trusted copy before use. Disconnect and open it locally in a trusted modern browser. No installation, account or server required. Use local ordinary files only, 0 to 16 MiB (16,777,216 bytes) each.

- **Byte for byte** — choose the original as A and a backup as B, then Check. Names and dates do not matter. Even a line-ending change counts. Match means the two byte sequences read were equal.
- **Trusted SHA-256** — choose A and enter exactly 64 hexadecimal digits obtained independently. Check compares the digest using Web Crypto. A different valid digest gives Different. Missing data, invalid format, oversize, unsupported APIs or read errors can prevent verification. Stop if uncertain. Reveal shows the computed fingerprint only on request after a comparison. It can identify a known file.
- **Clear** and close the tab to leave. To retry after a file changes, reselect it. Changing modes clears selections.

照合元を別途確認し、端末内のファイルだけを選びます。一致しても作成者や安全性は確認できません。実測ハッシュの表示は任意です。終了時は消去して閉じてください。

No file parsing, uploads, external dependencies, app storage, automatic copy or download. A match cannot establish origin, independent custody or safety. A malicious page can lie. The OS picker can show names, cloud drives may fetch files, and browsers, extensions, clipboard history and devices may retain traces. Clear suppresses late results but cannot securely erase memory or cancel all in-flight reads. Avoid shared devices and untrusted software.

Example with public data only. Compare two copies of guides/R-220.md, then change the final byte of one disposable copy and compare again. For SHA-256 use a separately trusted R-266 reference for the original. Unlike fixed public readers or Python inventory checks, this accepts arbitrary bytes without displaying them.

Run `node guides/R-291/check.cjs` with Node 18+ from the repository. These are simulated DOM checks using public samples and synthetic bytes. Native picker behavior, actual browser operation and user uptake remain untested.

## 転送前後の比較 · Comparing a transfer

2ファイルを照合した後、必要な場合だけ「形式の手掛かり」を選びます。拡張子を変えても中身は変わりません。不一致なら原本を保持し、元のファイルをそのまま転送できる方法で再確認してください。

After a pair check, choose **Show header hints** if useful. Only short labels from the same comparison are kept for this button. Clear or reselect to discard them. The SHA-256 mode stays separate. A renamed copy can match exactly. Two different files can both say PNG. If bytes differ, keep the original and compare again after transferring as a file.

Hints use the eight PNG signature bytes, JPEG FF D8 FF, GIF87a or GIF89a, or RIFF with WEBP at offset eight. Unknown includes short prefixes. Names and MIME types are ignored. Even a fake header can match. These hints establish neither format validity, conversion history, pixel equality nor safety. The earlier R-299 patch still targets the previous edition.
