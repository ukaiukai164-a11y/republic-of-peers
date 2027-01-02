const assert=require('node:assert/strict'), vm=require('node:vm')
const html=require('node:fs').readFileSync(__dirname+'/index.html','utf8')
assert(!/innerHTML|fetch\(|localStorage|navigator|XMLHttpRequest|https?:/i.test(html))
const ui={}, window={}
for(const [,id] of html.matchAll(/ id="(\w+)"/g)){
  ui[id]={files:[],textContent:'',set value(v){this.v=v;if(!v)this.files=[]},get value(){return this.v||''}}
}
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],
  {document:{getElementById:id=>ui[id]},window,ArrayBuffer,TextDecoder,TextEncoder})
const scan=ui.scan.onclick, clear=ui.clear.onclick
const result=()=>ui.counts.textContent
function file(bytes){
  const b=Uint8Array.from(bytes).buffer
  return {name:'fictional-hidden.txt',size:b.byteLength,arrayBuffer:async()=>b}
}
function set(text,terms){
  clear()
  ui.terms.value=terms
  if(typeof text==='string')ui.draft.value=text
  else ui.file.files=[text]
}
const wide='あ'.repeat(42)+'ab'
const good=[
 ['aaaa','aa\na\naaa',[3,4,2]],
 ['Foxtrot foxtrot','Fox\nfox\nFOX',[1,1,0]],
 ['é e\u0301 é','é\ne\u0301',[2,1]],
 ['旅🍏旅🍏','旅🍏\n🍏旅',[2,1]],
 ['<img onerror=fictional>.*','.*\n<img\n  x',[1,1,0]],
 ['red red','red\nred\n red',[2,2,1]],
 [file(Buffer.from('猫\r\n猫')),'猫',[2]],
 ['x'.repeat(65536),'x',[65536]],
 [wide,Array(12).fill(wide).join('\n'),Array(12).fill(1)],
 [file(Buffer.alloc(65536,97)),'aa',[65535]]
]
let reads=0
const bad=[
 ...['',' ','x\n','\nx','a\n\nb','\ud800','a\0','a\rb','a\u2028b','あ'.repeat(43),Array(13).fill('x').join('\n')].map(t=>['abc',t]),
 ...['',' ','\udc00','\0','x'.repeat(65537),'あ'.repeat(22000),file([]),file([255]),
   {size:65537,arrayBuffer(){reads++}},{...file([65]),size:2},
   {size:1,arrayBuffer(){throw Error('fictional-private')}}].map(t=>[t,'x'])
]
;(async()=>{
  for(const [text,terms,counts] of good){
    set(text,terms);assert.equal(result(),'');await scan()
    assert.equal(result(),counts.map((n,i)=>(i+1)+' → '+n).join('\n'))
    ui.terms.oninput();assert.equal(result(),'')
  }
  for(const pair of bad){
    set(...pair);await scan()
    assert.equal(result(),'確認不可 / Check draft, terms, UTF-8 and limits.')
  }
  assert.equal(reads,0)
  for(const change of [ui.draft.oninput,ui.terms.oninput,ui.file.onchange,clear,window.onpagehide,window.onpageshow]){
    let finish
    set({size:1,arrayBuffer:()=>new Promise(ok=>finish=ok)},'x')
    const old=scan(); change(); finish(Uint8Array.of(120).buffer);await old
    assert.equal(result(),'')
  }
  let fail
  set({size:1,arrayBuffer:()=>new Promise((_,reject)=>fail=reject)},'x')
  const pending=scan()
  set('xx','x');await scan();fail(Error('hidden'));await pending
  assert.equal(result(),'1 → 2')
  window.onpagehide()
  assert.equal(result()+ui.terms.value+ui.draft.value,'')
  assert.equal(ui.file.files.length,0)
  console.log(good.length,'scans',bad.length,'refusals, 7 races, edit and clear passed')
})().catch(()=>{process.exitCode=1;console.error('Synthetic check failed')})
