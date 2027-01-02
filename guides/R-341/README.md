# Issue 5 · 持ち運び / Offline draft transfer

公開可能な架空の文だけを使います。専用の作業フォルダで実行し、秘密鍵は置かないでください。署名は外部で行います。未署名ファイルの作成や署名の一致だけで実際の撤回は成立しません。

Use trusted Linux Node.js 22+ and a private, stable working directory per draft. Keep the reviewed draft.cjs outside it. No packages or browser required. Use fictional public material only.

1. Save text.txt (1–800 UTF-8 bytes, nonblank, LF allowed, no other Unicode category C). Run `node /path/draft.cjs create proposal` or choose challenge, correction or withdrawal. Keep the printed SHA-256 of plaintext draft.json separately.
2. Move draft.json manually. Provide independently trusted public.bin (32 raw Ed25519 public bytes) and draft.sig (64 raw signature bytes from an external signer over the entire file including final LF). Never provide private keys.
3. Run `node /path/draft.cjs verify D K` replacing D and K with independently trusted lowercase SHA-256 values for draft.json and public.bin respectively. Do not trust pins from the same transfer alone. Without both optional files present as a pair, expect UNKNOWN if both absent or HOLD if incomplete.
4. Optionally run `node /path/draft.cjs prepare D K` before either optional file exists. This writes unsigned pointer.json. Only after independent review and separate signing with the same key, add pointer.sig (64 raw bytes) and verify again. No hex conversion of signatures.

HOLD means stop. Outputs never overwrite. Interrupted writes may leave partial files. Avoid concurrent writers, sync and untrusted folders. Links are refused. Digests may link records. Evidence may be replayed or omitted. No identity, consent, receipt, current status or legal effect. No sending.

Run `node check.cjs` in the repository for synthetic subprocess transfers and simulated DOM checks against R-325, R-338 and R-337. No real users or native UI tested.
