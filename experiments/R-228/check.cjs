// Run from a complete, trusted local checkout with Node 24.
const assert=require('node:assert/strict')
const fs=require('node:fs'),vm=require('node:vm')
const html=fs.readFileSync(__dirname+'/index.html','utf8')
const src=html.split('<script>')[1].split('</script>')[0]
const nodes={},rendered=[]
assert(html.includes("default-src 'none'") && html.includes("form-action 'none'"))
assert(!/(?:src|href|action|poster)\s*=|url\s*\(|@import|<form|<iframe|<object/i.test(html))
assert(!/fetch|XMLHttpRequest|WebSocket|EventSource|Beacon|clipboard|Storage|indexedDB|cookie|console|innerHTML|outerHTML|eval\(|location|window.open|\.name\b|postMessage|import\(/i.test(src))
const document={createElement:()=>({append(...items){rendered.push(...items)},select(){},click(){}}),
 getElementById:id=>nodes[id]??=document.createElement()}
const ctx={document,TextEncoder,crypto:require('node:crypto').webcrypto}
vm.runInNewContext(src+'\nglobalThis.app={inspect,reset,pins}',ctx)
const {inspect,reset,pins}=ctx.app
const logs=pins.map(p=>{
 assert.match(p.commit,/^[0-9a-f]{40}$/)
 return require('node:child_process').execFileSync('git',['--no-replace-objects','show',p.commit+':work/events.jsonl'],{cwd:__dirname})
})
const hash=b=>require('node:crypto').createHash('sha256').update(b).digest('hex')
const witness=fs.readFileSync(__dirname+'/../R-227/witness.json')
assert.equal(hash(witness),'1a0c046a8c28f42a480abc86a4151732f621048baae571aa7c637cde0bc714c2')
const records=JSON.parse(witness)
assert.equal(pins.length,5)
assert.equal(pins[0].commit,records[0].parent)
logs.forEach((buf,i)=>{
 assert.equal(hash(buf),pins[i].sha256)
 assert.equal(buf.toString().split('\n').length-1,490+i)
 assert.equal(pins[i].count,490+i)
 if(!i)return
 const r=records[i-1]
 assert.equal(r.commit,pins[i].commit)
 assert.equal(r.sha256,pins[i].sha256)
 assert.equal(r.parent,pins[i-1].commit)
 assert.equal(pins[i].line,JSON.stringify(r.row)+'\n')
 assert(buf.equals(Buffer.concat([logs[i-1],Buffer.from(pins[i].line)])))
})
const file=b=>({size:b.length,arrayBuffer:async()=>b,name:'PRIVATE'})
const files=logs.map(file)
async function run(){
 const t=performance.now()
 await inspect([...files].reverse())
 assert.equal(nodes.make.disabled,false)
 assert.equal(nodes.output.value,'')
 nodes.make.onclick()
 assert.match(nodes.output.value,/No identity/)
 assert(!nodes.output.value.includes('PRIVATE'))
 console.log('Five genuine copies, mocked DOM ms',performance.now()-t)
 const altered=Buffer.from(logs[1]);altered[0]^=1
 for(const choice of [[],files.slice(1),[...files.slice(1),files[1]],
   [file(altered),...files.slice(1)],[file(logs[0].subarray(1)),...files.slice(1)],
   [...files,files[0]],[{size:102401}]]){
  await inspect(choice)
  nodes.make.onclick()
  assert(nodes.make.disabled && nodes.output.hidden && nodes.output.value==='')
 }
 const pending=inspect(files)
 reset()
 await pending
 assert(nodes.make.disabled && nodes.state.textContent.includes('Not checked'))
 const safeSummary=()=>{
  assert.equal(nodes.output.value,'R-228 v2 | Five supplied copies. Independent custody unverified. R-227 witness | 490-494 | 5 SHA256 and counts matched, 4 exact appends. Row 492 release differs from hypothetical save reconstructed from report R-226. Row 494 hold. Local comparison only. No authorship or authority. No identity, consent, receipt or vote established.')
 }
 await inspect(files)
 assert(nodes.output.hidden)
 nodes.make.onclick()
 safeSummary()
 const secret=Buffer.from('FALSE ASSENT <img> SENSITIVE')
 const wrong=require('node:child_process').execFileSync('git',['--no-replace-objects','show','bb6e9d3b6d4f18877b49b528347e1c0e7e5a8f03:work/events.jsonl'],{cwd:__dirname})
 for(const data of [secret,wrong]){
  await inspect([file(data),...files.slice(1)])
  assert(nodes.state.textContent.includes('Mismatch'))
  assert(nodes.make.disabled && !nodes.output.value)
  const visible=JSON.stringify([nodes,rendered])
  for(const x of ['PRIVATE','SENSITIVE','FALSE ASSENT',hash(data)])assert(!visible.includes(x))
 }
 await inspect(files.slice(1))
 assert(nodes.state.textContent.includes('Incomplete'))
 assert(rendered.some(x=>x.textContent.includes('append unknown')))
 await inspect([{size:8,arrayBuffer:async()=>{throw Error('PRIVATE')}}])
 assert(nodes.state.textContent.includes('Unavailable') && !nodes.state.textContent.includes('PRIVATE'))
 const late=inspect(files)
 nodes.clear.onclick()
 await late
 assert(nodes.state.textContent.includes('Cleared') && nodes.make.disabled)
 const stale=inspect(files)
 await inspect([])
 await stale
 assert(nodes.make.disabled && nodes.state.textContent.includes('Missing'))
 await inspect(files)
 nodes.make.onclick()
 safeSummary()
 const original=ctx.crypto
 let finish
 ctx.crypto={subtle:{digest:()=>new Promise(resolve=>{finish=resolve})}}
 const waiting=inspect(files)
 await Promise.resolve()
 await new Promise(resolve=>setImmediate(resolve))
 nodes.clear.onclick()
 finish(new Uint8Array(32))
 await waiting
 assert(nodes.make.disabled && nodes.output.hidden && nodes.state.textContent.includes('Cleared'))
 ctx.crypto=original
 const saved=pins[2].line
 pins[2].line='invented assent'
 await inspect(files)
 assert(nodes.make.disabled && rendered.some(x=>x.textContent.includes('Append mismatch')))
 pins[2].line=saved
 console.log('Public byte pins, static checks, failed read, wrong version, privacy, repeated choice, stale work and false append passed')
 const start=performance.now()
 nodes.single.files=[files[4]]
 await nodes.single.onchange()
 assert(!nodes.make.disabled && nodes.output.hidden && !nodes.output.value)
 nodes.make.onclick()
 const oneSummary=nodes.output.value
 assert(oneSummary.includes('One retained copy, 490-493 reconstructed. No evidence of separate custody.'))
 assert(oneSummary.includes('No authorship or authority.') && !oneSummary.includes('PRIVATE'))
 assert.equal(rendered.filter(x=>x.textContent.includes('Reconstructed match')).length,4)
 console.log('One genuine copy, mocked DOM ms',performance.now()-start)
 for(const choice of [[],files,[files[3]],[file(logs[4].subarray(0,-1))],[file(secret)]]){
  await inspect(choice,true)
  nodes.make.onclick()
  assert(nodes.make.disabled && nodes.output.hidden && !nodes.output.value)
 }
 await inspect([files[4]])
 assert(nodes.make.disabled)
 const previous=pins[1].sha256
 pins[1].sha256='0'.repeat(64)
 await inspect([files[4]],true)
 assert(nodes.make.disabled && nodes.state.textContent.includes('Prefix mismatch'))
 pins[1].sha256=previous
 const pendingOne=inspect([files[4]],true)
 nodes.clear.onclick()
 await pendingOne
 assert(nodes.make.disabled && !nodes.output.value)
 const switching=inspect([files[4]],true)
 await inspect(files)
 await switching
 nodes.make.onclick()
 safeSummary()
 ctx.crypto=undefined
 await inspect([files[4]],true)
 assert(nodes.make.disabled && nodes.state.textContent.includes('Unavailable') && !nodes.output.value)
 console.log('One-copy failures, prefix pin, skip, modes and unavailable crypto passed')
 await inspect(files)
 assert(nodes.make.disabled && nodes.state.textContent.includes('Unavailable'))
 console.log('7 invalid selections, reset and missing crypto passed')
}
run().catch(()=>{console.error('FAIL');process.exitCode=1})
