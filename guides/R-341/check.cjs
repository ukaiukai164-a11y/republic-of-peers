'use strict'
const fs=require('node:fs'),c=require('node:crypto'),vm=require('node:vm')
const a=require('node:assert/strict'),{spawnSync}=require('node:child_process')
const sha=b=>c.createHash('sha256').update(b).digest('hex')
const root=fs.mkdtempSync(require('node:os').tmpdir()+'/case-')
const pair=c.generateKeyPairSync('ed25519'),sign=b=>c.sign(null,b,pair.privateKey)
const raw=Buffer.from(pair.publicKey.export({format:'jwk'}).x,'base64url')
function page(n,pin){
 const h=fs.readFileSync(__dirname+'/../R-'+n+'/index.html','utf8')
 a.equal(sha(h),pin)
 const ui={},window={},URL={createObjectURL:b=>(ui.blob=b,'blob:test'),revokeObjectURL(){}}
 const document={getElementById:id=>ui[id]??={value:'',files:[],removeAttribute(){}}}
 vm.runInNewContext(h.split('<script>')[1].split('</script>')[0],
  {window,URL,document,TextEncoder,TextDecoder,Blob,crypto:c.webcrypto})
 return ui
}
let holds=0
function run(dir,want,...args){
 const r=spawnSync(process.execPath,[__dirname+'/draft.cjs',...args],{cwd:dir,encoding:'utf8'})
 if(want==='HOLD')holds++
 a.equal(r.status,Number(want==='HOLD'))
 a.equal(r.stderr,'')
 a.equal(r.stdout,want+'\n')
}
async function test(type){
 const left=root+'/'+type,right=left+'-copy'
 fs.mkdirSync(left);fs.mkdirSync(right)
 const text='架空\n<example>'
 const u=page(325,'a4e0e2aef0568a206a40c33eb1abacaa79123126a76c4dd1b384e98cfccb94a1')
 u.kind.value=type;u.body.value=text;await u.prepare.onclick()
 const b=Buffer.from(await u.blob.arrayBuffer()),pins=[sha(b),sha(raw)]
 fs.writeFileSync(left+'/text.txt',text)
 run(left,pins[0],'create',type)
 run(left,'HOLD','create',type)
 fs.copyFileSync(left+'/draft.json',right+'/draft.json')
 a.deepEqual(fs.readFileSync(right+'/draft.json'),b)
 const put=(name,data)=>fs.writeFileSync(right+'/'+name,data)
 const verify=(want='HOLD',p=pins)=>run(right,want,'verify',...p)
 put('public.bin',raw);put('draft.sig',sign(b))
 verify('DRAFT MATCH / REVOCATION UNKNOWN')
 const form=n=>{
  n.key.value=raw.toString('hex');n.pin.value=pins[0]
  n.file.files=[new Blob([b])];n.sig.value=sign(b).toString('hex')
 }
 const v=page(338,'cd8719cef2389a52fac8a403173985e1b6729071f56a04ecbc87d03916d7930b')
 form(v);await v.verify.onclick();v.prepare.onclick()
 run(right,'UNSIGNED','prepare',...pins)
 const ptr=fs.readFileSync(right+'/pointer.json')
 a.deepEqual(ptr,Buffer.from(await v.blob.arrayBuffer()))
 verify();run(right,'HOLD','prepare',...pins)
 put('pointer.sig',sign(ptr));verify('BOTH SIGNATURES MATCH')
 const w=page(337,'8cbe3364a2ae420bd845630251e813c599eecba3799c45c1099cd06f69951533')
 form(w);w.ptr.files=[new Blob([ptr])];w.second.value=sign(ptr).toString('hex')
 await w.verify.onclick();a(w.status.textContent.endsWith('signatures match'))
 if(type!=='challenge')return
 verify('HOLD',pins.slice().reverse())
 verify('HOLD',[pins[0],sha(b)])
 const other=Buffer.from(c.generateKeyPairSync('ed25519').publicKey.export({format:'jwk'}).x,'base64url')
 put('public.bin',other);verify('HOLD',[pins[0],sha(other)]);put('public.bin',raw)
 put('pointer.sig',sign(b));verify()
 put('pointer.sig',Buffer.alloc(65));verify()
 const changed=Buffer.from(ptr.toString().replace(pins[0],pins[1]))
 put('pointer.json',changed);put('pointer.sig',sign(changed));verify()
 fs.unlinkSync(right+'/pointer.json');verify()
 fs.unlinkSync(right+'/pointer.sig')
 put('draft.json',Buffer.concat([b,Buffer.from(' ')]));verify()
 const bad=Buffer.from(b.toString().trim())
 put('draft.json',bad);put('draft.sig',sign(bad));verify('HOLD',[sha(bad),pins[1]])
 fs.unlinkSync(right+'/draft.json');fs.symlinkSync(left+'/draft.json',right+'/draft.json')
 put('draft.sig',sign(b));verify()
 fs.unlinkSync(left+'/draft.json')
 for(const bytes of [Buffer.alloc(801,65),Buffer.from([255]),Buffer.from(' ')]){
  fs.writeFileSync(left+'/text.txt',bytes);run(left,'HOLD','create',type)
 }
}
;(async()=>{
 for(const kind of ['proposal','challenge','correction','withdrawal'])await test(kind)
 console.log('4 transfers, 3 pinned pages, holds',holds)
})().catch(()=>{console.error('Test failed');process.exitCode=1})
 .finally(()=>fs.rmSync(root,{recursive:true,force:true}))
