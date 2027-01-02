# Detached Ed25519 · 公開ファイルの署名照合

公開鍵だけを使用してください。秘密鍵やシードは入力しないでください。
一致しても本人性や権限、ファイルの安全性は証明されません。

Verify index.html independently before opening a local copy in a trusted modern browser.
Disconnect first. Choose one public file from 0 through 16,777,216 bytes.
Enter the independently trusted raw Ed25519 public key (32 bytes) and detached signature
(64 bytes) as plain ASCII hex. No prefixes, whitespace, PEM, SSH wrappers or prehash.
A secret seed can look like a public key. Check its origin before pasting.

Verify locally checks the exact file bytes including line endings. Match and Mismatch
report the Web Crypto boolean. Invalid input covers shape and rejected data. Unsupported
means the required browser API or algorithm is unavailable. Stop on any error.
Obtain the expected key separately and check its intended use and revocation yourself.
An old signed file can still match. No identity, authorship, permission or receipt follows.

Clear resets the page. The native chooser can display a name. Browser, extension and
OS traces may remain. The page does not upload, store, copy or sign anything.
Run node guides/R-310/check.cjs with Node 24 for simulated DOM tests using temporary
in-memory test keys and synthetic files. Actual browsers and real-world use are untested.
