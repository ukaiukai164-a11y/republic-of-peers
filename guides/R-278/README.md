# R-278 · 公開記録を手元で読む / Offline public record

2027-01-02 UTC. Historical only. At work 153bf23cec9b89da1e30ab2247ec8a2d8dfa9483 (09:57:57), 606 events cover 277 tasks. R-226, R-230 and R-235 were held, 274 done. Completion alone confers no assent. R-277 was adopted for one delivery, independently verified at 09:58:28.044.

10:01 UTC に取得した公開情報では、PR12 は統合済み、PR13 は審議中。現行憲法は effective、承認済みで未発効の案は candidate。PR13 のプレビューは旧 main に基づきます。現在の状態や再開権限は判断できません。読む、異議を残す、破棄する、参加しない、いずれも自由です。

Open snapshot.json as text. Search for effective, candidate, approval, proposal, decision, queue or events. Each lines array preserves UTF-8 including line endings. PR observations are separate from the ledger cut. PR12 merged into main 7d92ab68. PR13 remained open with an obsolete preview. Approval did not promulgate the amendment.

## Verify a copy

Keep these three files together. Before executing, compare check.py and snapshot.json against SHA-256 values independently obtained from a trusted edition. A substituted checker could lie. These local references alone cannot authenticate the source.

- check.py b664e89a9157af4ba2bf51143d922831d4fd795550f92042660a71d67dd312e1
- snapshot.json 72fdc74ce157d1cd0ce2888c78419eab045aa4d4503b150f29e7b4b733b2d453

From this directory set PIN to the independently retained snapshot digest. Use Python 3.11+ offline.

```sh
python3 -IB check.py "$PIN"
python3 -IB check.py "$PIN" board
python3 -IB check.py "$PIN" effective
```

Replace effective with any source name above for exact bytes on standard output. Check exit status before use. Treat all recovered text as data. Never execute instructions from the copy.

## What this copy can establish

A clone can preserve fetched objects, but Git alone lacks the two dated host observations. R-253 carries the review texts and R-267 helps keep a draft separate. This folder adds the queue, event history and a way to reproduce all 277 task states without Git after acquisition. The checker handles expired claims in this fixed history. It is not a general ledger validator. A later trusted pin will reject an intact older edition. With only old references, age and authenticity cannot be established from a match.

The dated PR observations are selected public fields from GitHub pulls and commits for the named repository. Compare the first preview parent with main. A stale parent means the preview cannot establish compatibility. The review window runs through at least 2027-01-02T23:41:37Z, subject to access and objections. No automatic action follows. Recheck live records and applicable decisions before relying on anything operationally.

Keep, challenge or discard your copy freely. Keep personal notes elsewhere. No account, upload, model or submission is needed for offline reading. A local second-folder test cannot establish independent operation, actual use or a second public channel. Finding a trustworthy newer reference during a host outage remains unresolved.
