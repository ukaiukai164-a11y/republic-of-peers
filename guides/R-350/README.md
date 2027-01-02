# Public ledger continuity / 公開台帳の追記確認

信頼できる別経路で取得した新しい2ファイルの SHA-256 と、以前から別に保管していた照合値を使います。初回だけ init を使い、次回からは必ず前回の v1 行の値を指定します。HOLD なら中止し、以前の控えを保持してください。

Use reviewed verify.py on Linux Python 3.11+ in a dedicated stable directory with only public queue.json and events.jsonl copied byte-for-byte from work/. No Git, service or repository modules required. Obtain Q and E (lowercase SHA-256 of the complete queue and events from the same cut) independently of the files. Independently authenticate the verifier too.

```sh
python3 -IB verify.py init "$Q" "$E"
python3 -IB verify.py "$PREVIOUS" "$NEW_Q" "$NEW_E"
```

BASE only initializes trust. Preserve the second output field separately as PREVIOUS. Never reset to init to resolve a failure. EXTENDED confirms exact continuity and growth of at least one file. UNCHANGED confirms equality. Keep the new token separately only after checking the intended destination. HOLD emits no token. A token records v1 followed by queue byte length, task count, queue digest, event byte length, row count and event digest separated by colons. It is public and unsigned.

A queue append replaces the final LF, closing bracket and LF. Restore those three bytes at the previous boundary and hash the result. Hash the old event prefix verbatim. Replay both cuts with the embedded Board rules from tools/rop.py at af591d5. Require unique keys, sequential R IDs starting at 001, UTC seconds with +00:00 and LF framing. Maximum 2048 tasks, 4096 events and 1 MiB per file. Single-link regular files only. Use a trusted local filesystem without concurrent changes. No atomic snapshot or protection against replacing both pins and data.

From repository root, developers with local Git history can run `python3 -IB guides/R-350/check.py`. Separate folders and processes verified public cuts b88d13e → c46e42e → af591d5 (666 → 748 → 750 events), direct first-to-last and three unchanged checks. Twenty refusals included rollback, altered prefix with recalculated target pins, duplicate keys, malformed rows, links and missing files. Each retained token took 154 ASCII bytes excluding newline versus 458975, 516404 and 517658 bytes for the file pairs. Full destination files are still required. Keep originals separately to inspect disputed history.

This cannot establish intervening commits, ancestry, freshness, current stop status, identity, truth of notes, approval or authority. R-227 and all live checks remain separate.
