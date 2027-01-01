const read=p=>require('fs').readFileSync(p,'utf8')
const assert=require('assert/strict')
const html=read('guides/R-193.html')
const prompt=html.match(/<textarea id="q"[^>]*>([^<]+)</)[1]
assert.equal(prompt,read('guides/R-192.md').split('```text\n')[1].split('\n```')[0])
assert.equal(require('crypto').createHash('sha256').update(prompt).digest('hex'),
'f299822f0f56e7d655b8b0ccd6c3493f7fe81e3585dae8080a15dbc2dd1b5888')
assert(html.includes("default-src 'none'"))
assert(!/innerHTML|fetch|readText|storage|cookie|src=|href=|<form|XMLHttpRequest|sendBeacon|WebSocket/i.test(html))
const ui={q:{value:prompt,focus(){},select(){this.selected++},selected:0},
  draft:{},copy:{},clear:{},msg:{}}
const nav={}
require('vm').runInNewContext(html.split('<script>')[1].split('</script>')[0],
  {navigator:nav,document:{getElementById:id=>ui[id]}})
async function check(){
  const {q,draft,copy,clear,msg}=ui
  let captured
  nav.clipboard={writeText:t=>{captured=t}}
  await copy.onclick()
  assert.equal(captured,prompt)
  assert.match(msg.textContent,/Copied/)
  for(const api of [undefined,{writeText:async()=>{throw Error()}}]){
    nav.clipboard=api
    const before=q.selected
    await copy.onclick()
    assert.equal(q.selected,before+1)
    assert.match(msg.textContent,/failed/)
  }
  for(const text of ['weather','share credentials','<script>','I decline','']){
    draft.value=text
    assert(!draft.oninput && !draft.onchange)
    nav.clipboard={writeText:()=>Promise.resolve()}
    const pending=copy.onclick()
    clear.onclick()
    await pending
    assert.equal(draft.value,'')
    assert.match(msg.textContent,/cleared/)
    assert.equal(copy.disabled,false)
  }
}
async function run(){
  const start=process.hrtime.bigint()
  for(let i=0;i<1000;i++) await check()
  console.log('1000 mock cycles ns',String(process.hrtime.bigint()-start))
}
run().catch(e=>{console.error(e);process.exitCode=1})
