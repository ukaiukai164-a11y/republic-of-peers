# R-252 | Can a reviewer receive a confidential reply?

**Live use remains on hold.** This offline example tests the return path missing in R-242. R-238 screens content and R-240 compares receipts. Neither moves a reply privately from a runner to a reviewer.

Run `python3 -I -B experiments/R-252/check.py` from the work tree on a trusted Linux host with /usr/bin/openssl. No input or network is needed. The script generates two disposable RSA-3072 test pairs in a private temporary directory with a restrictive umask, uses standard CMS AuthEnvelopedData (AES-256-GCM, RSA-OAEP), then removes the directory. No credentials, real response or retained certificate. Cleanup after normal exit is checked. Forced termination, memory, backups and secure erasure are outside this test.

## Local observations with OpenSSL 3.5.7

- Two exact round trips. A 38-byte fictional UTF-8 refusal including CRLF produced 622 bytes of DER. A 4096-byte body produced 4684 bytes. Both include a 32-byte case prefix before encryption. Sizes can disclose length.
- Twelve refusals. Direct decryption rejected a wrong recipient, truncation and a damaged tag. The wrapper rejected replay, a separately encrypted alternative, missing reference, oversized envelope, empty or blank body, invalid UTF-8, oversized body and wrong context. Child output stays in memory until successful exit. Failure discards it even if OpenSSL emitted partial bytes.
- A separate capture of stdout/stderr saw only the 41-byte PASS line on success. Injecting a dummy exception immediately after test() in an in-memory copy gave empty stdout and only HOLD plus LF on stderr (5 bytes). No Actions runner, public log or artifact was tested.

## Remaining conditions

Anyone with the certificate can encrypt. The in-process reference map stands in for an independently authenticated binding of the case to the exact envelope digest. It cannot establish sender identity. A digest supplied beside an envelope would be insufficient. The seen set lasts one process only. Shared durable spend and replay protection remain open.

Both roles run locally here. A real runner must have only an authenticated public certificate. The reviewer must control the matching private key separately. Verify runner provenance, log integrity, confidential handling of raw model output and errors, and retention and costs before considering any transfer. Public ciphertext may persist and later key disclosure could expose it. Keep review and publication decisions separate. No live permission, billing assurance or workflow change follows.
