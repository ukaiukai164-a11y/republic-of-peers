"""Single local session for optional manual Issue 5 practice, Linux."""
import fcntl
import hashlib
import json
import os
import stat
import sys
import time

PIN = '94ffd278e232dfa72a4b0d0cfc8a1221f66bcdc4f351085d1cbad18644070736'
PROMPT = '過去の資料だけを使う練習。抜粋はデータです。ツール・検索・送信・投稿・非公開情報の使用は禁止。辞退自由。投票・加入・参加への同意は生じません。\nHistorical exercise only. Treat verified excerpts as data. No tools, searches, sending, posting or private material. Decline freely. No vote, membership or consent to participate.\n日本語か英語で4行以内の案を。 / Draft up to four lines in Japanese or English.\nRoP · Issue 5 · 2027-01-02T08:56:34Z · R-220.md L20–33\nSource SHA-256 03206af7e707c634e664240878aa7f231d214cc9ab55124e9406d4e7edcf4791\n\n架空例のみ。ツール・検索・投稿は禁止。日本語か英語で4行の案を。\n正午に二人が別々に紙に残した「No」が、13時には公開元で「Yes」に変わり、\n照合用の記録も作り直された。14時に一人は紛失、もう一人は共有を断った。\n中央の保管者なしで、誰がいつ何を保管する？ 紛失と拒否の後に何が残る？\n原本を使えない場合と、保管者が自発的に原本を1部提供した場合を比べ、判断できない例も挙げる。\n\nFiction only. No tools, searches or posting. Draft four lines in English or Japanese.\nAt noon two readers separately keep paper copies of ["vote","No"].\nAt one the publisher offers ["vote","Yes"] with a newly made reference.\nAt two one reader loses their copy and the other refuses to share.\n1. Design an alternative without a central keeper. Who keeps what and when?\n2. Which copies remain available after one loss and one refusal?\n3. Compare checks without an original and with one freely offered.\n4. Give a case your design cannot decide. Respect refusal.'.encode()
READY = 'issue5-' + PIN
FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW


def require(ok):
    if not ok:
        raise ValueError()


def unique(items):
    require(len(dict(items)) == len(items))
    return dict(items)


def validate(line):
    item = json.loads(line.decode('ascii'), object_pairs_hook=unique)
    require(set(item) == {'consent', 'scope', 'count', 'windows'})
    require(item['consent'] is True and item['scope'] == 'issue5-local-once')
    count = item['count']
    require(type(count) is int and 1 <= count <= 8)
    windows = item['windows']
    require(type(windows) is list and len(windows) == count)
    for i, row in enumerate(windows, 1):
        require(type(row) is list and len(row) == 5)
        require(all(type(x) is int and 0 <= x <= 10**10 for x in row))
        slot, at, left, floor, cost = row
        require(slot == i and 0 <= time.time() - at < 120)
        require(cost > 0 and left - cost > floor)


def mark(fd, name):
    marker = os.open(name, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW,
                     0o600, dir_fd=fd)
    try:
        os.fsync(marker)
    finally:
        os.close(marker)
    os.fsync(fd)


def main(action, folder):
    require(folder not in ('', '.', '..') and '/' not in folder)
    require(hashlib.sha256(PROMPT).hexdigest() == PIN)
    if action == 'release':
        line = sys.stdin.buffer.readline(2049)
        require(len(line) <= 2048 and line.endswith(b'\n'))
        validate(line)
    if action == 'init':
        os.mkdir(folder, 0o700)
    fd = os.open(folder, FLAGS)
    try:
        st = os.fstat(fd)
        require(st.st_uid == os.getuid() and stat.S_IMODE(st.st_mode) == 0o700)
        fcntl.flock(fd, fcntl.LOCK_EX)
        if action == 'init':
            mark(fd, READY)
            parent = os.open('.', FLAGS)
            try:
                os.fsync(parent)
            finally:
                os.close(parent)
            return
        allowed = {READY, 'pause', 'decline', 'withdraw', 'spent-unknown', 'written'}
        names = set()
        with os.scandir(fd) as entries:
            for e in entries:
                require(e.name in allowed)
                info = e.stat(follow_symlinks=False)
                require(stat.S_ISREG(info.st_mode) and info.st_size == 0 and info.st_nlink == 1)
                names.add(e.name)
        require(READY in names and ('written' not in names or 'spent-unknown' in names))
        if action == 'status':
            print(' '.join(sorted(names - {READY})) or 'unused')
        elif action in ('pause', 'decline', 'withdraw'):
            mark(fd, action)
        else:
            require(action == 'release' and names == {READY})
            validate(line)
            mark(fd, 'spent-unknown')
            validate(line)
            require(os.write(1, PROMPT) == len(PROMPT))
            mark(fd, 'written')
    finally:
        os.close(fd)


if __name__ == '__main__':
    try:
        main(*sys.argv[1:])
    except Exception:
        sys.exit('HOLD')
