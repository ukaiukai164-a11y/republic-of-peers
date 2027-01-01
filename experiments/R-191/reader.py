"""Read-only fictional exercise. No authority, even on a match."""
import hashlib
import os
import re
import stat
import sys


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise ValueError
        return stream.read(65537)


def inspect(data, receipt, anchor):
    if not (0 < len(data) <= 65536 and 0 < len(receipt) <= 65536):
        return 'pending'
    if digest(receipt) != anchor or not data.endswith(b'\n'):
        return 'pending'
    rows = data[:-1].split(b'\n')
    manifest = b'fiction1\n' + b''.join(
        f'{len(row)} {digest(row)}\n'.encode() for row in rows)
    if receipt != manifest or len(rows) > 64:
        return 'pending'
    positions = {}
    previous = '-'
    for n, row in enumerate(rows, 1):
        fields = row.decode('utf8').split('|')
        if len(fields) != 11:
            return 'pending'
        version, case, rule, roster, target, seq, prev, role, source, kind, text = fields
        if n == 1:
            members = roster
            proposal = digest(text.encode())
        if (version, case, rule, roster, target, seq, prev) != (
                'v1', 'pond', 'A1', members, proposal, str(n), previous):
            return 'pending'
        if members not in ('AB', 'ABC') or role not in ('A','B','C') or source != 'fixture-' + role:
            return 'pending'
        if not re.fullmatch('[A-Za-z][A-Za-z .]{0,119}', text):
            return 'pending'
        if n == 1:
            if kind != 'proposal':
                return 'pending'
        elif kind in ('yes', 'no'):
            if role in positions:
                return 'pending'
            positions[role] = kind
        elif kind == 'withdraw':
            if positions.get(role) != 'yes':
                return 'pending'
            positions[role] = kind
        elif kind not in ('objection', 'response'):
            return 'pending'
        previous = digest(row)
    if all(positions.get(role) == 'yes' for role in members):
        return 'fictional-all-yes'
    return 'pending'


if __name__ == '__main__':
    result = 'pending'
    try:
        _, path, receipt, anchor = sys.argv
        result = inspect(read(path), read(receipt), anchor)
    except (ValueError, OSError):
        pass
    print(result)
    sys.exit(int(result == 'pending'))
