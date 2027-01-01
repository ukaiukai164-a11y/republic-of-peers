"""Offline synthetic CMS interoperability check. No external input or sender."""
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile


def require(ok):
    if not ok:
        raise ValueError()


def openssl(*args, data=b''):
    return subprocess.run(['/usr/bin/openssl', *args], input=data,
                          capture_output=True, timeout=10, env={'PATH': '/usr/bin:/bin'})


def setup(name):
    key, cert = name + '.key', name + '.crt'
    require(openssl('req', '-new', '-x509', '-newkey', 'rsa:3072', '-noenc',
                    '-days', '1', '-subj', '/CN=Fixture' + name,
                    '-keyout', key, '-out', cert).returncode == 0)
    require(Path(key).stat().st_mode & 0o077 == 0)
    return key, cert


def seal(cert, payload):
    result = openssl('cms', '-encrypt', '-binary', '-aes-256-gcm',
                     '-outform', 'DER', '-recip', cert, '-keyopt',
                     'rsa_padding_mode:oaep', data=payload)
    require(result.returncode == 0)
    info = openssl('cms', '-cmsout', '-inform', 'DER', '-print', data=result.stdout)
    require(info.returncode == 0 and b'authEnvelopedData' in info.stdout
            and b'aes-256-gcm' in info.stdout)
    return result.stdout


def decrypt(pair, envelope):
    # Buffer all child output privately, including any unauthenticated bytes.
    result = openssl('cms', '-decrypt', '-binary', '-inform', 'DER',
                     '-recip', pair[1], '-inkey', pair[0], data=envelope)
    return result.stdout if result.returncode == 0 else None


def digest(blob):
    return hashlib.sha256(blob).digest()


def receive(pair, envelope, case, trusted, seen):
    if not 0 < len(envelope) <= 8192 or case in seen or trusted.get(case) != digest(envelope):
        return None
    seen.add(case)
    raw = decrypt(pair, envelope)
    if raw is None or not raw.startswith(case):
        return None
    body = raw[len(case):]
    if not 0 < len(body) <= 4096:
        return None
    try:
        return body if body.decode('utf-8').strip() else None
    except UnicodeError:
        return None


def test():
    pair, other = setup('A'), setup('B')
    case = b'fixture/issue-1/request-1/run-1\n'
    body = '架空の回答。辞退します。\r\n'.encode()
    envelope = seal(pair[1], case + body)
    # This separate mapping simulates an authenticated external reference.
    trusted, seen = {case: digest(envelope)}, set()
    require(receive(pair, envelope, case, trusted, seen) == body)
    require(receive(pair, envelope, case, trusted, seen) is None)
    require(decrypt(other, envelope) is None)
    require(decrypt(pair, envelope[:-1]) is None)
    require(decrypt(pair, envelope[:-1] + bytes([envelope[-1] ^ 1])) is None)
    alternate = seal(pair[1], case + b'fictional alternative')
    require(receive(pair, alternate, case, trusted, set()) is None)
    require(receive(pair, envelope, case, {}, set()) is None)
    require(receive(pair, b'x' * 8193, case, trusted, set()) is None)
    for raw in [case, case + b' ', case + b'\xff', case + b'x' * 4097, b'other\n' + body]:
        blob = seal(pair[1], raw)
        require(receive(pair, blob, case, {case: digest(blob)}, set()) is None)
    limit = seal(pair[1], case + b'x' * 4096)
    require(receive(pair, limit, case, {case: digest(limit)}, set()) == b'x' * 4096)
    return len(body), len(envelope), len(limit)


if __name__ == '__main__':
    try:
        previous = Path.cwd()
        os.umask(0o077)
        with tempfile.TemporaryDirectory(dir='/tmp') as folder:
            os.chdir(folder)
            try:
                sizes = test()
            finally:
                os.chdir(previous)
        require(not Path(folder).exists())
        print('PASS body, DER, max-body DER', *sizes)
    except Exception:
        raise SystemExit('HOLD')
