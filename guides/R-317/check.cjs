'use strict'
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm')
const sha=b=>require('node:crypto').createHash('sha256').update(b).digest('hex')
const html=fs.readFileSync(__dirname+'/index.html','utf8')
const samples=[]
async function suite(id,start,pagePin,testPin){
 const read=name=>fs.readFileSync(__dirname+'/../R-'+id+'/'+name,'utf8')
 const page=read('index.html'),suite=read('check.cjs')
 assert.equal(sha(page),pagePin)
 assert.equal(sha(suite),testPin)
 const code=page.slice(page.indexOf(start),page.indexOf('let epoch='))
 assert(code.includes('function inspect(buf)') && html.includes(code))
 // Trusted pinned test code only. Supply the combined page instead of the original.
 const box={Buffer,console,__dirname,Uint8Array,ArrayBuffer,require:k=>k==='node:fs'?{readFileSync:()=>html}:require(k)}
 await vm.runInNewContext(suite.split('test().catch')[0]+'test()',box)
 samples.push(vm.runInNewContext('sample',box))
}
async function main(){
 await suite(300,'const table=','b6f2a66fe3610fcc6799a9c2c5c7ad281804996bd3330994039df001a1405d4b','eaab52bcc386cdbd6ad2b12f597366229ccba3fc1633126288de5bb84d7961af')
 await suite(301,'function need','398b9808e1293f3373f9d9800e4e28dcdb328ca5ac21378534dbfc6beb7c2c64','ea568320c80dacb05aee53848306692b48b3b3462e8ffd04a91e5d2656275d56')
 const [png,jpg]=samples
 const ui={pick:{},clear:{},file:{},out:{}},win={}
 vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],
  {document:{getElementById:id=>ui[id]},window:win,ArrayBuffer})
 const run=f=>{ui.file.files=[f];return ui.file.onchange()}
 const result=()=>ui.out.textContent
 for(const [a,b,x,y] of [[png,jpg,'PNG','JPEG'],[jpg,png,'JPEG','PNG']]){
  let reads=0
  const file={name:'PRIVATE.'+y,type:'image/'+y.toLowerCase(),size:a.length,
   arrayBuffer:async()=>{reads++;return Uint8Array.from(a).buffer}}
  await run(file)
  assert.equal(reads,1)
  assert.equal(result(),x+'\n対象項目の検出なし / No listed flags')
  let release
  const late=run({...file,arrayBuffer:()=>new Promise(resolve=>{release=resolve})})
  await run({size:b.length,arrayBuffer:async()=>Uint8Array.from(b).buffer})
  release(await file.arrayBuffer());await late
  assert.equal(result(),y+'\n対象項目の検出なし / No listed flags')
  await run({...file,arrayBuffer:async()=>{throw Error('PRIVATE')}})
  assert.equal(result(),'判定不能 / Invalid, unsupported or unreadable')
  let touched=false
  await run({...file,size:16777217,arrayBuffer:()=>{touched=true}})
  assert(!touched && result().includes('Invalid'))
 }
 console.log('8 routing, stale, read and size checks passed')
}
main().catch(()=>{console.error('FAIL');process.exitCode=1})
