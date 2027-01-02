# 台帳の追記確認 / Public ledger continuity

信頼できる index.html を保存してオフラインで開き、公開台帳2点と別途確認したハッシュを指定します。初回だけ初期化し、次回は別に保存した v1 行を入力します。HOLD の場合は中止してください。

Verify the page independently. In a compatible local WebCrypto browser select only public queue.json and events.jsonl from one cut. Enter both complete independently trusted lowercase SHA-256 values. Check Initialize only to establish a baseline. Otherwise supply the retained R-350 or page token verbatim. Verify and retain the v1 line separately after success. Never reset to bypass HOLD. Clear and close. Device traces may remain.

BASE checks the destination only. EXTENDED and UNCHANGED additionally restore the old queue ending (LF, closing bracket, LF), check both previous byte digests and replay both histories including lease expiry. Tokens are unsigned. Trust in independent pins remains necessary. No evidence of intervening commits, current stop state, authorization, freshness or truth of notes.

Conservative R-350 subset: 1 MiB each, 2048 tasks, 4096 events, strict UTF-8 without BOM, LF framing. Flat string fields in repository order id/task/accept and at/id/event/run/note. Quote counting before acceptance excludes duplicate members even with escaped names. Printable ASCII plus – ’ ぐ す 上 乙 甲 only, at most 1200 characters per field. UTC seconds +00:00, years 2000–2099. Unsupported inputs hold. Browser file selections cannot establish local inode or link properties.

Developer check from repository root: node guides/R-351/check.cjs with local Git history, Node 22 and Linux Python 3.11+. Simulated DOM with WebCrypto and pinned R-350 subprocesses compared tokens across 666, 748 and 750 public events in both directions, direct extension and three unchanged checks. Eighteen refusals and four stale-result checks passed. No native browser or participant test.
