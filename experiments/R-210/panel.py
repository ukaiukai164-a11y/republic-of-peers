"""Local fictional dashboard. Run with python3 -I -B panel.py."""
import sys
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, ttk

sys.path.insert(0, str(Path(__file__).resolve().parent))
from controller import Controller, SCOPE, TASKS, snapshot


class Panel:
    def __init__(self, root, ctl):
        self.ctl = ctl
        box = ttk.Frame(root, padding=18)
        box.pack(fill="both", expand=True)
        for i in range(3):
            box.columnconfigure(i, weight=1)

        def line(row, text):
            widget = ttk.Label(box, text=text, justify="left", wraplength=640)
            widget.grid(row=row, column=0, columnspan=3, sticky="ew", pady=5)
            return widget

        line(0, f"OFFLINE   /   {SCOPE}     Fictional practice • 架空の練習   No messages sent")
        line(1, "Inspect first. Set reserves before joining.  確認 → 残す量を設定 → 参加")
        self.inputs = []
        for i, (name, val) in enumerate(zip(("Tokens / hour", "Tokens / day", "Requests / week"),
                                            ("6", "12", "2"))):
            ttk.Label(box, text=name).grid(row=2, column=i, sticky="w")
            field = ttk.Entry(box, width=15)
            field.insert(0, val)
            field.grid(row=3, column=i, sticky="ew", padx=3)
            self.inputs.append(field)
        self.buttons = {}
        for action, title, row, col in [
                ("inspect", "Inspect / 確認", 4, 0), ("join", "Join once / 参加", 4, 1),
                ("low", "Low balance / 不足", 9, 0), ("normal", "Normal / 通常", 9, 1),
                ("pause", "Pause / 停止", 10, 0), ("resume", "Resume / 再開", 10, 1),
                ("exit", "Leave forever / 退出", 10, 2)]:
            b = ttk.Button(box, text=title)
            b.grid(row=row, column=col, sticky="ew", padx=3, pady=6)
            self.buttons[action] = b
        self.status = line(5, "")
        self.evidence = line(6, "")
        self.step_label = line(7, "")
        self.samples = line(8, "")
        self.notice = line(11, "")
        line(12, "Leave ends participation in this workspace. Close only closes the view.\n"
                 "退出は取り消せません。閉じるだけでは退出しません。")
        ttk.Button(box, text="Close / 閉じる", command=root.destroy).grid(row=13, column=2)
        self.render()

    def invoke(self, version, key):
        args = {}
        if key == "join":
            values = [e.get() for e in self.inputs]
            if not all(v.isascii() and v.isdecimal() and len(v) <= 10 and
                       int(v) <= 10**9 for v in values):
                self.notice.configure(text="Use whole numbers from 0 to 1000000000.")
                return
            args["floors"] = list(map(int, values))
        if key in ("low", "normal"):
            args["low"] = key == "low"
            key = "tick"
        self.ctl.act(version, key, **args)
        self.render()

    def render(self):
        c = self.ctl
        s = c.state
        allowed = c.allowed()
        for i, field in enumerate(self.inputs):
            field.configure(state="normal")
            if s:
                field.delete(0, "end")
                field.insert(0, str(s["reserve"][i]))
            if "join" not in allowed:
                field.configure(state="disabled")
        for key, button in self.buttons.items():
            route = "tick" if key in ("normal", "low") else key
            enabled = route == "inspect" or route in allowed
            button.configure(state="normal" if enabled else "disabled",
                             command=lambda k=key, v=c.version: self.invoke(v, k))
        self.notice.configure(text=c.notice)
        self.evidence.configure(text="")
        self.step_label.configure(text="Run ONE fictional step / どちらかで1回だけ試す"
                                  if "tick" in allowed else "")
        self.samples.configure(text="No step available / 実行不可")
        if not s:
            self.status.configure(text="Disconnected / 未確認" if s is None else "Not joined / 未参加")
            return
        p = s["progress"]
        mode = s["mode"]
        last = "Unknown • 送信不明 / Do not retry" if mode == "unknown" else (
            "Simulated / 模擬完了" if p else "None / なし")
        reason = {"quota": "Reserve limit / 残量不足", "done": "Complete / 完了",
                  "unknown": "Blocked / 保留", "on": "Unfinished / 未完了"}[mode]
        consent = {"on": "On / 参加中", "pause": "Paused / 停止中", "exit": "Left / 退出済"}[s["consent"]]
        if s["consent"] == "exit":
            self.notice.configure(text="Left • No new dispatch / 退出済み・新規実行なし")
        elif mode == "unknown":
            self.notice.configure(text="Unresolved • Do not retry / 結果不明・再送禁止")
        elif s["consent"] == "pause":
            self.notice.configure(text="Paused • No dispatch / 停止中・実行なし")
        next_id = TASKS[p] if "tick" in allowed else "—"
        self.status.configure(text=f"Participation   {consent}\nLast attempt   {last}\n"
                                   f"Queue   {reason}     Next   {next_id}     Progress   {p}/2")
        draft = "   ".join(f"{k} · {text}" for k, text in s["draft"])
        self.evidence.configure(text=f"Epoch {s['epoch']}     Claim {s['claim'] or '—'}\nDraft   {draft or '—'}")
        if "tick" in allowed:
            a = snapshot(p, False)
            used, limit = a["week"]
            self.samples.configure(text=f"A: remaining tokens/hour 0 (low) or {a['hour']} (normal), "
                                        f"day {a['day']}   •   B: week {used}/{limit} requests used")


def main():
    root = tk.Tk()
    root.withdraw()
    root.title("Pond • Offline practice")
    folder = filedialog.askdirectory(parent=root, mustexist=True,
                                     title="Choose a trusted local practice folder / 練習用フォルダ")
    if not folder:
        root.destroy()
        return
    Panel(root, Controller(folder))
    root.deiconify()
    root.mainloop()


if __name__ == "__main__":
    main()
