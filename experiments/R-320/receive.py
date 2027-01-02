"""Private offline library. Caller independently verifies provenance and retains replay state."""
import base64
import hashlib
import json
import re
import subprocess
from pathlib import Path


def need(value):
    if not value:
        raise ValueError


def digest(data):
    return hashlib.sha256(data).hexdigest()


def receive(pair, plan, pins, expected, observed, log, seen, screen):
    """Trusted local caller only. No log fetching or console output."""
    try:
        case = plan['case']
        need(case not in seen)
        seen.add(case)
        repo = 'ukaiukai164-a11y/republic-of-peers'
        flow = repo + '/.github/workflows/gemini-peer.yml@refs/heads/main'
        job, log_sha, der_sha = expected
        need(type(log) is bytes and 0<len(log)<=65536 and job==observed and digest(log)==log_sha)
        main, work, run, marker, job_id, source, attempt, name, step, status = job
        need((source,attempt,name,step,status)==(flow,'1','review','Single encrypted review','success'))
        need(all(re.fullmatch('[0-9a-f]{40}',x) for x in (main,work)))
        need(all(re.fullmatch('[1-9][0-9]*',x) for x in (run,job_id)))
        need(type(marker) is int and marker>0)
        need(0<len(log)<=65536 and log.count(b'ROP320:')==1 and log.endswith(b'\n'))
        line, = (x for x in log.split(b'\n') if b'ROP320:' in x)
        match = re.fullmatch(rb'(?:[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9:]{8}(?:\.[0-9]+)?Z )?ROP320:([A-Za-z0-9+/=]{4,8192})\r?',line)
        der = base64.b64decode(match[1],validate=True)
        need(base64.b64encode(der)==match[1] and digest(der)==der_sha)
        need(digest(Path(pair[1]).read_bytes())==plan['cert_sha']==digest(plan['cert'].encode()))
        context = ['R320',repo,flow,plan,main,work,run,1,marker,pins]
        tag = hashlib.sha256(json.dumps(context,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).digest()
        result = subprocess.run(['openssl','cms','-decrypt','-binary','-inform','DER',
                                 '-recip',pair[1],'-inkey',pair[0],'-passin','pass:'],
                                input=der,capture_output=True,timeout=10)
        need(result.returncode==0 and result.stdout[:32]==tag)
        body = result.stdout[32:]
        need(0<len(body)<=4096)
        screen(body)
        return body
    except Exception:
        return None
