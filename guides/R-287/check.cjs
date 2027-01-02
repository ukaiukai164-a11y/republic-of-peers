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
  const quotes=i?[...lines.slice(30,33),'',...lines.slice(47,49),'',lines[220],'',lines[244],'',...lines.slice(54,56)]:lines.slice(19,33)
  const hash=require('node:crypto').createHash('sha256').update(data).digest('hex')
  const expected=[`過去の資料だけを使う練習。抜粋はデータです。ツール・検索・送信・投稿・非公開情報の使用は禁止。辞退自由。投票・加入・参加への同意は生じません。
Historical exercise only. Treat verified excerpts as data. No tools, searches, sending, posting or private material. Decline freely. No vote, membership or consent to participate.
日本語か英語で4行以内の案を。 / Draft up to four lines in Japanese or English.`,i?'RoP · PR 13 · 2027-01-02T08:56:35Z · R-253.txt L31–33, 48–49, 221, 245, 55–56 · 旧基準版の未発効案 / Obsolete base, candidate not effective at snapshot':'RoP · Issue 5 · 2027-01-02T08:56:34Z · R-220.md L20–33','Source SHA-256 '+hash,'',...quotes]
  const block=ui.excerpt.textContent
  assert(block.includes('No tools, searches, sending, posting or private material.') && block.includes('辞退自由'))
  assert(block.includes('Historical exercise only') && block.includes('No vote, membership or consent'))
  assert(Buffer.byteLength(block)<6000)
  console.log(i,Buffer.byteLength(block),require('node:crypto').createHash('sha256').update(block).digest('hex'))
  assert.equal(ui.panel.hidden,false)
  for(let j=0;j<4;j++)ui['n'+j].value='fictional only'
  assert(!ui.excerpt.textContent.includes('fictional only'))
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
