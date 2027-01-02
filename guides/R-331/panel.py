"""Local Linux controller for R-330."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

RUNNER = Path(__file__).resolve().parents[1] / 'R-330' / 'handoff.py'
CODE = '0faf06d247f10dcc1f3bd1737715ed3cd940db0738ff7f9ab4f8aafe67c34d29'
PROMPT = '94ffd278e232dfa72a4b0d0cfc8a1221f66bcdc4f351085d1cbad18644070736'
ACTIONS = ('init', 'status', 'pause', 'decline', 'withdraw', 'release')
HOLD = 'HOLD · Check status, never retry uncertain output'


def require(ok):
    if not ok:
        raise ValueError()


def invoke(parent, name, action, data=b''):
    require(action in ACTIONS and re.fullmatch('[A-Za-z0-9_-]{1,48}', name))
    require(Path(parent).is_absolute() and not Path(parent).is_symlink())
    st = os.stat(parent)
    require(st.st_uid == os.getuid() and not st.st_mode & 0o077)
    require(not RUNNER.is_symlink() and RUNNER.is_file())
    require(hashlib.sha256(RUNNER.read_bytes()).hexdigest() == CODE)
    p = subprocess.run([sys.executable, '-I', '-B', str(RUNNER), action, name],
                       cwd=parent, input=data, capture_output=True, timeout=5)
    require(p.returncode == 0 and not p.stderr)
    return p.stdout


def perform(parent, name, action, rows=(), complete=False, consent=False):
    try:
        payload = b''
        if action == 'release':
            require(complete is True and consent is True and 1 <= len(rows) <= 8)
            windows = []
            for i, row in enumerate(rows, 1):
                require(len(row) == 4 and all(re.fullmatch('[0-9]{1,11}', x) for x in row))
                windows.append([i, *map(int, row)])
            payload = (json.dumps(dict(consent=True, scope='issue5-local-once',
                                       count=len(rows), windows=windows)) + '\n').encode()
        raw = invoke(parent, name, action, payload) if action != 'status' else b''
        state = invoke(parent, name, 'status').decode('ascii').removesuffix('\n')
        flags = state.split(' ')
        require(state == 'unused' or (flags == sorted(set(flags)) and
                set(flags) <= {'pause', 'decline', 'withdraw', 'spent-unknown', 'written'}))
        if action == 'release':
            require(state == 'spent-unknown written' and hashlib.sha256(raw).hexdigest() == PROMPT)
            return state, raw.decode()
        require(not raw and (action == 'status' or action in flags or
                             (action == 'init' and state == 'unused')))
        return state, ''
    except Exception:
        return HOLD, ''


def gui():
    import tkinter as tk
    from tkinter import ttk, filedialog
    from tkinter.scrolledtext import ScrolledText

    root = tk.Tk()
    root.title('Issue 5 · 手元で一度だけ表示')
    box = ttk.Frame(root, padding=12)
    box.pack(fill='both', expand=True)
    parent, name, state = tk.StringVar(), tk.StringVar(), tk.StringVar()
    complete, consent = tk.BooleanVar(), tk.BooleanVar()
    lines = [[tk.StringVar() for _ in range(4)] for _ in range(8)]
    output = ScrolledText(box, width=78, height=9, wrap='word', exportselection=False)
    root.report_callback_exception = lambda *_: clear()

    def show(status='', text=''):
        state.set(status)
        output.configure(state='normal')
        output.delete('1.0', 'end')
        output.insert('1.0', text)
        output.configure(state='disabled')

    def clear(*args):
        for row in lines:
            for x in row:
                x.set('')
        consent.set(False)
        complete.set(False)
        show()

    def edit(*args):
        consent.set(False)
        complete.set(False)
        show()

    def act(action):
        rows = [[x.get() for x in row] for row in lines]
        while rows and not any(rows[-1]):
            rows.pop()
        args = (parent.get(), name.get(), action, rows, complete.get(), consent.get())
        clear()
        show(*perform(*args))

    def choose():
        clear()
        parent.set(filedialog.askdirectory(mustexist=True))

    ttk.Label(box, text='Historical practice only · No sending · Pause, decline and withdrawal close this session.').pack()
    bar = ttk.Frame(box)
    bar.pack(fill='x', pady=6)
    ttk.Button(bar, text='Private folder', command=choose).pack(side='left')
    ttk.Label(bar, textvariable=parent, width=32).pack(side='left')
    ttk.Label(bar, text='Session').pack(side='left')
    ttk.Entry(bar, textvariable=name, exportselection=False).pack(side='left')
    grid = ttk.Frame(box)
    grid.pack()
    for j, title in enumerate(('Observed Unix seconds', 'Remaining', 'Reserve floor', 'Max cost')):
        ttk.Label(grid, text=title).grid(row=0, column=j+1)
    for i, row in enumerate(lines, 1):
        ttk.Label(grid, text=str(i)).grid(row=i, column=0)
        for j, field in enumerate(row, 1):
            ttk.Entry(grid, textvariable=field, width=18, exportselection=False).grid(row=i, column=j)
            field.trace_add('write', edit)
    for x in (parent, name):
        x.trace_add('write', clear)
    for x, label in [(complete, 'I checked every applicable window within 120 seconds.'),
                     (consent, 'I choose one local display of the historical Issue 5 prompt.')]:
        ttk.Checkbutton(box, text=label, variable=x, command=show).pack(anchor='w')
    buttons = ttk.Frame(box)
    buttons.pack(pady=5)
    for key in ACTIONS:
        ttk.Button(buttons, text=key.title(), command=lambda k=key: act(k)).pack(side='left')
    ttk.Button(buttons, text='Clear', command=clear).pack(side='left')
    ttk.Label(box, textvariable=state).pack()
    output.pack(fill='both', expand=True)
    root.protocol('WM_DELETE_WINDOW', lambda: (clear(), root.destroy()))
    show()
    root.mainloop()


if __name__ == '__main__':
    try:
        gui()
    except Exception:
        sys.exit('Panel unavailable')
