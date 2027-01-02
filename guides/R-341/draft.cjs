'use strict'
const fs=require('node:fs'), c=require('node:crypto')
const {O_RDONLY,O_NOFOLLOW,O_NONBLOCK}=fs.constants
const sha=b=>c.createHash('sha256').update(b).digest('hex')
const decode=b=>new TextDecoder('utf8',{fatal:true,ignoreBOM:true}).decode(b)
const check=x=>{if(!x)throw Error()}
const enc=new TextEncoder()
const snapshot={"target":"https://github.com/ukaiukai164-a11y/republic-of-peers/issues/5","id":7427413105,"observed_utc":"2027-01-02T08:56:34Z","title_sha256":"c44292c405ddb6a2542f18cb469ec11b19313e49e88a4563fd5834e0be763c6c","body_sha256":"85887cf9b8f55903f323a2686c846f742d9e14ee97190c17a5c5a9bf61fddbeb"}
function draft(type,text){
 if(!['proposal','challenge','correction','withdrawal'].includes(type)||
    typeof text!=='string'||!text.trim()||enc.encode(text).length>800||
    /\p{C}/u.test(text.replaceAll('\n','')))throw Error()
 const bytes=enc.encode(JSON.stringify({version:1,snapshot,type,text})+'\n')
 if(bytes.length>2048)throw Error()
 return bytes
}

function read(name,max,optional=false){
 const st=fs.lstatSync(name,{throwIfNoEntry:false})
 if(!st&&optional)return null
 check(st.isFile()&&st.nlink===1&&st.size>0&&st.size<=max)
 const fd=fs.openSync(name,O_RDONLY|O_NOFOLLOW|O_NONBLOCK)
 try{
  const now=fs.fstatSync(fd)
  check(now.isFile()&&now.dev===st.dev&&now.ino===st.ino&&now.size===st.size)
  const b=Buffer.alloc(max+1)
  check(fs.readSync(fd,b,0,b.length,0)===st.size)
  check(fs.fstatSync(fd).ctimeMs===st.ctimeMs)
  return b.subarray(0,st.size)
 }finally{fs.closeSync(fd)}
}
function save(name,b){
 fs.writeFileSync(name,b,{flag:'wx',mode:0o600})
 check(read(name,b.length).equals(b))
}
function main(action,arg,keyPin){
 check(process.platform==='linux')
 if(action==='create'){
  check(process.argv.length===4)
  const b=draft(arg,decode(read('text.txt',800)))
  save('draft.json',b)
  return sha(b)
 }
 check(process.argv.length===5&&['verify','prepare'].includes(action))
 const b=read('draft.json',2048),raw=read('public.bin',32)
 check(raw.length===32&&sha(b)===arg&&sha(raw)===keyPin)
 const {type,text}=JSON.parse(decode(b))
 check(b.equals(draft(type,text)))
 const key=c.createPublicKey({format:'jwk',key:{kty:'OKP',crv:'Ed25519',x:raw.toString('base64url')}})
 function verify(bytes,sig){
  check(sig.length===64&&c.verify(null,bytes,key,sig))
 }
 verify(b,read('draft.sig',64))
 const expected=Buffer.from(JSON.stringify({version:1,target:snapshot.target,revoke_sha256:arg})+'\n')
 const ptr=read('pointer.json',256,true),sig=read('pointer.sig',64,true)
 if(action==='prepare'){
  check(!ptr&&!sig)
  save('pointer.json',expected)
  return 'UNSIGNED'
 }
 if(!ptr&&!sig)return 'DRAFT MATCH / REVOCATION UNKNOWN'
 check(ptr&&sig&&ptr.equals(expected))
 verify(ptr,sig)
 return 'BOTH SIGNATURES MATCH'
}
try{console.log(main(...process.argv.slice(2)))}
catch{console.log('HOLD');process.exitCode=1}
