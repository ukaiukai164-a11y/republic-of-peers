const c=require('node:crypto'),a=require('node:assert/strict'),vm=require('node:vm')
const html=require('node:fs').readFileSync(__dirname+'/index.html','utf8')
let blob,created=0,revoked=0
const URL={
 createObjectURL(b){blob=b;return 'blob:'+ ++created},
 revokeObjectURL(u){a.equal(u,'blob:'+created);revoked++;blob=null}
}
const ui={},window={}
const ctx=vm.createContext({window,URL,Blob,document:{getElementById:id=>ui[id]??={value:'',files:[],removeAttribute(k){delete this[k]}}},crypto:c.webcrypto,TextEncoder,TextDecoder})
vm.runInContext(html.split('<script>')[1].split('</script>')[0],ctx)
const pair=()=>c.generateKeyPairSync('ed25519'),k=pair(),other=pair()
const pub=p=>p.publicKey.export({type:'spki',format:'der'}).subarray(-32).toString('hex')
const sign=(b,p=k)=>c.sign(null,Buffer.from(b),p.privateKey).toString('hex')
const sha=b=>c.createHash('sha256').update(b).digest('hex')
const file=s=>({size:Buffer.byteLength(s),arrayBuffer:async()=>new TextEncoder().encode(s).buffer})
const snapshot=vm.runInContext('snapshot',ctx)
const d={version:1,snapshot,type:'challenge',text:'<synthetic> 架空'}
const line=x=>JSON.stringify(x)+'\n',b=line(d)
const pointer={version:1,target:snapshot.target,revoke_sha256:sha(b)},r=line(pointer)
function setup({draft=b,key=pub(k),sig=sign(draft),pin=sha(draft)}={}){
 ui.file.files=[file(draft)]
 for(const [id,v] of Object.entries({key,sig,pin}))ui[id].value=v
}
;(async()=>{
 a(html.includes('download="unsigned-pointer.json" hidden'))
 a(!html.includes('.click('))
 ui.prepare.onclick()
 a.equal(created,0)
 const stops=[ui.file.onchange,ui.key.oninput,ui.sig.oninput,ui.pin.oninput,ui.clear.onclick,window.onpagehide]
 for(const stop of stops){
  setup()
  const pending=ui.verify.onclick();stop();await pending
  a(ui.prepare.disabled && ui.save.hidden && !ui.status.textContent)
  setup();await ui.verify.onclick()
  a(!ui.prepare.disabled && ui.save.hidden && !blob)
  ui.prepare.onclick()
  a.equal(await blob.text(),r)
  a(!ui.save.hidden && ui.status.textContent.includes('Unsigned'))
  ui.save.onclick({preventDefault(){a.fail()}})
  stop()
  a(!blob && !ui.save.href && ui.save.hidden && ui.prepare.disabled)
 }
 a.equal(created,6);a.equal(revoked,6)
 const bad=[{key:pub(other)},{sig:sign(r)},{sig:'00'},{pin:sha(r)},{pin:'0'},
 {draft:b.trim()},{draft:line({...d,snapshot:{}})},{draft:line({...d,type:'other'})},
 {draft:line({...d,text:'  '})},{draft:'x'.repeat(2049)},{draft:'{'},{draft:line({...d,text:'changed'}),sig:sign(b)}]
 for(const arg of bad){
  setup(arg);await ui.verify.onclick()
  a.equal(ui.status.textContent,'保留 / HOLD')
  ui.prepare.onclick();a(ui.save.hidden && !blob)
 }
 a.equal(created,6)
 console.log('Exact pointer bytes',Buffer.byteLength(r),'manual links/revokes 6, stale 6, holds',bad.length)
})().catch(()=>{console.error('Check failed');process.exitCode=1})
