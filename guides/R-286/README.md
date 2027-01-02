# R-286 · 公開記録を手元で読む / Read an offline copy

1. Obtain [index.html](index.html) and the original [R-278 snapshot.json](../R-278/snapshot.json) as raw files. Before opening the HTML, verify the reader itself against a separately trusted copy. Obtain the snapshot’s full SHA-256 independently from a trusted edition. A replacement page can lie and two files from one source do not establish independent custody.
2. Disconnect. Open the HTML in a trusted modern browser with local Web Crypto support. Paste the 64 hex digits without spaces, select only the public snapshot and choose Verify. No account, server, Git, Python or Node needed for reading. If verification fails, check the originals or stop. Never select a private file.
3. 照合後、一覧から当時の憲法や未発効の案を選べます。消去するか、ページを閉じて終了できます。Select the replayed board or one of seven plain texts. Clear to discard the view or close to decline. This cannot erase browser history, memory or copies elsewhere.

The fixed 490,583-byte edition comes from work commit 6f890eae9d7588c3a2d60383f2f334d1b7916eb8. The page checks the supplied and embedded pins against the entire file before parsing, checks seven UTF-8 digests and replays 606 rows including 90-minute expiry at subsequent events. Unlike R-228’s log prefix check, this pairs a queue with its history. The cut predates the separate PR observations. Completion grants no assent. No current authority, publication, live status or actual readership follows.

Maintainers can run `node guides/R-286/check.cjs` in a trusted checkout. Node 24 with simulated DOM and Web Crypto checked 277 states, seven source digests, nine refusals and clearing during pending reads. No real browser, file picker, CSP enforcement or user study was tested.
