# Choose a file to verify · 手元にある資料から照合

Use Linux and Python 3.10+ offline. Review this audit.py and check its pins independently against trusted public sources from fa714774d1d7d3ca9be0b23bc1f953cc0d440ad0. Use a new private local directory you own (0700, single writer, flock and fsync support). Keep R-311 and R-312 untouched. Copy only the inputs you want. Leave HTML closed.

| ID | Original under guides | Local file |
|---|---|---|
| 306 | R-306/issue5.txt | issue5.txt |
| 291 | R-291/index.html | 291.html |
| 300 | R-300/index.html | 300.html |
| 301 | R-301/index.html | 301.html |

Run `python3 -I -B audit.py init` once. Save the last output field separately after each success. Substitute that latest SHA-256 for PIN below.

- `python3 -I -B audit.py check 300 PIN` checks only 300. Choose any pending ID. Missing 306 can stay pending while you verify 300. No automatic retry.
- `python3 -I -B audit.py skip 306 PIN` permanently skips 306 for this run without reading it. To defer instead, leave it pending.
- Pause by leaving. Resume with your saved PIN or end a ready run permanently with `python3 -I -B audit.py stop PIN`.

P means pending, V verified and S skipped. Each ID shows verified bytes after the slash. Only V contributes to the count and total. With no P left, all V gives complete and any S gives partial. Stopped, partial and complete are terminal.

On HOLD check the selected file and your saved reference. If .audit313 is missing, damaged or no longer matches the reference, stop. Never reset progress or derive a replacement PIN from suspect state. Atomic replacement and directory locking rely on trusted local storage. Joint rollback of state and PIN, deletion, parallel copies or hostile writers can defeat this check. Only historical bytes at each check are covered. No current authority, identity or receipt follows.

From a trusted repository root run `python3 -I -B guides/R-313/check.py` for isolated process tests.
