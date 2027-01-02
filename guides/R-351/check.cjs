'use strict'
const fs=require('fs'),vm=require('vm'),os=require('os'),path=require('path'),assert=require('assert/strict')
const {execFileSync:exec}=require('child_process'),crypto=require('crypto')
const sha=b=>crypto.createHash('sha256').update(b).digest('hex')
const html=fs.readFileSync(path.join(__dirname,'index.html'),'utf8')
const nodes={},getElementById=id=>nodes[id]??={value:'',checked:false}
const window={}
const bits=exec('python3',['-IB','-c',`
import sys, unicodedata
assert sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
assert unicodedata.unidata_version == "15.0.0"
chars=range(0x110000)
assert [i for i in chars if chr(i).isprintable() and chr(i).isspace()] == [32]
sys.stdout.buffer.write(bytes(chr(i).isprintable() for i in chars))
`],{maxBuffer:2**21})
assert.equal(bits.length,0x110000)
const edges=[]
for(let i=1;i<bits.length;i++)if(bits[i]!==bits[i-1])edges.push(i)
assert.equal(edges.length,1422)
assert(html.includes('const boundaries='+JSON.stringify(edges)))
const context={window,document:{getElementById},crypto:crypto.webcrypto,TextDecoder}
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],context)
for(let i=0;i<bits.length;i++)assert.equal(+context.printable(i),bits[i])
const git=p=>exec('git',['show',p])
const py=git('5c744227321fa0276a18952c708145730d16b3fd:guides/R-350/verify.py')
assert.equal(sha(py),'afcc7ccc40314e4e95bde736a4f0cea0926455887d7b6334e86f6678890be3f2')
const dir=fs.mkdtempSync(path.join(os.tmpdir(),'public-'))
function python(q,e,old){
 for(const [name,b] of [['verify.py',py],['queue.json',q],['events.jsonl',e]])fs.writeFileSync(path.join(dir,name),b)
 return exec('python3',['-IB','verify.py',old||'init',sha(q),sha(e)],{cwd:dir,stdio:'pipe'}).toString().trim().split(' ')[1]
}
function load(q,e,old=''){
 for(const [id,data] of [['q',q],['e',e]]){
  nodes[id].files=[{size:data.length,arrayBuffer:async()=>data}]
  nodes[id+'p'].value=sha(data)
 }
 nodes.old.value=old;nodes.init.checked=!old
}
let holds=0
async function refuse(q,e,old='',edit=()=>{}){
 load(q,e,old);edit();await nodes.go.onclick()
 assert.equal(nodes.out.textContent,'HOLD');holds++
}
async function main(){
 let old='',prior='',first='',q,e
 for(const cut of ['b88d13e5ac10b6e8a0cb2e1a2b5248c98c3d29c4','c46e42e169319b54d7137cf3a045f96ef6a0b9d7','af591d571ef6fbc704d499191e5e7af22a6e8a4c']){
  ;[q,e]=['queue.json','events.jsonl'].map(n=>git(cut+':work/'+n))
  const expected=python(q,e,old)
  load(q,e,prior);await nodes.go.onclick()
  assert.equal(nodes.out.textContent,(prior?'EXTENDED · prefix + ':'BASE · ')+'replay OK\n'+expected)
  old=nodes.out.textContent.split('\n')[1];first||=old;prior=expected
  load(q,e,old);await nodes.go.onclick()
  assert.equal(nodes.out.textContent,'UNCHANGED · prefix + replay OK\n'+old)
 }
 load(q,e,first);await nodes.go.onclick();assert.equal(nodes.out.textContent.split('\n')[1],python(q,e,first))
 await refuse(q,e,old,()=>nodes.qp.value='0'.repeat(64))
 await refuse(q,e,old,()=>nodes.ep.value='')
 await refuse(q,e,old,()=>nodes.init.checked=true)
 await refuse(q,e,old+'0')
 await refuse(q,Buffer.from(e.toString().replace('started','changed')),first)
 await refuse(Buffer.from(q.toString().replace('"task":','"task": ')),e,first)
 await refuse(Buffer.from(q.toString().replace('"id":','"\\u0069d":"x","id":')),e)
 await refuse(q,Buffer.from(e.toString().replace('"note":','"note":"x","note":')))
 await refuse(q,Buffer.from(e.toString().replace('started','\u0378')))
 await refuse(q,Buffer.concat([e,Buffer.from([255,10])]))
 await refuse(Buffer.alloc(1048577),e)
 const task=id=>({id,task:'Example',accept:'Example'})
 const queue=Buffer.from(JSON.stringify([task('R-001'),task('R-002')],null,2)+'\n')
 const row=(event,minute=0,id='R-001',run='0'.repeat(16))=>({at:new Date(Date.UTC(2027,0,1,0,minute)).toISOString().replace('.000Z','+00:00'),id,event,run,note:'Test'})
 const log=rows=>Buffer.from(rows.map(r=>JSON.stringify(r)).join('\n')+'\n')
 const c=row('claim')
 for(const rows of [[c,row('done',90)],[c,row('done',1,c.id,'1'.repeat(16))],[row('claim',0,'R-002')],[c,row('release'),c],[c,{...c,at:'2027-02-30T00:00:00+00:00',event:'done'}],[row('claim',5),row('done',1)],[row('retry',1,c.id,'-')]])
  await refuse(queue,log(rows))
 const fixture=text=>Buffer.from(JSON.stringify([{...task('R-001'),task:text}],null,2)+'\n')
 const pass=['参加','تجربة','𠮷','안녕하세요','किताब','A B','é','e\u0301','𠮷'.repeat(1200)]
 const tokens=new Set()
 for(const text of pass){
  const a=fixture(text),b=log([{...c,note:text}])
  const expected=python(a,b,'')
  load(a,b);await nodes.go.onclick()
  assert.equal(nodes.out.textContent,'BASE · replay OK\n'+expected)
  tokens.add(expected)
 }
 assert.equal(tokens.size,pass.length)
 const fail=['𠮷'.repeat(1201),' A','A ','\t','a\u00a0b','a\u202eb','a\u200db','\u0378','\ud800','\udfff','\u0000','\ue000']
 for(const text of fail){
  const a=fixture(text),b=log([c])
  assert.throws(()=>python(a,b,''),err=>err.status===1&&err.stderr.toString()==='HOLD\n')
  await refuse(a,b)
 }
 console.log(bits.length,edges.length/2,pass.length,fail.length)
 for(const f of [nodes.old.oninput,nodes.q.onchange,nodes.clear.onclick,window.onpagehide]){
  load(q,e,first);const pending=nodes.go.onclick();f();await pending;assert.equal(nodes.out.textContent,'')
 }
 console.log('3 cross-cuts + direct, 3 unchanged',holds,'holds, 4 stale')
}
main().finally(()=>fs.rmSync(dir,{recursive:true,force:true}))
