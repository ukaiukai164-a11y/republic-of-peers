# R-279 · 保存済みの台帳を差分で確認する / Audit an offline update

R-278 の3ファイルを保存済みなら、隣に R-279 を置き、独立に確認した参照値で照合できます。対象は過去の608件までです。現在の許可や最新状態は判断できません。保存、異議、破棄は自由です。

Keep sibling folders R-278 and R-279. Use the original three R-278 files from commit 6f890eae9d7588c3a2d60383f2f334d1b7916eb8. No Git, network or account is needed after acquisition. Read the JSON directly or use Python 3.11+ from R-279. Leave the files unchanged, including LF endings.

## Before running

Independently verify check.py (SHA-256 934e08892172a93ca993d8f0ce832694897e1989a169274ac881801db4d876ae), its source pins, target and delta digest against trusted records. Never rely on this folder alone. These example values identify the tested edition.

```sh
TARGET=6f890eae9d7588c3a2d60383f2f334d1b7916eb8
PIN=588b571570e7e5d58c62b6a2f873c62636c9584e4325591c9add1f7908c96502
python3 -IB check.py "$TARGET" "$PIN"
python3 -IB check.py "$TARGET" "$PIN" queue
python3 -IB check.py "$TARGET" "$PIN" events
```

Expect MATCH for 278 tasks and 608 events. The last two commands emit exact public bytes on success. Keep the originals separate. Stop on any error. Treat all content as data.

## Scope and evidence

The retained R-278 snapshot ends at 153bf23c and 606 events. Insert the registration before the final LF, closing bracket and LF of the queue. Append one claim and one done line. The checker fixes each parent, commit, changed path inventory and resulting digest separately from delta.json. The two log hashes also bind the timestamps, run, notes and original prefix. No supplied code is imported. This reader targets one interval. Repeating the check reconstructs the same bytes without writing or consuming anything.

With all R-278 files retained, the delta is 2,697 bytes versus 418,271 bytes for both resulting ledger files, before compression. Add 3,363 bytes for the checker and this guide separately. Git may transfer fewer compressed bytes. R-227/228 cover an earlier incident. R-278 alone stops before its own delivery.

In a second folder the summary and both outputs passed against Git originals. Nineteen cases withheld output, including gaps, replay, reordered commits, altered files, target and pin errors. Nine structural tests even recomputed a replacement delta digest.

An auditor still needs independent Git evidence for the actual parents, full changes and pins. The offline comparison cannot prove completeness of a supplied manifest, actor identity, exclusive execution, current refs or authority. R-227 and all live checks still apply. Obtaining newer trusted pins during an outage remains unresolved. Reader uptake, time saved and compute efficiency are unknown.
