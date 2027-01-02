"""Run from trusted work root with python3 -I -B experiments/R-320/check.py."""
import base64, hashlib, json, os, runpy, subprocess, sys, tempfile
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
import receive
import types
patch=Path('proposals/R-320.patch').read_bytes()
assert hashlib.sha256(patch).hexdigest()=='c6c10542bfd0d4c805616c5ac4a132dfe893b39c48cae62c2e361e182d16d93f'
lines=patch.split(b'+++ b/tools/gemini_review.py\n')[1].splitlines(True)[1:]
src=b''.join(x[1:] for x in lines if x.startswith(b'+'))
if hashlib.sha256(src).hexdigest()!='919d76b9c8c17241bfd2b0c2a121c7e134c8de3c43e55f6fc93863a98075ec85':
    raise SystemExit(1)
r=types.ModuleType('reviewed')
exec(compile(src,'pinned candidate','exec'),vars(r))
source=Path('proposals/R-232.md').read_text().split('~~~')
title,body=source[1][1:-1],source[3][1:-1]
main='7d92ab68d73c2c119d2087dfefc863af4f2f317e'
work='b'*40
actor=dict(id=42)
label=dict(name=r.LABEL)
issue=dict(title=title,body=body,number=41,id=99,state='open',locked=False,labels=[label])
event=dict(action='labeled',sender=actor,label=label,issue=issue,repository=dict(full_name=r.REPO))
env=dict(GITHUB_EVENT_NAME='issues',GITHUB_ACTOR='fixture',GITHUB_TRIGGERING_ACTOR='fixture',
         GITHUB_ACTOR_ID='42',GITHUB_JOB='review',GITHUB_RUN_ID='777',GITHUB_RUN_ATTEMPT='1',
         GITHUB_SHA=main,GITHUB_REPOSITORY=r.REPO,GITHUB_WORKFLOW_REF=r.FLOW,
         GITHUB_WORKFLOW_SHA=main,GITHUB_REF='refs/heads/main',READ_TOKEN='reader',
         ISSUES_TOKEN='bot',GEMINI_API_KEY='fixture')
path=r.ROOT+'/issues/41'
date='1970-01-01T00:17:00Z'


class Local:
    posts=sends=0
    marker=None
    def __init__(self, fault):
        self.f=fault

    def connect(self,host,timeout):
        self.host=host
        self.status=200
        return self

    def request(self,method,url,data,h):
        f=self.f
        if self.host=='generativelanguage.googleapis.com':
            self.sends+=1
            assert method=='POST' and url==r.GEN and self.posts==1 and 'Authorization' not in h
            assert h['x-goog-api-key']=='fixture'
            prompt=json.loads(data)['contents'][0]['parts'][0]['text']
            assert title in prompt and body in prompt and 'fixture' not in prompt
            assert json.loads(data)=={'contents':[{'parts':[{'text':prompt}]}]}
            if f=='timeout': raise TimeoutError('PRIVATE')
            parts=[dict(text='hidden',thought=True),dict(text='I '),dict(text='decline.')]
            self.raw={'oversize':b'x'*65537,'bad':b'{','duplicate':b'{"a":1,"a":2}'}.get(f,
                r.encode(dict(candidates=[dict(finishReason='STOP',content=dict(role='model',parts=parts))])))
            return
        assert self.host=='api.github.com' and 'x-goog-api-key' not in h
        assert h['Authorization']=='Bearer '+('bot' if '/issues/' in url else 'reader')
        if method=='POST':
            assert url==path+'/comments'
            self.posts+=1
            if f=='lost': raise TimeoutError()
            self.status=201
            self.marker=dict(id=222,body=json.loads(data)['body'],user=dict(id=55),
                             created_at=date,updated_at=date,issue_url='https://api.github.com'+path)
            obj=self.marker
        elif url==path:
            if f=='redirect': self.status=302
            obj=dict(issue,comments=self.posts)
            if f=='drift' and self.posts: obj['body']='changed'
        elif url==path+'/events?per_page=100':
            obj=[dict(event='labeled',label=label,actor=actor,id=333,created_at=date)]*(2 if f=='repeat' else 1)
        elif url==path+'/comments?per_page=100':
            obj=[self.marker]*self.posts if f!='missing' else []
        elif url==r.ROOT+'/issues/comments/222':
            obj={} if f=='readback' else self.marker
        elif '/git/ref/' in url:
            obj=dict(ref='refs/'+url.split('/git/ref/')[1],object=dict(sha=main if url.endswith('main') else work))
        elif '/git/trees/' in url:
            paths=['LICENSE']
            if (f=='stop-main' and main in url) or (f=='stop-work' and work in url and self.posts):
                paths.append('work/PAUSE')
            obj=dict(truncated=f=='tree',tree=[dict(path=x) for x in paths])
        else:
            assert url==r.ROOT+'/contents/work/events.jsonl?ref='+work
            obj=dict(id='R-999',event='save',run='a'*16,at='1970-01-01T00:16:50Z',
                     note='' if f=='spend' else 'spent once '+main+' '+r.digest(r.encode(plan)))
            claim=dict(obj,event='claim',at='1970-01-01T00:16:00Z',note='started')
            if f=='future': obj['at']='1970-01-01T00:18:00Z'
            if f=='same': obj['at']=date
            if f=='main': obj['note']=obj['note'].replace(main,'c'*40)
            if f=='changed' and self.posts: obj['note']+='x'
            rows=[claim]+[obj]*(0 if f=='absent' else 2 if f=='renew' else 1)
            self.raw=b''.join(r.encode(row)+b'\n' for row in rows)
            return
        self.raw=r.encode(obj)

    def getheader(self,k):
        return 'next' if k=='Link' and self.f=='partial' else None

    def getresponse(self):
        return self

    def read(self,n):
        return self.raw[:n]

    def close(self):
        pass


