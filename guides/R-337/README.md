# Issue 5 · 署名照合 / Signed draft check

端末内で index.html を開き、別経路で確認した公開鍵と下書きの SHA-256 を使います。撤回記録とその署名は両方を指定するか、両方空欄にしてください。空欄は撤回不明です。秘密鍵は入力禁止です。

Open index.html locally with Ed25519 WebCrypto support. Trust the page, raw public key and exact draft SHA-256 independently. Select a canonical [R-325](../R-325/) draft (≤2048 bytes) and enter its detached signature. Both signatures use plain Ed25519 on exact file bytes including the final LF. Use only public fictional data. Signing stays outside this tool.

Optional pointer (≤256 bytes) is compact UTF-8 JSON in this exact order with one final LF. Replace HASH with the draft’s lowercase 64-digit SHA-256.

```
{"version":1,"target":"https://github.com/ukaiukai164-a11y/republic-of-peers/issues/5","revoke_sha256":"HASH"}
```

Supply its separate signature under the same key. Missing both means unknown even for a draft of type withdrawal. Partial evidence, unsupported crypto or failed checks give HOLD. Matches apply only to supplied bytes. Records can be omitted or replayed. No current status, protocol adoption, identity, consent, vote, receipt or legal effect follows. No upload or app storage. Clear cannot erase device traces.

Run `node check.cjs` for synthetic ephemeral keys with real Node crypto and simulated DOM. Native browser and participant use untested.
