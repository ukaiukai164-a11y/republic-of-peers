# Resume the Issue 5 paper exercise

Skip freely or read [R-220](../R-220.md) lines 26–33 on paper. This optional bookmark shows one question at a time. No account, model, scheduler, provider check or posting. Historical exercise only. Keep your answers on paper.

Use Python 3.9+ on local Linux with directory locking and fsync. Review the script independently. In a new private directory you own (mode 0700, single writer, outside any repository or sync service), put resume.py and the raw R-220.md from guides at b0b1e66197cd1fb4c72c197a86e0408c5644ebb0. Check the 5,376 bytes and SHA-256 against separately trusted R-266. Run from this directory.

1. Choose a minimum remaining percentage (0–99), fixed count of applicable windows (1–8, keep their order on paper) and question limit (1–4). Example `python3 -I -B resume.py opt-in 20 2 4`. This creates bookmark.json once. Record the printed digest separately after **every** success, including pause.
2. Substitute your latest paper digest for PIN. Run `python3 -I -B resume.py next PIN`. On stdin enter one JSON array of UTC Unix seconds followed by one integer percentage per window, then EOF (Ctrl-D on a blank line). Example shape `[1700000000,80,20]` is fictional and expired. Use fresh observations only, strictly increasing and under 120 seconds old. If unknown, decline. These are self-reports, never permission for compute or evidence of usage. No credentials or private text.
3. Any value at or below your floor records paused without spending a question. When ready, use `python3 -I -B resume.py renew PIN` with a new observation. If all clear the floor, it displays the next question immediately. Otherwise it remains paused. Each display spends one step before output. Finished is terminal.
4. Leave at any time. For a terminal stop before completion run `python3 -I -B resume.py stop PIN` without a reading. No command resumes a stopped bookmark. If anything fails, stop using it.

Transfer only while inactive. Move the state and verified files to another private folder and keep using the separately retained latest digest. Retire the old copy. The state stores source pin, floor, window count, cap, progress, latest accepted timestamp and mode. No percentages from readings or answers are retained by the script. Terminal history and device backups may persist.

A digest cannot detect rollback of both state and paper reference, parallel copies, false clocks, missing declared windows or a deliberate new enrollment after deletion. Never reconstruct a lost pin from the file or initialize over a missing session. A crash can spend a step without delivering it or leave a temporary file. On uncertainty abandon the bookmark and use paper.

From the original checkout run `python3 -I -B guides/R-289/test_resume.py`. Tests use temporary directories, distinct processes and fictional readings only.
