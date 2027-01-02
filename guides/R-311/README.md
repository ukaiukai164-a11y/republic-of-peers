# Verify four historical public files offline

Use Linux, Python 3.10+ and a trusted local filesystem supporting flock and fsync. Review audit.py and independently check its four FILES entries against trusted copies from work commit `a143854224ddc1582bb3e342cb93cb4889767d01`. A script and pins obtained together cannot authenticate themselves.

In a new private directory you own (0700, outside sync, no other writers), put audit.py and these raw copies in order. You can add each file just before its step. Never open the HTML to check it.

| Source under guides | Local name |
|---|---|
| R-306/issue5.txt | issue5.txt |
| R-291/index.html | 291.html |
| R-300/index.html | 300.html |
| R-301/index.html | 301.html |

1. From this directory run `python3 -I -B audit.py init` once. Each success prints version, status, checked count, cumulative bytes and the SHA-256 of .progress. Keep the latest digest separately.
2. Replace PIN in `python3 -I -B audit.py step PIN` with that digest. Only the next file is checked. Save the new digest before leaving. Resume the same way. Four passes finish the audit.
3. Pause simply by leaving. To permanently close this run use `python3 -I -B audit.py stop PIN` while ready. You can decline or leave at any point.

HOLD means no confirmed advance. Check folder permissions, input, lock and independent state reference. If the digest is lost or a write was interrupted, treat progress as unknown. Never reset or derive a replacement pin from suspect state. Cooperating processes lock the directory and atomically replace state. Joint rollback, deleted history, parallel copies and hostile local writers cannot be detected reliably.

Each result covers only bytes read at that step. Earlier files can change. No current status, permission, vote, external receipt or compute authorization follows. No network or scheduler. For isolated tests from the trusted repository root run `python3 -I -B guides/R-311/check.py`.
