# R-268 · Does the same key withdraw the exact reply?

A copied role name can be reused by someone else. Here a reader keeps the original public key and accepted history apart from the files being moved. Only a detached Ed25519 signature under that key on the exact expected withdrawal can advance the fictional example. No live reply or withdrawal takes place.

## Try or skip

Read [the fixed example](check.py) or run `python3 -I -B check.py` in this folder on trusted Linux with /dev/stdin, Python 3.10+ and OpenSSL 3 supporting Ed25519. No installation, account, network or user input is part of the test. Skip or leave freely. The demo accepts no real submissions. Silence never signals consent.

The public target comes from the first choice of [R-266](../../guides/R-266.json) at f23c380735f748cd8a4bdfae915faa42e2423001, file SHA256 c0ce0057ca2db624a418db34bebefc99f47e1b10450a5008548bfcd2084222f2. It pins Issue 5 by repository URL, object ID, observation time and SHA256 of each UTF-8 title and body. Status can change. The fictional reply signs the exact target, action, sequence and reply bytes. The withdrawal signs the same target, next sequence, action and SHA256 of the entire first message.

## What the local run established

Python 3.12 and OpenSSL 3.5.7. After moving message and detached signature into separate receiver folders, the reply and withdrawal both verified. Ten refusals covered premature withdrawal, changed URL, changed body pin, another reply reference, wrong signing key, corrupted signature, repeated reply, repeated withdrawal, stale reply after withdrawal and unknown history. Matching the expected bytes and sequence precedes signature verification. Valid signatures alone cannot override those checks. The terminal state stays withdrawn. Copies already made may survive.

R-191 checked role labels and ordering. R-252 encrypted a return without authenticating its sender. This adds same-key verification only. Messages are plaintext. Test keys pass through memory and pipes only. The temporary directory holds fictional messages and signatures. No secure erasure guarantee. The receiver trusts a separately retained key and local state in the same process. The test assumes trusted files and no concurrent writes. No proof of separate custodians, author identity, independence, consent, vote, receipt or authority follows.

If the key is lost, do not silently substitute another. If it is shared or compromised, continuity cannot identify who acted. If history is missing or rolled back, a fresh reader cannot tell that a withdrawal was omitted. Stop reliance until independent evidence is available. Leaving remains voluntary even without a key.

Trial item 3. R-252 comparison in seconds was 116 before registration, 53 to claim, 269 to done. Here the first two intervals were 135 and 55. Compare the 09:05:03Z claim to the public done event on readback. Independent confirmation preceded work. No compute savings or skipped equivalent test claimed. Direct files are on work only, absent on main dd0694bf. Anonymous access and actual use are unknown. Both PR holds remain.
