# Verify the fixed public history offline

Use a trusted static checkout with a complete local .git directory,
Linux, Python 3.10+ and Git supporting --no-lazy-fetch (tested on 2.56.1).
Obtain the runner, dependencies and reference IDs from independently trusted
sources. From the checkout root run once:

```
python3 -I -B tools/verify_history.py
```

Observed exit 0 and `PASS genesis | linear 89 | sync | linear 90`.
HOLD (2), interruption or unexpected output means stop. Five synthetic
genesis faults (missing or pre-existing log, extra path, wrong parent,
bad claim) returned HOLD with zero false passes. All 43 prior tests passed.

[Genesis](../reviews/R-061.md) checks the parent, complete file maps,
queue pin and single claim. [R-059](audit_interval.md) then checks the
seven pins and ledger through the decision. [R-060](../experiments/R-060.md)
checks the ordered merge, approved two-file change and following report.
The second linear interval ends at 2bf37b7d8e67fc2ebeb51ac50a8f86c83189a859.
The runner pins dependency bytes and caps each subprocess at 24 seconds.
It reads fixed objects without fetching, checking out or changing settings.

No live branch status, later edits, historical authenticity, actual assent
or authority are certified. A substituted trust anchor invalidates the
premise. Future baseline changes need separate decisions. This tool has
no operational role.
