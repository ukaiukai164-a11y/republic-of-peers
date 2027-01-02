"""From trusted work root, python3 -I -B experiments/R-316/check.py"""
from pathlib import Path
from copy import deepcopy
import runpy, json, textwrap, tempfile, subprocess as s
from hashlib import sha256

base='7d92ab68d73c2c119d2087dfefc863af4f2f317e'
path='.github/workflows/gemini-peer.yml'
patch=Path('proposals/R-316.patch').read_bytes()
with tempfile.TemporaryDirectory() as d:
    f=Path(d)/path
    f.parent.mkdir(parents=True)
    original=s.check_output(['git','show',base+':'+path])
    f.write_bytes(original)
    s.run(['git','apply','-'],cwd=d,input=patch,check=True)
    yaml=f.read_text()
    assert 'if: false' in yaml and 'secrets.' not in yaml and 'pull_request_target:' not in yaml
    ns={'__name__':'offline'}
    exec(textwrap.dedent(yaml.split('run: |\n')[1].split('          PY\n')[0]).split('\n',1)[1],ns)
    s.run(['git','apply','-R','-'],cwd=d,input=patch,check=True)
    assert f.read_bytes()==original
    print('candidate',sha256(yaml.encode()).hexdigest())
ref=runpy.run_path('experiments/R-314/check.py')
fields=ref['inputs']
extract=ref['p'].extract
Once=ns['Once']
actor={'login':'fixture'}
label={'name':'gemini-review'}
issue=dict(id=100,number=41,title=fields[0],body=fields[1],state='open',locked=False,labels=[label])
event=dict(action='labeled',actor='fixture',triggering_actor='fixture',sender=actor,label=label,
           repository=dict(full_name='fixture/repo'),sha=base,attempt=1,issue=issue,run_id=99)
history=dict(id=71,event='labeled',actor=actor,label=label)
proof=dict.fromkeys('consent free budget reviewed sole serial spent reservation'.split(),True)
plan=dict(repo='fixture/repo',operator='fixture',app=42,event=event,issue=issue,label_event=history,
          proof=proof,main=base,start=1000,end=2200,marker='Fixture reservation only. No retry.',
          spend=b'fixture prior spend 41',**{'rop/work':'fixture-work'})

class Fake:
    marker=None
    sent=reserved=0
    def __init__(self,fault='',phase=0):
        self.fault,self.phase=fault,phase
    def bad(self,k):
        return self.fault==k and self.phase==self.reserved
    def proof(self):
        return dict(proof,**{k:False for k in proof if self.bad(k)})
    def get(self,url):
        if '/issues/comments/' in url:
            return {} if self.bad('readback') else self.marker
        if '/issues/' in url:
            return {} if self.bad('drift') else issue
        if '/git/ref/' in url:
            key='main' if url.endswith('/main') else 'rop/work'
            return dict(object=dict(sha='' if self.bad(key) else plan[key]))
        assert '/git/trees/' in url
        pause=self.bad('pause-main' if base in url else 'pause-work')
        return dict(truncated=self.bad('tree'),tree=[dict(path='work/PAUSE' if pause else 'LICENSE')])
    def page(self,url):
        rows=[history] if '/events?' in url else ([self.marker] if self.marker else [])
        if (self.bad('duplicate') and '/comments?' in url) or (self.bad('relabel') and '/events?' in url): rows=rows+[{}]
        if self.bad('missing'): rows=[]
        return rows,self.bad('incomplete')
    def raw(self,url):
        return b'other' if self.bad('ledger') else plan['spend']
    def clock(self):
        now=1010+self.reserved*10
        return (2200,2199) if self.bad('expired') else (now,800 if self.bad('stale') else now)
    def post(self,url,data):
        self.reserved+=1
        assert data=={'body':plan['marker']} and self.reserved==1
        if self.bad('unknown'): raise TimeoutError()
        self.marker=dict(id=15,body=data['body'],user=dict(id=42),created_at='t',updated_at='t')
        return self.marker
    def simulate(self,model,values):
        self.sent+=1
        assert self.reserved==self.sent==1 and values==fields and model=='gemini-helium'
        if self.bad('timeout'): raise TimeoutError()
        return b'{}' if self.bad('unsafe') else ref['raw']

def trial(fake,e=event,v=fields,ok=False):
    once=Once()
    args=(fake,e,v,extract)
    assert once.run(*args)=='HOLD' and not fake.reserved
    assert once.run(*args,deepcopy(plan))==('FIXTURE_SCREENED_OUTPUT_DISABLED' if ok else 'HOLD')
    assert once.run(*args,plan)=='HOLD'
    assert fake.sent==int(ok or fake.fault in ('timeout','unsafe'))

trial(Fake(),ok=True)
for phase in (0,1):
    for k in [*proof,'main','rop/work','pause-main','pause-work','ledger','tree','expired',
              'stale','drift','incomplete','duplicate','missing','relabel']:
        trial(Fake(k,phase))
for k in ('unknown','readback','timeout','unsafe'): trial(Fake(k,1))
for edits in (dict(attempt=2),dict(actor='other'),dict(issue=dict(issue,pull_request={})),dict(action='edited')):
    trial(Fake(),dict(event,**edits))
trial(Fake(),v=fields+('extra',))
print('one screened fixture, 51 holds, disabled and replay checked')
