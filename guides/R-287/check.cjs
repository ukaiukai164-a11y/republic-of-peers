'use strict'
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const read=name=>fs.readFileSync(__dirname+'/'+name)
const html=read('index.html').toString()
const ui=Object.fromEntries([...html.matchAll(/ id="(\w+)"/g)].map(m=>[m[1],{}]))
const win={}
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],{
 window:win,document:{getElementById:id=>ui[id]},crypto:require('node:crypto').webcrypto,TextDecoder
})
const a=read('../R-220.md'),b=read('../R-253.txt')
const choose=i=>{ui.choice.value=i;ui.choice.onchange()}
function load(bytes,reader){
 ui.file.files=bytes?[{size:bytes.length,arrayBuffer:reader||(()=>bytes)}]:[]
 return ui.file.onchange()
}
function blank(){
 assert.equal(ui.panel.hidden,true)
 assert.equal(ui.excerpt.textContent,'')
 for(let i=0;i<4;i++)assert.equal(ui['n'+i].value,'')
}
async function test(){
 blank()
 for(const [i,data] of [a,b].entries()){
  choose(String(i))
  await load(data)
  const lines=data.toString().split('\n')
  const expected=i?[...lines.slice(30,33),'',...lines.slice(47,49)]:lines.slice(19,33)
  assert.equal(ui.panel.hidden,false)
  for(let j=0;j<4;j++)ui['n'+j].value='fictional only'
  assert.equal(ui.excerpt.textContent,expected.join('\n'))
  choose(String(1-i))
  blank()
 }
 choose('0')
 let reads=0
 for(const bad of [undefined,b,Buffer.alloc(30000),a.subarray(1)]){
  await load(bad,()=>{reads++;return bad})
  blank()
 }
 assert.equal(reads,0)
 const altered=Buffer.from(a)
 altered.write('<script>')
 await load(altered)
 blank()
 await load(a,()=>{throw Error('fictional only')})
 assert(!ui.status.textContent.includes('fictional'))
 blank()
 let release
 const slow=()=>load(a,()=>new Promise(resolve=>{release=resolve}))
 const old=slow()
 choose('1')
 await load(b)
 const saved=ui.excerpt.textContent
 release(a)
 await old
 assert(saved && ui.excerpt.textContent===saved)
 choose('0')
 const pending=slow()
 ui.clear.onclick()
 release(a)
 await pending
 blank()
 assert(ui.pick.disabled)
 choose('0')
 await load(a)
 ui.n0.value='fictional'
 win.onpagehide()
 blank()
 assert(!/innerHTML|fetch\(|clipboard|localStorage|XMLHttpRequest|sendBeacon/.test(html))
 console.log('PASS two exact prompts, isolation, reset, four pre-read refusals, alteration, read error, two races, exit and static checks')
}
test().catch(()=>{console.error('FAIL worksheet');process.exitCode=1})
