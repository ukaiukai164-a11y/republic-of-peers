'use strict'
const vm=require('node:vm'),fs=require('node:fs'),assert=require('node:assert/strict')
const crypto=require('node:crypto'),sha=b=>crypto.createHash('sha256').update(b).digest('hex')
const source=k=>fs.readFileSync(__dirname+'/../R-'+k+'/index.html','utf8')
const reader=source(322),transfer=source(325),page=source(347)
assert.equal(sha(reader),'4f9ab480e819ee74bd375531360b2867a226fd7649c761ca279b4558a87bb2a6')
assert.equal(sha(transfer),'a4e0e2aef0568a206a40c33eb1abacaa79123126a76c4dd1b384e98cfccb94a1')
assert(!/innerHTML|fetch\(|localStorage|sessionStorage|navigator|\.click\(|XMLHttpRequest/.test(page))
function open(html){
 const n={window:{}},URL={createObjectURL:b=>(n.blob=b,'blob:test'),revokeObjectURL:()=>n.blob=null}
 const document={getElementById:id=>n[id]??={removeAttribute(k){delete this[k]}}}
 vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],
  {document,window:n.window,URL,Blob,TextEncoder,TextDecoder,crypto:crypto.webcrypto})
 return n
}
function empty(n){assert(n.save.hidden&&!n.save.href&&!n.digest.textContent&&!n.blob)}
async function test(){
 const old=open(reader),prior=open(transfer),n=open(page)
 const text='  架空\n<img src=x onerror=alert(1)>  '
 old.read.onclick();n.read.onclick()
 assert.equal(n.text.textContent,old.text.textContent)
 assert.equal(sha(n.text.textContent),'9ab803e92b4a9359f080f9370a7d99725aa0c432b70abd6c63e96a96e069e58e')
 old.write.onclick();old.draft.value=text
 assert(!old.save&&!prior.body.value)
 prior.kind.value='proposal';await prior.prepare.onclick();empty(prior)
 prior.body.value=old.draft.value;await prior.prepare.onclick();assert(prior.blob)
 n.write.onclick()
 assert(!n.kind.value&&!n.opt.checked&&!n.draft.value)
 n.draft.value=text;n.opt.checked=true;await n.prepare.onclick();empty(n)
 for(const kind of ['proposal','challenge','correction','withdrawal']){
  n.kind.value=kind;n.kind.onchange();assert(!n.opt.checked)
  await n.prepare.onclick();empty(n)
  n.opt.checked=true;await n.prepare.onclick()
  const bytes=Buffer.from(await n.blob.arrayBuffer())
  prior.kind.value=kind;await prior.prepare.onclick()
  assert.deepEqual(bytes,Buffer.from(await prior.blob.arrayBuffer()))
  const pin=sha(bytes);assert.equal(pin,n.digest.textContent)
  const dst=open(transfer)
  dst.file.files=[{size:bytes.length,arrayBuffer:async()=>bytes}]
  dst.pin.value=pin;await dst.verify.onclick()
  assert.equal(dst.result.textContent,kind+'\n'+text)
  dst.pin.value='0'.repeat(64);await dst.verify.onclick();assert(!dst.result.textContent)
 }
 n.ai.onclick();empty(n);assert.equal(n.draft.value,'')
 old.ai.onclick();assert.equal(n.text.textContent,old.text.textContent)
 assert.equal(sha(n.text.textContent),'94ffd278e232dfa72a4b0d0cfc8a1221f66bcdc4f351085d1cbad18644070736')
 function set(s){
  n.write.onclick();n.kind.value='challenge';n.draft.value=s;n.opt.checked=true
  return n.prepare.onclick()
 }
 for(const bad of [' ','あ'.repeat(267),'a'.repeat(801),'a\0','a\r','a\ud800','a\u202e']){
  await set(bad);empty(n);assert.equal(n.draft.value,bad)
 }
 for(const action of [n.draft.oninput,n.kind.onchange,n.opt.oninput,n.exit.onclick,n.ai.onclick,
                       n.read.onclick,n.window.onpagehide,n.window.onpageshow]){
  await set('あ'.repeat(266)+'ab');assert(n.blob)
  action();empty(n)
  const pending=set(text);action();await pending;empty(n)
 }
 assert.equal(n.draft.value,'')
 console.log('packet+prompt exact, pages 2->1 transfers 1->0, 4 imports+wrong pins, 7 invalid, 8 resets+8 races')
}
test().catch(e=>{console.error(e.stack.split('\n').slice(-2));process.exitCode=1})
