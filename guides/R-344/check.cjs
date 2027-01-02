'use strict'
const assert=require('node:assert/strict')
const html=require('node:fs').readFileSync(__dirname+'/index.html','utf8')
const d={},window={},live=new Map()
let serial=0
const URL={createObjectURL:b=>{live.set(++serial,b);return serial},revokeObjectURL:k=>assert(live.delete(k))}
require('node:vm').runInNewContext(html.split('<script>')[1].split('</script>')[0],
 {document:{getElementById:id=>d[id]??={removeAttribute(k){delete this[k]}}},window,URL,Blob,ArrayBuffer})
const cat=(...v)=>Buffer.concat(v),b=s=>Buffer.from(s)
const bytes=(...a)=>Buffer.from(a)
function seg(m,...a){
 const n=a.length+2
 return bytes(255,m,n>>8,n&255,...a)
}
const start=bytes(255,216),end=bytes(255,217)
const qt=seg(219,0,...Array(64).fill(1))
const counts=[1,...Array(15).fill(0)]
const ht=seg(196,0,...counts,0,16,...counts,0)
const frame=(m=192,id=1,q=0)=>seg(m,8,0,1,0,1,1,id,17,q)
const scan=(id=1,t=0)=>seg(218,1,id,t,0,63,0)
const f=frame(),s=scan(),bits=bytes(63)
const ex=seg(225,...b('Exif\0\0II*\0')),com=seg(254,...b('FICTION'))
const other=cat(seg(225,...b('http://ns.adobe.com/xap/1.0/\0XMP')),seg(226,...b('ICC_PROFILE\0'),1,1,0),
 seg(225,...b('Exif\0X')),seg(225,...b('Exif\0')),seg(227,...b('Exif\0\0')),seg(225,...b('exif\0\0')))
const tail=cat(ht,f,s,bits,bytes(255,0,225,255,0,254),end)
const src=cat(start,ex,other,com,qt,ex,com,tail),original=Buffer.from(src)
const ab=x=>Uint8Array.from(x).buffer
const file=x=>({name:'FICTION',size:x.length,arrayBuffer:async()=>ab(x)})
const choose=f=>{d.file.files=[f];return d.file.onchange()}
const make=()=>d.make.onclick()
function empty(){assert(d.save.hidden);assert.equal(live.size,0);assert(!d.save.href)}
async function test(){
 const types=['Exif','COM']
 for(let mask=1;mask<=3;mask++){
  await choose(file(src));empty()
  assert.equal(d.counts.textContent,'Exif × 2 · COM × 2')
  make();empty()
  types.forEach((k,j)=>{d[k].checked=!!(mask&(1<<j));d[k].onchange()})
  empty();make()
  const E=mask&1?b(''):ex,C=mask&2?b(''):com
  assert.deepEqual(Buffer.from(await live.get(d.save.href).arrayBuffer()),cat(start,E,other,C,qt,E,C,tail))
  assert.deepEqual(src,original)
  ;[d.Exif.oninput,d.clear.onclick,window.onpagehide][mask-1]()
  empty()
 }
 const crc=src.subarray(0,-1)
 const base=cat(start,qt,ht,f,s)
 const bad=[crc,src.subarray(1),cat(src,bits),cat(start,ex,tail),cat(start,qt,ht,frame(194),s,bits,end),
  cat(base,end),cat(base,bits,s,bits,end),cat(base,bits,bytes(255,208),bits,end),
  cat(start,bytes(255,225,0,1),qt,tail),cat(start,bytes(255,225,255,255),qt,tail),
  cat(start,bytes(255),ex,qt,tail),cat(start,...Array(4096).fill(com),qt,tail),
  cat(start,qt,ht,f,f,s,bits,end),cat(start,qt,ht,f,scan(2),bits,end)]
 for(const x of bad){await choose(file(x));assert.match(d.status.textContent,/Hold/);empty()}
 let reads=0
 await choose({size:16777217,arrayBuffer(){reads++}});assert.equal(reads,0);empty()
 await choose({size:20,arrayBuffer:async()=>{throw Error('FICTION')}})
 assert.match(d.status.textContent,/Hold/);assert(!d.status.textContent.includes('FICTION'))
 await choose(file(cat(start,other,qt,tail)));d.Exif.checked=true;make();empty()
 for(const next of [d.clear.onclick,()=>choose(file(crc))]){
  let resolve
  const pending=choose({size:src.length,arrayBuffer:()=>new Promise(r=>resolve=r)})
  await next();resolve(ab(src));await pending;empty();assert.equal(d.counts.textContent,'')
 }
 assert.doesNotMatch(html,/save\.click|fetch\(|localStorage|innerHTML/)
 for(const reset of [()=>choose(file(crc)),window.onpageshow]){
  await choose(file(cat(start,com,qt,ht,f,s,bits,end)))
  d.COM.checked=true;make()
  assert.deepEqual(Buffer.from(await live.get(d.save.href).arrayBuffer()),cat(base,bits,end))
  await reset();empty()
 }
 console.log('3 subsets plus 2 one-pixel copies exact, revoked',serial,'invalid',bad.length,'oversize, error, absent, 2 stale')
}
test().catch(()=>{console.error('check failed');process.exitCode=1})
