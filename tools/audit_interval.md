# Local ledger interval audit

Use an independently trusted copy of this tool alongside trusted rop.py and
reserve.py. Use Linux, Python 3.10+ and recent Git with --no-lazy-fetch.
Supply a trusted static local Git directory and two independently pinned
lowercase 40-character commit IDs. Example tested with Git 2.56.1:

```
python3 -I -B tools/audit_interval.py .git 205dec4e8d120beea663b84fdc11ef9e893096be 2bf37b7d8e67fc2ebeb51ac50a8f86c83189a859
python3 -I -B -m unittest discover -s tests
```

Observed PASS 90 (exit 0) and 43 tests passed including synthetic histories.
HOLD (exit 2), interruption or any unexpected result requires investigation.
No checkout, candidate imports, replacement refs, network transport or writes.
Only the queue, LF-terminated event log and seven paths in PINS are covered.
Each snapshot must replay and preserve prior ordered task definitions,
event bytes and baseline regular protected blobs and modes.

Limits are 128 transitions, 1 MiB per read object, 32 MiB cumulative Git
output and a 20 second deadline with a 21 second alarm. Assume healthy
local Git storage and trusted configuration. No hostile filesystem sandbox.
Handle merges and approved changes like R-028 separately, verify the decision
and pin a fresh baseline. No assurance of origin, consent, append authority,
unvisited branches or trust anchor integrity. No operational integration.
