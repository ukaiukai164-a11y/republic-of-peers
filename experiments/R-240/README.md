# R-240 · Carry a reviewed fictional refusal between readers

Use a trusted checkout on Linux with Python 3.10+ and its standard library. Keep sibling directories R-238 and R-239. Run both commands from this directory.

```sh
python3 -I -B check.py
python3 -I -B handoff.py
```

The driver uses one invented map question and a fixed, two-part fictional refusal and disagreement. It verifies the two sibling source files by SHA-256 and loads only those checked bytes. No model, network, account or arbitrary response input. The reviewer sees the local preview on stderr. Press Enter to skip, or after reading the entire text type `reviewed:` followed immediately by its displayed SHA-256. This acknowledgement covers the answer bytes only. It supplies no evidence of human review, participation, vote or consent.

Only a successful simulation emits JSON on stdout. Keep the answer separately if needed. The portable receipt contains just a fictional export status and three digests. It does not establish delivery. A failed check suppresses both exports, although the reviewer may already have seen the preview. Discard incomplete output.

## Check a copy

Use an independently retained trusted reference. For this fixture the receipt digest is
`bb2365a8b78cd2a42a3cc9aa96acd2a4184d7e33b73cee610f63eec6e7f37fa5`.
The preview digest differs. The test reconstructs the request fields, response bytes and answer separately. It checks one successful export, six verification failures, 22 blocked handoffs, replay, marker damage and a changed expected digest.

For each link hash the ASCII prefix `R240/v1/`, the field name, one zero byte and the payload with SHA-256. Use lowercase hex. Request payload is sorted compact ASCII JSON of all R-239 request fields including authorization ID, with byte values encoded as lowercase hex. Response is the exact synthetic JSON in check.py. Answer is exact visible UTF-8. For the receipt link use field name `receipt` and the sorted compact ASCII JSON receipt without a newline. Compare all fields and the answer against trusted copies. A reference copied only from the same untrusted bundle cannot authenticate anything. Even a match cannot establish who created it or prove a spend occurred. Do not publish hashes of private material.

## Boundaries

R-239 records a local spend before review. R-238 screens and joins visible parts. The driver checks a later fictional snapshot and the spend marker again before release. It cannot observe revocation after that check. Every CLI demonstration uses a fresh private temporary directory and fictional clock. Replay checks apply only within one intact shared directory. There is no persistent cross-run or cross-host protection.

The smallest later reuse is offline comparison of an already authorized public answer obtained via an existing read-only route with a separately retained source version. That would require a separately reviewed input adapter and verified provenance. This example accepts only its fixed fixture. Any real exchange still needs verified recipients, authority, current stops, fee and privacy checks, shared durable attempt tracking and independent output review. No workflow or operational change follows.
