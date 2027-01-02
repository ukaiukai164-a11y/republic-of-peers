# Issue 5 · 一度だけ手元で表示 / Local display

Linux、Python 3.9+ と Tk が必要です。[R330](../R-330/README.md) を隣のフォルダーに置き、コードを確認して python3 -I -B panel.py で起動します。AI 呼び出しや送信はありません。

Keep the trusted R-330/handoff.py beside the R-331 directory. Start with python3 -I -B panel.py. No JSON or terminal commands are needed afterwards.

1. Select a stable private parent owned by you (mode 0700). Enter a session name using 1–48 ASCII letters, digits, underscore or hyphen. Init creates a new child only on request. Use Status for existing sessions.
2. Enter all applicable windows from row one without gaps. Supply actual observation times manually as Unix seconds and nonnegative integers in consistent units. Remaining minus positive maximum cost must exceed the floor. Unknown or stale? Stop. Readings are self-reported and never certified.
3. Check completeness and consent, then Release for one local display. Clear or close to discard the form and prompt. Status markers remain. Pause, Decline and Withdraw are terminal. Withdrawal cannot recall prior output.

Spent-unknown means consumed even if interrupted. Written additionally indicates a successful OS write. Neither proves viewing or sending. On HOLD check Status and never repeat an uncertain release. No automatic retries. Copies, rollback or concurrent changes outside the trusted program defeat guarantees. Keep code and directories stable. No app log of readings. Screen, OS and memory traces may persist.

Run python3 -I -B check.py for synthetic headless controller tests with real subprocesses. Native display behavior and actual participation remain unverified.
