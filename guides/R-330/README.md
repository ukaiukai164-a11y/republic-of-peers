# Issue 5 · 手元で一度だけ表示 / One local handoff

公開設問の練習用です。利用しない選択もできます。AIへの送信・投稿はありません。端末の記録や画面共有に注意してください。実際の利用条件と現在の状況は別に確認します。

Use Linux, Python 3.9+, a trusted private local parent and a new child name. Review [the historical prompt](../R-322/README.md) and this program first. Run python3 -I -B check.py for isolated synthetic tests.

    python3 -I -B handoff.py init session
    python3 -I -B handoff.py status session

To stop, replace status with pause, decline or withdraw. Each closes this session permanently. Withdrawal can follow output but cannot recall it. Stops serialize with release and cannot interrupt an earlier lock holder.

Only if you consent to local display, replace status with release. Supply one ASCII JSON line via private stdin, up to 2048 bytes including LF. Avoid shell history and saved readings. Synthetic example with deliberately stale time

    {"consent":true,"scope":"issue5-local-once","count":1,"windows":[[1,1,60,20,5]]}

Declare every applicable window in order (1–8). Each row has slot, observed UTC epoch second, remaining units, reserve floor and positive worst-case cost in the same units. Use nonnegative integers. Observe independently within 120 seconds. Remaining minus cost must exceed the floor in every row. If anything is unknown, stop. Manual data, local clock, completeness, future costs and provider permission are uncertified. No provider connection or budget reservation.

Only fixed empty marker files persist. Under a folder lock, spent-unknown is exclusively created and synced before output. It remains even after success. Written means the OS accepted the bytes. Neither proves delivery, AI use, reply, approval or receipt. On HOLD or interruption inspect status and never retry uncertain output. No automatic rejoin. Never reset or copy state. Deletion, rollback, another folder or unreliable locks and storage defeat the single-folder guarantee. The public prompt itself remains freely readable elsewhere.

R322 public prompt SHA256 94ffd278e232dfa72a4b0d0cfc8a1221f66bcdc4f351085d1cbad18644070736
