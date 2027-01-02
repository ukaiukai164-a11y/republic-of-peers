// Run only a trusted local edition. The VM simulates a DOM, not a security boundary.
const fs=require('node:fs'), vm=require('node:vm'), assert=require('node:assert/strict')
const {webcrypto,createHash}=require('node:crypto')
const html=fs.readFileSync(__dirname+'/index.html','utf8')
const raw=fs.readFileSync(__dirname+'/../R-278/snapshot.json')
const pin='72fdc74ce157d1cd0ce2888c78419eab045aa4d4503b150f29e7b4b733b2d453'
const digest=b=>createHash('sha256').update(b).digest('hex')
assert.equal(digest(raw),pin)
assert(html.includes("default-src 'none'"))
assert(!/innerHTML|localStorage|fetch\(|XMLHttpRequest|\.name\b/.test(html))
const ui={}
const ctx={window:{},crypto:webcrypto,TextEncoder,TextDecoder,
  document:{getElementById:id=>ui[id]??={}}}
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],ctx)
const file=b=>({size:b.length,arrayBuffer:async()=>Uint8Array.from(b).buffer})
function start(f=file(raw),p=pin){
  ui.pin.value=p
  ui.file.files=f?[f]:[]
  ui.file.onchange()
  return ui.verify.onclick()
}
function blank(){
  assert(ui.view.disabled && ui.out.hidden)
  assert.equal(ui.out.textContent,'')
  assert(!ui.status.textContent.includes('INJECT'))
}
async function run(){
  await start()
  const states=JSON.parse(ui.out.textContent)
  assert.equal(Object.keys(states).length,277)
  assert.equal(Object.values(states).filter(x=>x==='done').length,274)
  assert.deepEqual(Object.keys(states).filter(k=>states[k]==='hold').sort(),['R-226','R-230','R-235'])
  assert.match(ui.status.textContent,/stale preview/)
  const sources=JSON.parse(raw).sources
  for(const [key,s] of Object.entries(sources)){
    ui.view.value=key
    ui.view.onchange()
    assert.equal(digest(ui.out.textContent),s.sha256)
  }
  ui.view.value='__proto__'
  ui.view.onchange()
  assert(ui.out.hidden)
  ui.pin.oninput()
  blank()
  const attack=Buffer.from(raw)
  attack.write('<img onerror=INJECT>')
  const changed=Buffer.from(raw)
  changed[10]^=1
  let reads=0
  const bad=[[null],[file(raw),''],[file(raw),'0'.repeat(64)],[file(attack)],
    [file(changed)],[file(changed),digest(changed)],[file(raw.subarray(1))],
    [{size:490584,arrayBuffer(){reads++}}],
    [{size:raw.length,arrayBuffer(){throw Error('INJECT')}}]]
  for(const args of bad){
    await start(...args)
    blank()
    assert.match(ui.status.textContent,/Cannot verify/)
  }
  assert.equal(reads,0)
  const first=start()
  ui.clear.onclick()
  await first
  blank()
  const second=start()
  await start(null)
  await second
  blank()
  await start()
  assert(!ui.out.hidden)
  ctx.window.onpagehide()
  blank()
  console.log('277 states, 7 texts, 9 refusals, selection, invalidation, clear, reselection and exit passed')
}
run().catch(()=>{console.error('Reader check failed');process.exitCode=1})
