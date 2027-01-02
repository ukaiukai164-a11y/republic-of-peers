# 共有リンクの確認 · Review a sharing URL

index.html を端末で開き、URLを確認。除く番号だけをカンマで区切り、候補を表示します。1 は検出、0 は未検出です。入力・表示・端末の履歴に注意。署名や転送先、安全性を保証できません。

Open index.html offline. Inspect, enter occurrence numbers to omit, then Reveal. For https://example.invalid/?tag=A&tag=B&q=x%20y#top choose 2 to keep A, the exact %20 spelling and fragment. Removing every field removes the question mark. No edits to the input. Counts 1/0 indicate presence/absence of a hint.

HTTP(S) up to 4096 UTF-8 bytes and 32 fields. Preview requires unchanged browser serialization, lowercase ASCII dotted DNS-style host without port, credentials or IDN, simple path and fragment, and ampersand-separated name=value fields. Names allow 1–64 ASCII letters, digits or ._~- and values also allow + and percent escapes. Some names are masked. Common signature indicators including sig, token, expires and X-Amz-/X-Goog- prefixes block preview. Custom signing, nested URLs, confusables and server-specific decoding can escape detection. Origin describes parsing only. Names can themselves disclose information. Clear cannot erase device traces.

Run node check.cjs for synthetic Node URL and simulated DOM checks. Native browser behavior and real-world use unverified.
