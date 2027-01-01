# Did the ledger record the intended action?

Copy guard.py and witness.json from an independently verified public copy.
In their directory run `python3 -I -B guard.py` with Python 3.11.
No login, cloud, Git, network, or private input is needed for this replay.
Expect a mismatch for save versus release and a match for the later hold.
The small witness pins the last row and ledger digest at four public commits.
It cannot establish the missing history on its own. The intended save is a
counterfactual reconstruction changing only the event kind, based on the
incident report in reviews/R-226.md. No save or dispatch occurred in this test.

## Verify against retained sources

Use a trusted, complete offline Git checkout containing the four commits
and the reviewed baseline tools. Avoid partial clones that could fetch.
From this directory run `python3 -I -B check.py` and `python3 -I -B cases.py`.
The first checks the parent chain, exact prior bytes, public digests and Board
replay. The second compares full file inventories, reading ledger, queue and
report bytes and retaining Git type and object IDs for unchanged files.
The synthetic save exists in memory only. No operation is submitted.

## Independent inputs

candidate.compare accepts the trusted Board class, expected base, observed
parent list, complete before and after trees, exact intended row, allowed new
files with exact bytes, and two state tuples (count, task status, active pair,
next state, next ID) evaluated at event time. Bind the before tree to the
independently known base and derive the actual parents and trees separately.
Never derive the intended event or permissions from an untrusted candidate.
Only single-event transitions with optional new regular artifacts are covered.
Queue changes, retry and arbitrary edits are excluded.

screened adds a separate private official stdin check after comparison.
Supply a bounded trusted binary stream ending at EOF. Never put readings
in a witness, command argument or report. The standalone --reading-stdin
mode checks freshness alone. Neither mode grants authority. A trusted clock,
complete official windows, current remote tip, stop checks and separate
authorization remain external. A stale snapshot can still match history.
Keep independently held source copies and compare pins out of band.
Digests cannot establish authorship, consent, completeness or fresh authority.
This experiment needs independent review before operational use.

For another committed single-event change, cases.committed(base, commit,
row, additions, states) is the read-only Python entry point in a trusted
checkout. Both IDs must be full SHA-1 commit IDs. Supply an ordered row
(at, id, event, run, note), a dictionary of independently approved new paths
to exact bytes and the two state tuples described above. The helper reads
the actual commit header and both recursive Git file inventories itself.
It compares every listed file, including modes and the object IDs of unrelated
files. It reads exact bytes for every allowed addition. A missing or altered
report or an incorrect base fails the included historical test. This file
comparison assumes normal well-formed Git trees. It excludes empty directory
objects, working tree files, and index-only changes. Use a complete local
repository with trusted Git configuration, code and objects. The adapter is
for small trusted archives and does not defend against resource exhaustion.
A match says nothing about a live lease or permission to publish.