def test(folder):
    global plan
    cms=runpy.run_path('experiments/R-252/check.py')
    old=Path.cwd()
    try:
        os.chdir(folder)
        pairs=[cms['setup'](k) for k in ('A','B')]
        cert=Path(pairs[0][1]).read_bytes()
    finally:
        os.chdir(old)
    plan=dict(cert=cert.decode(),cert_sha=r.digest(cert),case='R-999',number=41,id=99,bot=55,
              actor=42,operator='fixture',end=5000,free=True,consent=True,sole=True,
              retention=True,authorized=True)
    for fault in ['','redirect','partial','repeat','spend','tree','stop-work','stop-main','lost',
                  'missing','readback','drift','timeout','bad','duplicate','oversize','rerun','PR',
                  'key','expired','actor','consent','free','future','same','absent','renew','main','stale','late','changed']:
        fake=Local(fault)
        e=dict(env)
        p=dict(plan)
        v=dict(event)
        if fault=='rerun': e['GITHUB_RUN_ATTEMPT']='2'
        if fault=='actor': e['GITHUB_TRIGGERING_ACTOR']='other'
        if fault=='PR': v['issue']=dict(issue,pull_request={})
        if fault=='key': p['cert_sha']='0'*64
        if fault in ('consent','free'): p[fault]=False
        args=e,v,fake.connect,lambda:5000 if fault=='expired' else 2210 if fault=='stale' or fault=='late' and fake.posts else 1030
        once=r.Once()
        assert once.run(None,*args) is None and not fake.posts
        line=once.run(p,*args)
        assert once.run(p,*args) is None and fake.posts<=1
        assert fake.sends==int(fault in ('','timeout','bad','duplicate','oversize'))
        if fault:
            assert line is None
            continue
        assert line.startswith(b'ROP320:') and line.count(b'\n')==1 and b'decline' not in line
        der=base64.b64decode(line[7:-1],validate=True)
        pair,other=[tuple(str(folder/x) for x in pair) for pair in pairs]
        packet=cms['decrypt'](pair,der)
        assert packet==r.tag(plan,main,work,'777',222)+b'I decline.'
        assert not packet.startswith(r.tag(plan,main,work,'778',222))
        assert cms['decrypt'](other,der) is None
        assert cms['decrypt'](pair,der[:-1]+bytes([der[-1]^1])) is None
        job=(main,work,'777',222,'888',r.FLOW,'1','review','Single encrypted review','success')
        def read(log=line, observed=job, keys=pair, current=job, pin=r.digest(der), seen=None):
            return receive.receive(keys,plan,r.PINS,(current,r.digest(log),pin),observed,
                                   log,set() if seen is None else seen,r.visible)
        seen=set()
        assert read(seen=seen)==b'I decline.' and read(seen=seen) is None
        other_job=job[:4]+('889',)+job[5:]
        wrong=job[:2]+('778',)+job[3:]
        assert all(x is None for x in [read(line*2),read(line[:-1]),read(keys=other),
            read(observed=other_job),read(current=wrong,observed=wrong),read(pin='0'*64),
            read(b'x'*65536+line),read(b'prefix'+line)])
    print('one round trip, 30 runner holds, 8 receiver holds and replay, wrong key and tag')


with tempfile.TemporaryDirectory() as d:
    test(Path(d))
