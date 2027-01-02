# Issue 5 · 未署名ファイル / Unsigned pointer

公開用の架空の下書きだけで試してください。秘密鍵は入力しません。公開鍵と下書きの SHA-256 は別経路で確認してください。照合後に「作成」、必要な場合のみ「保存」を選びます。保存しても撤回は成立しません。

Open the trusted index.html locally with Ed25519 WebCrypto. Use public fictional material only.

1. Verify a canonical [R-325](../R-325/) file (1–2048 bytes) using an independently trusted raw public key, lowercase SHA-256 and detached Ed25519 signature over the exact bytes.
2. Prepare replaces manual JSON editing. It binds the historical target and verified draft digest in [R-337](../R-337/) field order with version 1 and a final LF. No draft text is included. The digest can link records.
3. Save locally only if desired. Clear discards the link. Downloads and device traces may remain.

HOLD means no usable result. This page never signs, posts or changes status. A separate trusted external signer and later R-337 verification under the same key would be needed for signed evidence. Neither establishes identity, authority, receipt or actual withdrawal.

Run `node check.cjs` for synthetic ephemeral keys, real WebCrypto, simulated DOM and object URLs. Native saving, browser support and participant use untested.
