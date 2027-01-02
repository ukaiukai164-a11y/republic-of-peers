'use strict'
const assert=require('node:assert/strict'),z=require('node:zlib')
const html=require('node:fs').readFileSync(__dirname+'/index.html','utf8')
const ui={file:{},pick:{},clear:{},out:{}},win={}
require('node:vm').runInNewContext(html.split('<script>')[1].split('</script>')[0],
 {document:{getElementById:id=>ui[id]},window:win,ArrayBuffer})
const cat=(...v)=>Buffer.concat(v)
const word=n=>{const b=Buffer.alloc(4);b.writeUInt32BE(n);return b}
function chunk(type,b=Buffer.alloc(0)){
 const body=cat(Buffer.from(type),b)
 return cat(word(b.length),body,word(z.crc32(body)))
}
const sig=Buffer.from('89504e470d0a1a0a','hex')
const head=(c=2,d=8,w=1)=>chunk('IHDR',cat(word(w),word(1),Buffer.from([d,c,0,0,0])))
const h=head(),id=chunk('IDAT',z.deflateSync(Buffer.alloc(4))),end=chunk('IEND')
assert.equal(end.toString('hex'),'0000000049454e44ae426082')
const png=(...v)=>cat(sig,h,...v,id,end)
const sample=png(),meta=t=>chunk(t,Buffer.from('PRIVATE'))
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
 for(const [k,r] of [['eXIf',/Exif/],['iTXt',/Text/],['zTXt',/Text/],['tEXt',/Text/],['tIME',/Time/],['vpAg',/Other ancillary/]]){
  await run(file(png(meta(k))));check(r)
 }
 await run(file(cat(png(meta('eXIf'),meta('tEXt')),Buffer.from('PRIVATE'))));check(/Exif.*Text.*Trailing/s)
 const broken=Buffer.from(sample);broken[30]^=1
 for(const b of [broken,Buffer.alloc(100),sample.subarray(0,-1),png(h),png(meta('AAAb')),png(meta('abca')),png(meta('a1Ag')),
  ...[head(3),head(2,4),head(2,8,0)].map(x=>cat(sig,x,id,end)),
  cat(sig,h,id,meta('tEXt'),id,end),cat(sig,h,id,chunk('PLTE',Buffer.alloc(3)),end),
  cat(sig,h,meta('tIME'),meta('tIME'),end),cat(sig,h,id,chunk('IEND',Buffer.alloc(1))),
  cat(sig,h,word(0xffffffff),id,end),png(...Array(4094).fill(chunk('aaAa')))]){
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
 await run(file(png(meta('tIME'))))
 release(await file(sample).arrayBuffer());await first;check(/Time/)
 const second=run(late)
 ui.clear.onclick();release(await file(sample).arrayBuffer());await second;check(/^$/)
 await run(file(sample));win.onpagehide();check(/^$/)
 assert(!/fetch\(|\.name\b|innerHTML|localStorage|XMLHttpRequest|sendBeacon|createObjectURL/.test(html))
 console.log(count,'simulated verdict checks passed')
}
test().catch(()=>{console.error('FAIL');process.exitCode=1})
