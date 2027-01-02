'use strict'
const assert=require('node:assert/strict')
const html=require('node:fs').readFileSync(__dirname+'/index.html','utf8')
const ui={file:{},pick:{},clear:{},out:{}},win={}
require('node:vm').runInNewContext(html.split('<script>')[1].split('</script>')[0],
 {document:{getElementById:id=>ui[id]},window:win,ArrayBuffer})
const cat=(...v)=>Buffer.concat(v)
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
const base=cat(start,qt,ht,f,s)
const sample=cat(base,bits,end)
const meta=m=>seg(m,...Buffer.from('PRIVATE'),255,217)
const jpg=(...v)=>cat(start,...v,qt,ht,f,s,bits,end)
const file=b=>({size:b.length,name:'PRIVATE',arrayBuffer:async()=>Uint8Array.from(b).buffer})
const run=(...files)=>{ui.file.files=files;return ui.file.onchange()}
let count=0
function check(re){
 assert.match(ui.out.textContent,re)
 assert.doesNotMatch(ui.out.textContent,/PRIVATE|vpAg/)
 count++
}
const bad=/Invalid/,none=/No listed flags/
async function test(){
 await run(file(sample));check(none)
 for(let i=0;i<16;i++){
  await run(file(jpg(meta(224+i))));check(new RegExp('APP'+i+'$'))
 }
 await run(file(cat(jpg(meta(225),meta(237),meta(254)),bytes(1))));check(/APP1.*APP13.*COM.*Trailing/s)
 await run(file(cat(base,bytes(255,0,63),end)));check(none)
 await run(file(cat(base,bits,bytes(255),end)));check(none)
 const trio=seg(192,8,0,1,0,1,3,1,17,0,2,17,0,3,17,0)
 const rgb=seg(218,3,1,0,2,0,3,0,0,63,0)
 await run(file(cat(start,qt,ht,trio,rgb,bytes(3),end)));check(none)
 const tail=cat(bits,end)
 for(const b of [
  Buffer.alloc(150),sample.subarray(0,-1),cat(base,end),cat(base,bits,bytes(255,208),tail),
  cat(base,bits,s,tail),cat(base,bits,bytes(255,255,0),tail),
  jpg(bytes(255,225,0,1)),jpg(bytes(255,225,255,255)),jpg(seg(221,0,1)),
  jpg(f),jpg(seg(219,0,1)),jpg(seg(196,0,...Array(16).fill(0))),
  cat(start,ht,f,s,tail),cat(start,qt,f,s,tail),
  cat(start,qt,ht,trio,seg(218,3,1,0,1,0,3,0,0,63,0),tail),
  ...[scan(2),scan(1,16),scan(1,1),seg(218,1,1,0,0,62,0)].map(x=>cat(start,qt,ht,f,x,tail)),
  ...[frame(194),frame(192,1,1),seg(192,8,0,0,0,1,1,1,17,0)].map(x=>cat(start,qt,ht,x,s,tail)),
  jpg(...Array(4093).fill(seg(224)))]){
  await run(file(b));check(bad)
 }
 let reads=0
 await run({size:16777217,arrayBuffer(){reads++}});check(bad);assert.equal(reads,0)
 await run();check(bad)
 await run({...file(sample),size:100});check(bad)
 await run({size:99,arrayBuffer(){throw Error('PRIVATE')}});check(bad)
 let release
 const late={size:sample.length,arrayBuffer:()=>new Promise(r=>{release=r})}
 const first=run(late)
 await run(file(jpg(meta(254))))
 release(await file(sample).arrayBuffer());await first;check(/COM/)
 const second=run(late)
 ui.clear.onclick();release(await file(sample).arrayBuffer());await second;check(/^$/)
 await run(file(sample));win.onpagehide();check(/^$/)
 assert(!/fetch\(|\.name\b|innerHTML|localStorage|XMLHttpRequest|sendBeacon|createObjectURL/.test(html))
 console.log(count,'simulated verdict checks passed')
}
test().catch(()=>{console.error('FAIL');process.exitCode=1})
