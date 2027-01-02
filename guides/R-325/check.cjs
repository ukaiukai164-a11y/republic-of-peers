const fs=require('node:fs'),os=require('node:os'),vm=require('node:vm')
const assert=require('node:assert/strict'),crypto=require('node:crypto')
const sha=b=>crypto.createHash('sha256').update(b).digest('hex')
const html=fs.readFileSync(__dirname+'/index.html','utf8')
assert(html.includes("default-src 'none'")&&!/innerHTML|fetch\(|localStorage|sessionStorage|\.click\(|navigator|XMLHttpRequest/.test(html))
function app(){
 const n={},window={},URL={createObjectURL:b=>(n.blob=b,'blob:fixture'),revokeObjectURL:()=>n.blob=null}
 const document={getElementById:id=>n[id]??={removeAttribute(k){delete this[k]}}}
 vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],
  {document,window,crypto:crypto.webcrypto,TextEncoder,TextDecoder,URL,Blob})
 return n
}
async function make(n,type,text){
 n.kind.value=type;n.body.value=text
 await n.prepare.onclick()
 if(n.save.hidden)return null
 const b=Buffer.from(await n.blob.arrayBuffer())
 assert.equal(sha(b),n.digest.textContent)
 return b
}
async function read(n,b,pin=sha(b)){
 n.pin.value=pin;n.file.files=[{size:b.length,arrayBuffer:async()=>b}]
 await n.verify.onclick()
 return n.result.textContent
}
async function test(dir){
 const a=app(),b=app(),text='反対\n<img src=x onerror=alert(1)>'
 for(const sub of ['/a','/b'])fs.mkdirSync(dir+sub)
 for(const kind of ['proposal','challenge','correction','withdrawal']){
  const data=await make(a,kind,text)
  assert.deepEqual(data,await make(app(),kind,text))
  fs.writeFileSync(dir+'/a/test',data)
  fs.copyFileSync(dir+'/a/test',dir+'/b/test')
  assert.equal(await read(b,fs.readFileSync(dir+'/b/test'),a.digest.textContent),kind+'\n'+text)
 }
 const raw=await make(a,'proposal',text),s=raw.toString()
 const bad=[s.replace('7427413105','7427413106'),s.replace('proposal','other'),
  s.replace('"version":1','"version":2'),s.replace('{','{"version":1,'),s.replace('{','{"extra":1,'),
  s.trim(),s+' ',s.slice(1),Buffer.from([255]),Buffer.alloc(2049),Buffer.alloc(0)]
 for(const x of bad)assert.equal(await read(b,Buffer.from(x)),'')
 for(const p of ['','0'.repeat(64),sha(raw).slice(1)])assert.equal(await read(b,raw,p),'')
 assert.equal(await read(b,Buffer.from(s.replace('反対','賛成')),sha(raw)),'')
 for(const t of ['  ','a'.repeat(801),'\u202e','\ud800'])assert.equal(await make(a,'proposal',t),null)
 assert(await make(a,'proposal','a'.repeat(800)))
 a.body.oninput()
 assert(!a.blob&&a.save.hidden&&!a.digest.textContent)
 const pending=make(a,'proposal',text)
 a.clear.onclick()
 assert.equal(await pending,null)
 const waiting=read(b,raw)
 b.file.onchange()
 assert.equal(await waiting,'')
 await read(b,raw)
 b.clear.onclick()
 assert(!b.result.textContent&&!b.pin.value&&!a.body.value)
 console.log('4 disk round trips, 11 malformed, 4 digest refusals, bounds, isolation, clear and races passed')
}
const dir=fs.mkdtempSync(os.tmpdir()+'/draft-')
test(dir).finally(()=>fs.rmSync(dir,{recursive:true,force:true}))
