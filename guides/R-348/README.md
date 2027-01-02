# Issue 5 · 参加練習 / Participation exercise

[ZIP](participant.zip) · 57168 bytes · SHA-256 `2c022128f3d03e0a26181125029cf80a1a56b997e922de74c73588348e1cd36a`

別途信頼できる値と照合し、新しい専用フォルダに展開。README.txt と start.html から始めます。読むだけなら単体で十分です。
Compare with a separately trusted digest before extracting into a fresh private folder. Start with README.txt and start.html. Reading alone takes one file. Acquiring all four HTML tools individually takes four downloads versus one ZIP and extraction. This counts files only. Native use and uptake unverified.

Issue 5 · 過去の公開資料 / Historical exercise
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

## 再現 / Reproduce

Python 3.10+ 任意。信頼した元の構成で実行。既存の出力先は使えません。
Optional Python 3.10+ from guides/R-348 in the trusted source tree. Review [build.py](build.py) first. Run `python3 -I -B build.py check` or replace check with unpack (new participant directory) or build (new rebuilt.zip). Compare SHA256SUMS after extraction. The included manifest alone cannot establish origin.
