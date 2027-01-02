# R-305 | Offline Git read comparison

From the root of a trusted, complete local clone containing the work history, run
`python3 -I -B experiments/R-305/check.py`. No package installation or fetch is needed.
Check the script and its pins independently before use. Both paths use the same local Git store.

The fixed R-304 commit names the three files in each of guides/R-291, R-300 and R-301.
SHA-256 values match the separately recorded release checks. The script pins Git blob IDs
and lengths from that commit. It checks each ordered frame, recomputes both hashes and
compares all bytes with the individual reads. Eleven damaged streams must fail, including
missing objects, swapped results, incorrect lengths, wrong types and leftover bytes.

On 2027-01-02 UTC, after one warmup each, ten serial pairs alternated which method ran first.
Elapsed milliseconds per nine files include Git startup, reading, validation and equality checks.

| Direct Git invocations per sample | Min | Median | Max |
|---|---:|---:|---:|
| 9 individual show | 48.039 | 49.996 | 62.973 |
| 1 cat-file --batch | 4.493 | 7.976 | 17.006 |

This measures a local warm-cache workload. Cache state and scheduling vary. It measures
neither task turnaround nor resource savings. No operational procedure changes.
Keep independent review, fresh remote refs, stops, usage, approvals and all R-227 checks.
