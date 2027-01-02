'use strict';
const {webcrypto,generateKeyPairSync,sign} = require('node:crypto');
const vm = require('node:vm'), assert = require('node:assert/strict');
const html = require('node:fs').readFileSync(__dirname+'/index.html','utf8');
assert(html.includes("default-src 'none'"));
assert(!/innerHTML|fetch\(|clipboard|storage|\.sign\(|\.name\b(?! ===)|src=|href=|console\./i.test(html));
const nodes = Object.fromEntries([...html.matchAll(/ id="(\w+)"/g)].map(m=>[m[1],{}]));
const {key,sig,file,result,verify,clear} = nodes;
Object.defineProperty(file,'value',{set(){this.files=[];}});
const env = {window:{},document:{getElementById:id=>nodes[id]},crypto:webcrypto,ArrayBuffer};
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],env);
const pair = generateKeyPairSync('ed25519');
const raw = p => Buffer.from(p.publicKey.export({format:'jwk'}).x,'base64url').toString('hex');
const sample = new Uint8Array([0,10,13,255]);
function setup(bytes=sample){
  file.files=[{size:bytes.length,arrayBuffer:async()=>bytes.buffer}];
  key.value=raw(pair).toUpperCase();
  sig.value=sign(null,bytes,pair.privateKey).toString('hex');
  file.onchange();
}
let count=0;
function expect(value){assert.equal(result.textContent,value); count++;}
async function check(value){await verify.onclick(); expect(value);}
async function run(){
  await check('Invalid input');
  for(const n of [0,4,16777216]){
    setup(new Uint8Array(n)); await check('Match');
  }
  setup(); file.files[0].arrayBuffer=async()=>new ArrayBuffer(4); await check('Mismatch');
  setup(); key.value=raw(generateKeyPairSync('ed25519')); await check('Mismatch');
  setup(); sig.value=sign(null,new Uint8Array(0),pair.privateKey).toString('hex'); await check('Mismatch');
  for(const field of [key,sig]){
    for(const bad of ['','a','Ｇ',' ','\n','00']){
      setup(); field.value=field.value.slice(1)+(bad==='a'?'g':bad); await check('Invalid input');
    }
    setup(); await check('Match'); field.oninput(); expect('Unchecked');
  }
  setup(); let reads=0;
  file.files=[{size:16777217,arrayBuffer(){reads++;}}]; await check('Invalid input'); assert.equal(reads,0);
  setup(); file.files[0].arrayBuffer=async()=>{throw Error('fixture')}; await check('Read error');
  setup(); file.files[0].arrayBuffer=async()=>new ArrayBuffer(1); await check('Read error');
  setup(); env.crypto=undefined; await check('Unsupported');
  for(const [name,verdict] of [['NotSupportedError','Unsupported'],['DataError','Invalid input'],['Error','Verification error']]){
    env.crypto={subtle:{importKey:async()=>{throw {name}},verify(){}}}; await check(verdict);
  }
  env.crypto=webcrypto;
  for(const change of [key.oninput,sig.onchange,file.onchange,clear.onclick,env.window.onpagehide,env.window.onpageshow]){
    setup(); const pending=verify.onclick(); change(); await pending; expect('Unchecked');
  }
  assert(!key.value && !sig.value && !file.files.length);
  setup(); let release;
  env.crypto={subtle:{importKey:async()=>({}),verify:()=>new Promise(resolve=>{release=resolve})}};
  const pending=verify.onclick(); await new Promise(resolve=>setImmediate(resolve));
  key.value=''; key.oninput(); await check('Invalid input'); release(true); await pending; expect('Invalid input');
  console.log(count,'simulated verdict checks passed');
}
run().catch(()=>{console.error('Test failed');process.exitCode=1;});
