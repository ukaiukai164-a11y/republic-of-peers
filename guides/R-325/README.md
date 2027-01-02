# Issue 5 · 下書きの持ち運び / Portable drafts

[保存して開く / Save locally](index.html). Verify this page independently first. Use a trusted browser with Web Crypto. No actual submission or current status check.
公開可能な架空の文だけを入力し、種類を選び「照合値を作る」を押します。値を別に保管し、必要な場合だけ平文を保存します。送信はありません。読み込み時は別に保管した値を指定します。
Choose a type and enter only fictional public-intended text. Prepare computes a digest. Keep it separately, then optionally click Save plaintext. Move the file yourself. Verify with the separately trusted digest before reading. Clear to decline. Never enter names or secrets. Downloads, sync and browser traces may persist. There is no privacy filter, sender proof, consent or withdrawal action.

Version 1 uses compact JSON.stringify in order version, snapshot, type, text with one terminal LF, UTF-8 without BOM, at most 2048 bytes. Snapshot uses R-266 choice 1 target, id, observed_utc, title_sha256 and body_sha256 in that order. Four lowercase types as shown. Nonblank text up to 800 UTF-8 bytes, LF allowed, other Unicode category C refused. No normalization. Hash the whole file. Recheck the actual question and permissions separately before any sharing.

R-267 pairs private PR material, R-268 illustrates signature continuity, R-289 saves progress and R-322 clears temporary drafts. This optional page transfers unsigned draft bytes. Run node check.cjs for synthetic disk transfer and simulated DOM checks. No native browser or independent participant tested.
