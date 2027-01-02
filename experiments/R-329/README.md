# R314–328 elapsed seconds / 公開記録の経過秒数

Save [this exact public cut](https://raw.githubusercontent.com/ukaiukai164-a11y/republic-of-peers/02f0bcc2fd6cc049d19e994888bfcc4c286544d1/work/events.jsonl) as events.jsonl in a trusted directory. Confirm the SHA256 independently. Use Python 3.9+ offline.

    python3 -I -B timeline.py events.jsonl b00f8dce826525410328b01c2c8a1049007a62258e5cb114d3e68ee2abd21282

Use check.py with the same arguments for independent arithmetic and refusal tests. The digest covers all 708 rows. Only rows 679–708 are interpreted here. Full board validation stays with tools/rop.py.

One command replaces looking up 30 timestamps and subtracting 29 adjacent pairs. Each gap is indexed by the earlier task. On 2027-01-02 from 13:35:53 to 15:10:13 UTC, 15 claim-to-done spans total 3329 s (median 207 s) and 14 gaps total 2331 s (median 158 s). Together they account for 5660 s.

案件ごとに内容が異なります。記録間の経過秒数から実作業時間、待機理由、計算量や高速化は判断できません。
These intervals include unobserved activity. Registration times, CPU, causes, PR lead times, quality, user benefit and speed improvements need separate evidence.
