const assert=require('node:assert/strict'), vm=require('node:vm')
const html=require('node:fs').readFileSync(__dirname+'/index.html','utf8')
assert(!/innerHTML|fetch\(|localStorage|navigator|XMLHttpRequest|https?:/i.test(html))
const ui={}, window={}
for(const [,id] of html.matchAll(/ id="(\w+)"/g)){
  ui[id]={files:[],textContent:'',set value(v){this.v=v;if(!v)this.files=[]},get value(){return this.v||''}}
}
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],
  {document:{getElementById:id=>ui[id]},window,ArrayBuffer,TextDecoder,TextEncoder})
const clear=ui.clear.onclick, compare=ui.compare.onclick
function file(bytes){
  const buf=Uint8Array.from(bytes).buffer
  return {size:buf.byteLength,arrayBuffer:async()=>buf}
}
function set(a,b){
  clear()
  for(const [id,t] of [['a',a],['b',b]]){
    if(typeof t==='string')ui[id].value=t
    else ui[id+'f'].files=[t]
  }
}
const report=()=>ui.counts.textContent
function enable(x){ui[x].checked=true;ui[x].onchange()}
function terms(s){enable('useTerms');ui.terms.value=s}
const secret='<img src=x> secret@example.invalid'
;(async()=>{
  let reads=0
  const selected=file(Buffer.from('aaa\nnew'))
  const source={...selected,arrayBuffer(){reads++;return selected.arrayBuffer()}}
  set(secret+'\nnew',source);enable('useDiff');terms('secret\naa')
  await compare()
  assert.equal(reads,1)
  assert.match(report(),/Email  0.*Term 1 → 0\n語句 Term 2 → 2\n削除 Removed 1 · 追加 Added 1 · 同一 Unchanged 1/s)
  assert(!report().includes('secret')&&!report().includes('aaa'))
  assert.equal(ui.minus.textContent+ui.plus.textContent,'')
  ui.show.onclick()
  assert.equal(ui.minus.textContent,'-1 LF  '+secret)
  assert.equal(ui.plus.textContent,'+1 LF  aaa')
  ui.useTerms.checked=false;ui.useTerms.onchange()
  ui.show.onclick();assert.equal(report()+ui.minus.textContent+ui.plus.textContent,'')
  set('ignored',secret);await compare()
  assert.match(report(),/Email  1/);assert.equal(report().split('\n').length,4)
  assert(!report().includes('secret')&&ui.show.disabled)
  set('ignored','é');terms('e\u0301');await compare()
  assert.match(report(),/Term 1 → 0$/)
  set(file(Buffer.from('abc\r\n')),'abc\n');enable('useDiff');await compare()
  assert.match(report(),/Unchanged 1$/);assert(ui.show.disabled)
  set('','x'.repeat(65536));terms(Array(12).fill('x'.repeat(128)).join('\n'))
  await compare();assert.match(report(),/Term 12 → 65409$/)
  set('','a\n'.repeat(501));await compare();assert.match(report(),/Email  0/)
  const invalid=[
    ['a','a\n'.repeat(501)],['a\n'.repeat(501),'a'],['a',' '],['a',file([255])],
    ['a','x'.repeat(65537)],['a','x','a\n'],['a','x','あ'.repeat(43)],
    ['a','x',Array(13).fill('x').join('\n')],[file([255]),'x'],
    [{size:2,arrayBuffer(){throw Error('hidden')}},'x']
  ]
  for(const [a,b,t] of invalid){
    set(a,b);enable('useDiff');if(t)terms(t)
    await compare();assert.equal(report(),'確認不可 / Check inputs, encoding and limits.')
    assert(ui.show.disabled)
  }
  const actions=[ui.a.oninput,ui.b.oninput,ui.af.onchange,ui.bf.onchange,ui.terms.oninput,
    ui.useDiff.onchange,ui.useTerms.onchange,clear,window.onpagehide,window.onpageshow]
  for(const change of actions){
    let finish
    set({size:1,arrayBuffer:()=>new Promise(ok=>finish=ok)},'x')
    enable('useDiff');terms('x')
    const pending=compare();change();finish(Uint8Array.of(120).buffer);await pending
    assert.equal(report()+ui.minus.textContent+ui.plus.textContent,'')
  }
  let fail
  set('a',{size:1,arrayBuffer:()=>new Promise((_,reject)=>fail=reject)})
  const pending=compare();set('','hello');await compare()
  const fresh=report();fail(Error('hidden'));await pending;assert.equal(report(),fresh)
  clear();assert.equal(ui.a.value+ui.b.value+ui.terms.value+report(),'')
  console.log('6 combinations, single revised read, 10 refusals, 11 races, reveal and reset passed')
})().catch(e=>{console.error(e.stack);process.exitCode=1})
