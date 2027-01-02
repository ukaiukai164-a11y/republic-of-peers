'use strict'
const assert=require('node:assert/strict'),z=require('node:zlib')
const html=require('node:fs').readFileSync(__dirname+'/index.html','utf8')
const d={},window={},live=new Map()
let serial=0
const URL={createObjectURL:b=>{live.set(++serial,b);return serial},revokeObjectURL:k=>assert(live.delete(k))}
require('node:vm').runInNewContext(html.split('<script>')[1].split('</script>')[0],
 {document:{getElementById:id=>d[id]??={removeAttribute(k){delete this[k]}}},window,URL,Blob,ArrayBuffer})
const cat=(...v)=>Buffer.concat(v),b=s=>Buffer.from(s)
const word=n=>{const x=Buffer.alloc(4);x.writeUInt32BE(n);return x}
function chunk(k,v=b('')){
 const body=cat(b(k),v)
 return cat(word(v.length),body,word(z.crc32(body)))
}
const sig=Buffer.from('89504e470d0a1a0a','hex')
const h=chunk('IHDR',cat(word(1),word(1),Buffer.from([8,3,0,0,0])))
const pre=cat(sig,h,chunk('gAMA',word(45455)),chunk('PLTE',Buffer.alloc(3)),chunk('tRNS',Buffer.from([128])))
const data=z.deflateSync(Buffer.alloc(2))
const a=chunk('IDAT',data.subarray(0,3)),c=chunk('IDAT',data.subarray(3)),end=chunk('IEND')
const t=chunk('tEXt',b('Comment\0FICTION')),i=chunk('iTXt',b('Title\0\0\0\0\0例'))
const v=chunk('zTXt',cat(b('Note\0\0'),z.deflateSync(b('FICTION'))))
const src=cat(pre,t,v,a,c,i,t,end),original=Buffer.from(src)
const ab=x=>Uint8Array.from(x).buffer
const file=x=>({name:'FICTION',size:x.length,arrayBuffer:async()=>ab(x)})
const choose=f=>{d.file.files=[f];return d.file.onchange()}
const make=()=>d.make.onclick()
function empty(){assert(d.save.hidden);assert.equal(live.size,0);assert(!d.save.href)}
async function test(){
 const types=['tEXt','zTXt','iTXt']
 for(let mask=1;mask<=7;mask++){
  await choose(file(src));empty()
  assert.equal(d.counts.textContent,'tEXt × 2 · zTXt × 1 · iTXt × 1')
  make();empty()
  types.forEach((k,j)=>{d[k].checked=!!(mask&(1<<j));d[k].onchange()})
  empty();make()
  const T=mask&1?b(''):t
  assert.deepEqual(Buffer.from(await live.get(d.save.href).arrayBuffer()),cat(pre,T,mask&2?b(''):v,a,c,mask&4?b(''):i,T,end))
  assert.deepEqual(src,original)
  ;[d.tEXt.oninput,d.clear.onclick,window.onpagehide,window.onpageshow,d.tEXt.onchange,d.clear.onclick,window.onpagehide][mask-1]()
  empty()
 }
 const crc=Buffer.from(src);crc[crc.length-1]^=1
 const bad=[crc,src.subarray(1),src.subarray(0,-1),cat(src,b('!')),cat(sig,h,a,c,end),cat(pre,h,a,c,end),
 cat(pre,a,t,c,end),cat(pre,end),cat(pre,...Array(4096).fill(t),a,c,end),
 ...['ABCD','abca','acTL','fcTL','fdAT','dSIG'].map(k=>cat(pre,chunk(k),a,c,end))]
 for(const x of bad){await choose(file(x));assert.match(d.status.textContent,/Hold/);empty()}
 let reads=0
 await choose({size:16777217,arrayBuffer(){reads++}});assert.equal(reads,0);empty()
 await choose({size:20,arrayBuffer:async()=>{throw Error('FICTION')}})
 assert.match(d.status.textContent,/Hold/);assert(!d.status.textContent.includes('FICTION'))
 await choose(file(cat(pre,a,c,end)));d.tEXt.checked=true;make();empty()
 for(const next of [d.clear.onclick,()=>choose(file(crc))]){
  let resolve
  const pending=choose({size:src.length,arrayBuffer:()=>new Promise(r=>resolve=r)})
  await next();resolve(ab(src));await pending;empty();assert.equal(d.counts.textContent,'')
 }
 assert.doesNotMatch(html,/save\.click|fetch\(|localStorage|innerHTML/)
 console.log('7 subsets exact, revoked',serial,'invalid',bad.length,'oversize, error, absent, 2 stale')
}
test().catch(()=>{console.error('check failed');process.exitCode=1})
