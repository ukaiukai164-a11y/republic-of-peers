# R-280 · 同じ606件でも別の版 / Two cuts, one event log

紙で確認する場合は refs.json の4行の記録を印刷します。別に保管した信頼できる履歴と照らし、リポジトリ、ブランチ、完全なコミットID、親、案件とイベントの件数・各ハッシュを確認してください。先頭2版のログは同一ですが、案件は277件から278件に増えています。親をたどれないときは順序不明。同じコミットで内容が違えば矛盾です。

## Offline comparison

Verify the reader and the four records independently before use. Keep check.py and refs.json together. Supply the SHA-256 of your separately verified reference file and a full commit ID from your retained history as the anchor. Never trust a pin just because it arrived with the claims.

Here is a reproducible Python 3.11+ exercise in this folder. It uses the first two records as examples from one source. Replace the pipe with input redirected from your own pair file for actual comparison.

```sh
PIN=ae321e62e54043bdaa13f6752c222987e20831dfa2b4dcfcbb04339b116b96d9
ANCHOR=6f890eae9d7588c3a2d60383f2f334d1b7916eb8
python3 -IB -c 'import json; print(json.dumps(json.load(open("refs.json"))[:2]))' | python3 -IB check.py "$PIN" "$ANCHOR"
```

Expect A_OLDER QUEUE_ONLY A=STALE B=STALE. For manual input put two objects from refs.json between square brackets separated by one comma. Use UTF-8 JSON up to 4096 bytes. Preserve all eight fields exactly. Queue and log are SHA-256 of work/queue.json and work/events.jsonl including final LF. Counts are integers. Each compact record takes 342 bytes, the four-record file 1,379 bytes.

Exit 0 means both records match the historical anchor. Exit 1 means a conflict or a different cut. STALE precedes the anchor and BEYOND follows it along verified links. Exit 2 means wrong scope, unknown ancestry or unverifiable input. Never select a winner from counts, time or agreement. Duplicate claims cannot establish independent sources.

The chain was checked against Git parents and R-278/279 reconstruction. This tool compares claims only. It cannot establish issuer, latest state, permission or a new trusted source during an outage. No account, submission or network needed. Keep or discard freely.
