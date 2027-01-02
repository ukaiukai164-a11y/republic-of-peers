"""No real data. Run with Python -I -B."""
import base64
import json
import os
from pathlib import Path
import sys
import tempfile


def test(folder):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import handoff as h
    need = h.need
    runner, reviewer = folder / 'runner', folder / 'reviewer'
    runner.mkdir()
    reviewer.mkdir()
    os.chdir(reviewer)
    pair = h.cms['setup']('A')
    other = h.cms['setup']('B')
    cert = Path(pair[1]).read_bytes()
    pin = h.digest(cert)
    os.chdir(runner)
    public = Path('recipient.crt')
    public.write_bytes(cert)
    mock = json.dumps(dict(candidates=[dict(finishReason='STOP', content=dict(
        role='model', parts=[dict(text='hidden', thought=True),
                            dict(text='I decline. '), dict(text='辞退します。')]))])).encode()
    expected = 'I decline. 辞退します。'.encode()
    need(h.emit(public, b'', mock) is None and h.emit(public, pin, b'{}') is None)
    line = h.emit(public, pin, mock)
    need(list(runner.iterdir()) == [runner / public])
    need(line.count(b'\n') == 1 and expected not in line and b'PRIVATE KEY' not in line)
    der = base64.b64decode(line[len(h.PREFIX):-1], validate=True)
    # Model a separate trusted receipt. Never derive production trust from log bytes.
    ref = h.digest(der)
    alt = h.cms['seal'](public, h.digest(h.CONTEXT + b'other-run') + expected)
    log = b'fixture start\n' + line + b'fixture end\n'
    os.chdir(reviewer)
    r = h.Reviewer()
    need(r.receive(pair, log, h.JOB, ref) == expected)
    need(r.receive(pair, log, h.JOB, ref) is None)
    cases = [(pair, bad, h.JOB, ref) for bad in (
        b'', b'no frame\n', log + line, line[:-1], b'prefix ' + line,
        b'ROP315:!!\n', b'x'*65536 + line, h.PREFIX + b'A'*8196 + b'\n')]
    cases += [(other, log, h.JOB, ref), (pair, log, h.JOB, None),
              (pair, log, h.JOB, h.digest(alt)), (pair, log, None, ref)]
    for i in range(len(h.JOB)):
        job = list(h.JOB)
        job[i] = 'drift'
        cases.append((pair, log, tuple(job), ref))
    for bad in (alt, der[:-1], der[:-1] + bytes([der[-1] ^ 1])):
        cases.append((pair, h.frame(bad), h.JOB, h.digest(bad)))
    for args in cases:
        refused = h.Reviewer()
        need(refused.receive(*args) is None)
        need(refused.receive(pair, log, h.JOB, ref) is None)
    return len(line), len(cases)


if __name__ == '__main__':
    os.umask(0o077)
    home = Path.cwd()
    try:
        with tempfile.TemporaryDirectory(dir='/tmp') as temp:
            try:
                result = test(Path(temp))
            finally:
                os.chdir(home)
        if Path(temp).exists():
            raise ValueError()
        print('PASS frame bytes, receiver refusals', *result)
    except Exception:
        raise SystemExit('HOLD')
