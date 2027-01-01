# Pond · Offline practice / オフライン練習

Practice pausing and leaving a fictional two-task queue. No accounts, messages or real balances. Use a trusted Linux desktop with Python 3.10+, Tk, SQLite and the unchanged neighboring R-209 directory. From this directory launch once with `python3 -I -B panel.py`. After launch use the controls only.

1. Choose a dedicated trusted local folder. Cancel closes the panel. **Inspect / 確認** checks for a saved practice session. Use the same folder every time and only one window.
2. For a new session, set how much to keep in hourly tokens, daily tokens and weekly requests. Try the defaults 6, 12 and 2. **Join once / 参加** creates pond-210/pond209.db for the fixed pond-v1 scope. Floors cannot be edited after joining.
3. **Low balance / 不足** tries one step with zero hourly tokens. Look for Reserve limit. **Normal / 通常** tries one step with the displayed balances. Each step must leave more than all three floors after deducting 4 hourly tokens, 4 daily tokens and 1 weekly request. High floors can keep the queue on hold.
4. Review the draft and claim on screen. **Pause / 停止** requires **Resume / 再開**. Resume alone runs nothing. Only another explicit step can advance the queue.
5. **Leave forever / 退出** ends participation for this workspace, including after completion or uncertain delivery. **Close / 閉じる** simply closes the window. Neither erases evidence.

After leaving, **Left • No new dispatch** confirms that the panel will run no more tasks in this workspace. **Unfinished** describes remaining work only. Last attempt still shows any unresolved delivery. 「未完了」は残作業を表します。退出後は新規実行できません。

If disconnected, inspect before doing anything else. If the result is unknown, never resend. You can still leave after a verified read. If inspection fails, stop. Do not reset the database or switch folders to repeat an attempt.

架空の練習専用です。同じ専用フォルダで「確認」を押し、初回のみ残す量を設定して「参加」します。「不足」「通常」はそれぞれ1回だけ試します。結果不明時は再送せず、退出後も記録は残ります。

The widget tests use stand-ins with real local runner processes. Window layout, input devices and accessibility remain visually unverified. For headless checks run `python3 -I -B check.py` and `python3 -I -B check_panel.py` here.
