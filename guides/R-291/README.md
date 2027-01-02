# 手元で照合 · Local file check

Save only index.html as a raw file. Check the page itself against an independently trusted copy before use. Disconnect and open it locally in a trusted modern browser. No installation, account or server required. Use local ordinary files only, 0 to 16 MiB (16,777,216 bytes) each.

- **Byte for byte** — choose the original as A and a backup as B, then Check. Names and dates do not matter. Even a line-ending change counts. Match means the two byte sequences read were equal.
- **Trusted SHA-256** — choose A and enter exactly 64 hexadecimal digits obtained independently. Check compares the digest using Web Crypto. A different valid digest gives Different. Missing data, invalid format, oversize, unsupported APIs or read errors can prevent verification. Stop if uncertain. Reveal shows the computed fingerprint only on request after a comparison. It can identify a known file.
- **Clear** and close the tab to leave. To retry after a file changes, reselect it. Changing modes clears selections.

照合元を別途確認し、端末内のファイルだけを選びます。一致しても作成者や安全性は確認できません。実測ハッシュの表示は任意です。終了時は消去して閉じてください。

No file parsing, uploads, external dependencies, app storage, automatic copy or download. A match cannot establish origin, independent custody or safety. A malicious page can lie. The OS picker can show names, cloud drives may fetch files, and browsers, extensions, clipboard history and devices may retain traces. Clear suppresses late results but cannot securely erase memory or cancel all in-flight reads. Avoid shared devices and untrusted software.

Example with public data only. Compare two copies of guides/R-220.md, then change the final byte of one disposable copy and compare again. For SHA-256 use a separately trusted R-266 reference for the original. Unlike fixed public readers or Python inventory checks, this accepts arbitrary bytes without displaying them.

Run `node guides/R-291/check.cjs` with Node 18+ from the repository. These are simulated DOM checks using public samples and synthetic bytes. Native picker behavior, actual browser operation and user uptake remain untested.
