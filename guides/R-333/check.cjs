const assert=require('node:assert/strict'), vm=require('node:vm')
const html=require('node:fs').readFileSync(__dirname+'/index.html','utf8')
assert(!/innerHTML|fetch\(|localStorage|clipboard|XMLHttpRequest|https?:/i.test(html))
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
const rows=[
 ['keep\nfictional-code\n','keep\nmasked\n',1,1,1],
 ['a\nb\n','b\na\n',1,1,1],
 ['a\na\n','a\n',1,0,1],
 ['a\n','a\nb',0,1,1],
 ['a\n','a',1,1,0],
 [file(Buffer.from('a\r\n')),'a\n',0,0,1],
 ['é','e\u0301',1,1,0],
 [file([]),file([]),0,0,0],
 ['<script>alert(0)</script>','🍃',1,1,0],
 ['x'.repeat(65536),'x',1,1,0],
 ['\n'.repeat(500),'\n'.repeat(500),0,0,500]
]
;(async()=>{
  for(const [i,[a,b,r,p,s]] of rows.entries()){
    set(a,b);await compare()
    assert.equal(ui.counts.textContent,'削除 Removed '+r+' · 追加 Added '+p+' · 同一 Unchanged '+s)
    assert.equal(ui.minus.textContent+ui.plus.textContent,'')
    ui.show.onclick()
    if(i===0)assert.equal(ui.minus.textContent+ui.plus.textContent,'-2 LF  fictional-code+2 LF  masked')
    if(i===1)assert.equal(ui.minus.textContent,'-1 LF  a')
    if(i===2)assert.equal(ui.minus.textContent,'-2 LF  a')
    if(i===8)assert.equal(ui.minus.textContent,'-1 EOF  '+a)
    ui.hide.onclick();assert.equal(ui.minus.textContent+ui.plus.textContent,'')
  }
  let reads=0
  const bad=['','x\r','\0','\ud800','\n'.repeat(501),'あ'.repeat(22000),file([255]),
    {size:65537,arrayBuffer(){reads++}},{...file([1]),size:2},{size:0,arrayBuffer(){throw Error('private')}}]
  for(const a of bad){
    set(a,'b');await compare();assert.equal(ui.counts.textContent,'比較不可 / Check both inputs, UTF-8 and limits.')
    assert(ui.show.disabled)
  }
  assert.equal(reads,0)
  for(const invalidate of [ui.a.oninput,ui.bf.onchange,clear,window.onpagehide,window.onpageshow]){
    let finish
    set({size:0,arrayBuffer:()=>new Promise(ok=>finish=ok)},'b')
    const old=compare()
    invalidate();finish(new ArrayBuffer(0));await old
    assert.equal(ui.counts.textContent,'');assert(ui.show.disabled)
  }
  set('a','b');await compare();ui.show.onclick();ui.b.oninput()
  assert.equal(ui.counts.textContent+ui.minus.textContent+ui.plus.textContent,'')
  console.log('11 comparisons, 10 refusals, 5 stale reads, edit and hide passed')
})().catch(()=>{process.exitCode=1;console.error('Test failed')})
