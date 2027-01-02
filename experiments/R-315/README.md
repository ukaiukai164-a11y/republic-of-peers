# One encrypted reply in a simulated public log

Run `python3 -I -B experiments/R-315/check.py` on a trusted unchanged Linux work tree with /usr/bin/openssl. No inputs, provider calls or network. The R-314 fixture supplies the case, Issue version, input pins, workflow, run and first attempt. The R-295 parser screens a synthetic reply. Only visible bytes up to 4096 enter R-252 CMS with the context digest (RSA-3072 OAEP, AES-256-GCM AuthEnvelopedData). The runner folder receives only the pinned public certificate. The private reviewer gets exact bytes only after all checks.

One canonical ROP315 line with standard base64 and LF fits a 65536-byte simulated log. No plaintext, private keys or OpenSSL diagnostics in the log. A missing or altered frame, unknown result or conflicting job stops review. No retry. The reviewer object is single-use in memory only. Two folders on one host do not isolate principals. The test models a separate receipt using the same DER bytes. It proves neither independent provenance nor sender identity. Anyone with the certificate can encrypt.

## Before any real use

For one separately authorized first attempt, verify the official repository, workflow SHA, run, attempt, job ID, step and conclusion before reading only that job's log. Confirm exact framing and timestamp handling, compare the envelope digest against a separately authenticated observation, and stop if unavailable. A digest beside the ciphertext is insufficient. No actual job or transport has been checked. No artifact, cache or paid runner is proposed.

Treat logs as public. Ciphertext can persist and disclose length. Later key exposure can reveal content. Require explicit acceptance of retention and a designated reviewer with dedicated private Cloud storage, authenticated one-case public certificate and no key sharing. Never put the private key on the runner or in Git. Normal temporary cleanup cannot guarantee erasure after crashes, snapshots or backups. Preserve both stop checks, free-only conditions, prior spend and independent review. Publication needs its own decision. No current authority follows.
