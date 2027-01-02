'use strict'
const fs=require('node:fs'), vm=require('node:vm'), assert=require('node:assert/strict')
const html=fs.readFileSync(__dirname+'/index.html','utf8')
const ui=Object.fromEntries([...html.matchAll(/ id="(\w+)"/g)].map(m=>[m[1],{files:[]}]))
for(const k of ['a','b'])Object.defineProperty(ui[k],'value',{set(){this.files=[]}})
const win={},crypto={subtle:require('node:crypto').webcrypto.subtle}
ui.mode.value='pair'
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],
 {window:win,document:{getElementById:k=>ui[k]},crypto,ArrayBuffer})
const file=data=>({name:'PRIVATE',size:data.length,arrayBuffer:async()=>Uint8Array.from(data).buffer})
function set(k,...files){ui[k].files=files;ui[k].onchange()}
function mode(v){ui.mode.value=v;ui.mode.onchange()}
const go=()=>ui.go.onclick()
const match='一致 / Match',diff='不一致 / Different',hold='照合不可 / Check inputs, size and browser'
let count=0
function verdict(want){
 assert.equal(ui.result.textContent,want)
 assert.equal(ui.digest.textContent,'')
 assert(!Object.values(ui).some(o=>String(o.textContent).includes('PRIVATE')))
 count++
}
async function trial(){
 const start=performance.now(),empty=file([]),limit=file(Buffer.alloc(16777216))
 const sample=fs.readFileSync(__dirname+'/../R-220.md')
 const pin='03206af7e707c634e664240878aa7f231d214cc9ab55124e9406d4e7edcf4791'
 const other=fs.readFileSync(__dirname+'/../R-253.txt')
 const changed=Buffer.from(sample)
 changed[changed.length-1]^=1
 let reads=0
 const spy={size:1,arrayBuffer(){reads++;throw Error('PRIVATE')}}
 for(const [a,b,want] of [
  [file(sample),file(sample),match],[file(sample),file(other),diff],
  [file(sample),file(changed),diff],[empty,empty,match],[limit,limit,match],
  [spy,{size:16777217},hold],[spy,{size:-1},hold]
 ]){
  set('a',a);set('b',b);await go();verdict(want)
 }
 assert.equal(reads,0)
 set('b',empty);await go();verdict(hold)
 set('a');await go();verdict(hold)
 set('a',empty,empty);await go();verdict(hold)
 set('a',{...empty,size:1});await go();verdict(hold)
 mode('hash')
 set('a',file(sample))
 for(const [value,want] of [[pin.toUpperCase(),match],['0'.repeat(64),diff],
  [pin.slice(1),hold],[pin+'0',hold],['g'.repeat(64),hold]]){
  ui.pin.value=value;ui.pin.oninput();await go();verdict(want)
  assert.equal(ui.warning.hidden,want===hold)
  ui.reveal.onclick()
  assert.equal(ui.digest.textContent,want===hold?'':pin)
 }
 assert(ui.hints.hidden)
 ui.showHints.onclick()
 assert.equal(ui.formats.textContent,'')
 mode('pair')
 const png=Buffer.from('89504e470d0a1a0a','hex'),jpg=Buffer.from('ffd8ff','hex')
 const gif=Buffer.from('GIF89a'),webp=Buffer.from('RIFF0000WEBP')
 const unknown='不明 / Unknown'
 const cases=[
  [png,png,'PNG','PNG',match],
  [png,Buffer.concat([png,Buffer.from('PRIVATE')]),'PNG','PNG',diff],
  [jpg,png,'JPEG','PNG',diff],
  [gif,Buffer.from('GIF87a'),'GIF','GIF',diff],
  [webp,gif,'WebP','GIF',diff],
  [png.slice(0,7),jpg.slice(0,2),unknown,unknown,diff],
  [gif.slice(0,5),webp.slice(0,11),unknown,unknown,diff],
  [Buffer.from('RIFF0000WAVE'),Buffer.from('FAKE0000WEBP'),unknown,unknown,diff],
  [Buffer.alloc(0),Buffer.alloc(0),unknown,unknown,match],
  [Buffer.concat([jpg,Buffer.from('PRIVATE')]),webp,'JPEG','WebP',diff]
 ]
 for(const [left,right,x,y,want] of cases){
  let reads=0
  const input=(buf,name)=>({...file(buf),name,type:'image/gif',arrayBuffer:async()=>{
   reads++
   return Uint8Array.from(buf).buffer
  }})
  set('a',input(left,'PRIVATE.txt'))
  ui.showHints.onclick()
  assert(ui.hints.hidden && !ui.formats.textContent)
  set('b',input(right,'PRIVATE.jpg'))
  await go()
  assert.equal(ui.result.textContent,want)
  assert(!ui.hints.hidden && !ui.formats.textContent && !ui.digest.textContent)
  ui.showHints.onclick()
  assert.equal(ui.formats.textContent,'A · '+x+'   /   B · '+y)
  assert.equal(reads,2)
 }
 set('b',spy);await go()
 ui.showHints.onclick()
 assert(ui.hints.hidden && !ui.formats.textContent && ui.result.textContent===hold)
 console.log(cases.length,'header pairs passed')
 let release
 const delayed={...file(png),arrayBuffer:()=>new Promise(r=>{release=r})}
 set('a',delayed);ui.pin.value=pin
 const old=go()
 mode('pair')
 set('a',file([1]));set('b',file([2]));await go()
 release(Uint8Array.from(png).buffer);await old;verdict(diff)
 ui.showHints.onclick()
 assert.equal(ui.formats.textContent,'A · '+unknown+'   /   B · '+unknown)
 set('a',delayed)
 const pending=go()
 ui.clear.onclick();release(Uint8Array.from(png).buffer);await pending;verdict('')
 ui.showHints.onclick()
 assert(ui.hints.hidden && !ui.formats.textContent)
 mode('hash');set('a',empty);ui.pin.value=pin
 let started
 const ready=new Promise(r=>{started=r})
 crypto.subtle={digest:()=>new Promise(r=>{release=r;started()})}
 const stale=go()
 await ready
 ui.pin.oninput();release(new ArrayBuffer(32));await stale
 ui.reveal.onclick();verdict('')
 win.onpagehide()
 assert(!ui.pin.value&&!ui.a.files.length&&ui.warning.hidden)
 assert(!/innerHTML|fetch\(|clipboard|localStorage|XMLHttpRequest|sendBeacon|\.name\b|\.text\(/.test(html))
 console.log(count,'verdict checks passed',Math.round(performance.now()-start),'ms')
}
trial().catch(()=>{console.error('FAIL');process.exitCode=1})
