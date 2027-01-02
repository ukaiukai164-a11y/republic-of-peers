# 台帳の追記確認 / Public ledger continuity

信頼できる index.html を保存してオフラインで開き、公開台帳2点と別途確認したハッシュを指定します。初回だけ初期化し、次回は別に保存した v1 行を入力します。HOLD の場合は中止してください。

Verify the page independently. In a compatible local WebCrypto browser select only public queue.json and events.jsonl from one cut. Enter both complete independently trusted lowercase SHA-256 values. Check Initialize only to establish a baseline. Otherwise supply the retained R-350 or page token verbatim. Verify and retain the v1 line separately after success. Never reset to bypass HOLD. Clear and close. Device traces may remain.

BASE checks the destination only. EXTENDED and UNCHANGED additionally restore the old queue ending (LF, closing bracket, LF), check both previous byte digests and replay both histories including lease expiry. Tokens are unsigned. Trust in independent pins remains necessary. No evidence of intervening commits, current stop state, authorization, freshness or truth of notes.

Conservative R-350 subset: 1 MiB each, 2048 tasks, 4096 events, strict UTF-8 without BOM, LF framing. Flat string fields in repository order id/task/accept and at/id/event/run/note. Quote counting before acceptance excludes duplicate members even with escaped names. CPython 3.12 Unicode 15.0.0 printable text only, 1–1200 code points per field, no edge spaces or normalization. UTC seconds +00:00, years 2000–2099. Unsupported inputs hold. Browser file selections cannot establish local inode or link properties.

Developer check from repository root: node guides/R-351/check.cjs with local Git history, Node 22 and Linux CPython 3.12 (Unicode 15.0.0). Simulated DOM with WebCrypto and pinned R-350 subprocesses compared tokens across 666, 748 and 750 public events in both directions, direct extension and three unchanged checks. Thirty refusals and four stale-result checks passed. No native browser or participant test.

## R-352 · 多言語の照合 / Multilingual checks

旧版は「参加」などを拒否しました。文字の判定を固定し、結合文字も個別に数えます。異なる Unicode 版の判定は保証しません。

Original edition d383ca3dab778f5e068b65b9312ba3878f46acb4 refused Japanese, Arabic and astral letters outside its limited set. check.cjs regenerates the embedded 711 half-open ranges from the transitions of str.isprintable() over all 1,114,112 code points and checks every JS lookup. U+0020 alone is printable whitespace, so excluding it at either edge matches strip on printable inputs. No browser Unicode tables needed. Other Python Unicode versions may differ. Nine multilingual and boundary examples matched R-350, including distinct composed and decomposed tokens and 1200 astral letters. Twelve new refusals include lone surrogates, unassigned characters and 1201 astral letters.
