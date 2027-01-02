'use strict'
const assert=require('node:assert/strict')
const html=require('node:fs').readFileSync(__dirname+'/index.html','utf8')
const ui={file:{files:[],set value(v){this.files=[]}},draft:{value:''},pick:{},scan:{},clear:{},out:{}}
const win={}
require('node:vm').runInNewContext(html.split('<script>')[1].split('</script>')[0],
 {document:{getElementById:id=>ui[id]},window:win,TextEncoder,TextDecoder,ArrayBuffer})
const scan=ui.scan.onclick
const edit=v=>{ui.draft.value=v;ui.draft.oninput()}
const select=(...v)=>{ui.file.files=v;ui.file.onchange()}
const file=b=>({name:'PRIVATE',size:b.length,arrayBuffer:async()=>Uint8Array.from(b).buffer})
const bad='確認不能 / Check input, encoding and size'
let n=0
function expect(v){
 const labels=['メール形式 / Email','URL利用者情報 / URL userinfo','秘密鍵ヘッダー / Key header','認証の目印 / Credential marker']
 assert.equal(ui.out.textContent,Array.isArray(v)?labels.map((s,i)=>s+'  '+v[i]).join('\n'):v)
 n++
}
async function main(){
 for(const [v,r] of [
  ['PRIVATE@example.invalid a+b@example.org',[2,0,0,0]],
  ['HTTPS://PRIVATE:x@localhost/path',[0,1,0,0]],
  ['-----BEGIN RSA PRIVATE KEY-----',[0,0,1,0]],
  ['api_key=demo password: example Bearer demo ghp_example github_pat_example access_token=x',[0,0,0,6]],
  ['https://user@example.invalid',[1,1,0,0]],
  ['非公開 <PRIVATE> a [at] b.invalid token=demo 😀',[0,0,0,0]],
  ['x'.repeat(65536),[0,0,0,0]],
  ['界'.repeat(21846),bad],['x'.repeat(65537),bad],['',bad],[' \n',bad],['\0',bad],['\ud800',bad]
 ]){edit(v);expect('');await scan();expect(r)}
 const good=file(Buffer.from('例 PRIVATE@example.org'))
 select(good);assert.equal(ui.draft.value,'');expect('選択済み / File selected')
 await scan();expect([1,0,0,0])
 let touched=false
 for(const files of [[file([255])],[file([])],[good,good],[{...good,size:1}],
  [{size:65537,arrayBuffer(){touched=true}}],[{size:1,arrayBuffer(){throw Error('PRIVATE')}}]]){
  select(...files);await scan();expect(bad)
 }
 assert(!touched)
 for(const change of [()=>edit('new'),ui.clear.onclick,win.onpagehide,win.onpageshow,()=>select(good)]){
  let release
  select({...good,arrayBuffer:()=>new Promise(r=>{release=r})})
  const pending=scan()
  change()
  if(ui.file.files.length)await scan()
  release(new ArrayBuffer(0));await pending
  expect(ui.file.files.length?[1,0,0,0]:'')
 }
 ui.clear.onclick();expect('')
 assert(!/fetch\(|innerHTML|\.name\b|localStorage|indexedDB|XMLHttpRequest|sendBeacon|navigator\.clipboard|console\./.test(html))
 console.log(n,'simulated output checks passed')
}
main().catch(()=>{console.error('FAIL');process.exitCode=1})
