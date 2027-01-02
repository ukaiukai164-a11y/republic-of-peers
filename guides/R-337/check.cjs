const c=require('node:crypto'),a=require('node:assert/strict'),vm=require('node:vm')
const html=require('node:fs').readFileSync(__dirname+'/index.html','utf8')
const ui={},window={}
const ctx=vm.createContext({window,document:{getElementById:id=>ui[id]??={value:'',files:[]}},crypto:c.webcrypto,TextEncoder,TextDecoder})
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
function setup({draft=b,ptr=r,key=pub(k),sig=sign(draft),second=sign(ptr),pin=sha(draft)}={}){
 Object.assign(ui.file,{files:[file(draft)]})
 ui.ptr.files=ptr?[file(ptr)]:[]
 for(const [id,v] of Object.entries({key,sig,second,pin}))ui[id].value=v
}
;(async()=>{
 for(const [arg,end] of [[{},'signatures match'],[{ptr:'',second:''},'UNKNOWN']]){
  setup(arg);await ui.verify.onclick();a(ui.status.textContent.endsWith(end))
 }
 const bad=[{key:pub(other)},{sig:sign(r)},{second:sign(r,other)},{sig:'00'},{pin:'0'.repeat(64)},{pin:sha(b).slice(1)},
 {ptr:''},{second:''},{ptr:r.trim()},{ptr:line({...pointer,target:'elsewhere'})},{ptr:line({...pointer,revoke_sha256:sha('wrong')})},
 {ptr:line({...pointer,extra:true})},{draft:b.trim()},{draft:line({...d,snapshot:{}})},{draft:line({...d,type:'other'})},
 {draft:line({...d,text:'  '})},{draft:line({...d,text:'あ'.repeat(300)})},{draft:'x'.repeat(2049)},{ptr:'x'.repeat(257)},
 {draft:line({...d,text:'changed'}),sig:sign(b)},{draft:line({...d,text:'changed'})}]
 for(const arg of bad){setup(arg);await ui.verify.onclick();a.equal(ui.status.textContent,'保留 / HOLD')}
 for(const stop of [ui.pin.oninput,ui.ptr.onchange,ui.clear.onclick,window.onpagehide]){
  setup();const pending=ui.verify.onclick();stop();await pending;a.equal(ui.status.textContent,'')
 }
 a.equal(ui.key.value,'')
 console.log('Pair + unknown, holds',bad.length,'stale 4')
})().catch(()=>{console.error('Check failed');process.exitCode=1})
