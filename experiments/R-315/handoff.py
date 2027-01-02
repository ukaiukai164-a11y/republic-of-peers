"""Synthetic offline job frame. Never prints input or invokes a provider."""
import base64
from hashlib import sha256
from pathlib import Path
import runpy


def pinned(path, digest):
    src = Path(__file__).resolve().parents[1] / path
    if sha256(src.read_bytes()).hexdigest() != digest:
        raise ValueError()
    return runpy.run_path(str(src))


cms = pinned('R-252/check.py', '16e6f5295779c1d3635ef8ab5d36bbbda275060a26cc593d8648a5bf370659b7')
pre = pinned('R-314/preflight.py', '93918b948d3d54a507b5be27567acad6c290966451c203fe85756616a6466777')
screen = pinned('R-294/response.py', 'cc61ff591270e47a5378791670e56e3f1a9a139ee1c612c6688cfbce733a3d70')['visible']
need = cms['require']
digest = cms['digest']
PREFIX = b'ROP315:'
# Canonical fixed fixture only. Expected job membership supplied separately.
CONTEXT = b'\0'.join(x.encode() for x in (
    'R315-v1', pre['PROOF']['prior_spend'], pre['TARGET']['repo'],
    pre['TARGET']['issue_id'], pre['TARGET']['revision'], *pre['PINS'],
    pre['PROOF']['main'], pre['PROOF']['workflow'], pre['EVENT']['run'], 'attempt-1'))
JOB = (CONTEXT, 'fixture-job-1', 'fixture-step', 'success')


def frame(der):
    need(0 < len(der) <= 6144)
    return PREFIX + base64.b64encode(der) + b'\n'


def emit(cert, cert_pin, mock):
    try:
        need(digest(Path(cert).read_bytes()) == cert_pin)
        body, _ = pre['extract'](mock)
        need(0 < len(body) <= 4096)
        return frame(cms['seal'](cert, digest(CONTEXT) + body))
    except Exception:
        return None


class Reviewer:
    def __init__(self):
        self.used = False

    def receive(self, pair, log, observed_job, trusted_der_digest):
        if self.used:
            return None
        self.used = True
        try:
            need(observed_job == JOB)
            need(type(log) is bytes and 0 < len(log) <= 65536)
            need(log.count(PREFIX) == 1 and log.endswith(b'\n'))
            line, = (row for row in log.split(b'\n') if row.startswith(PREFIX))
            need(len(line) <= len(PREFIX) + 8192)
            der = base64.b64decode(line[len(PREFIX):], validate=True)
            need(frame(der) == line + b'\n' and digest(der) == trusted_der_digest)
            packet = cms['decrypt'](pair, der)
            need(packet is not None and packet.startswith(digest(CONTEXT)))
            body = packet[32:]
            need(0 < len(body) <= 4096)
            screen(body)
            return body
        except Exception:
            return None
