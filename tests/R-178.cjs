// Node bindings with mock controls only. No browser or external modules.
const fs = require('node:fs'), vm = require('node:vm'), assert = require('node:assert/strict');
const {execFileSync,spawnSync} = require('node:child_process');
const html = fs.readFileSync('experiments/R-177.html','utf8');
const controls = Object.fromEntries([...html.matchAll(/id="(\w+)"/g)]
  .map(([,id]) => [id,{textContent:id,disabled:id==='go'}]));
const {ref,exp,go,result,practice,original,missing,invalid} = controls;
const env = vm.createContext({document:{getElementById:id=>controls[id]},
  crypto:require('node:crypto').webcrypto,TextDecoder,TextEncoder,Blob});
for (const [,script] of html.matchAll(/<script>([\s\S]*?)<\/script>/g)) vm.runInContext(script,env);
const cli = 'experiments/R-088.py';
assert.equal(execFileSync('git',['hash-object',cli],{encoding:'utf8'}).trim(),'f18494d0137a37cb09aeea1ec35f1c562c89b2ac');
async function run(dir) {
  let accesses = 0;
  const pair = env.example('original');
  for (const [i,field] of [ref,exp].entries())
    Object.defineProperty(field,'files',{get(){accesses++;return [pair[i]]},configurable:true});
  ref.onchange();
  assert.equal(go.disabled,false);
  const before = accesses;
  for (const [i,button] of [original,missing,invalid].entries()) {
    const data = env.example(button.textContent);
    const paths = [dir+'/ref',dir+'/export'];
    for (const j of [0,1]) fs.writeFileSync(paths[j],Buffer.from(await data[j].arrayBuffer()));
    const py = spawnSync('python3',['-I','-S',cli,...paths],{encoding:'utf8'});
    assert.equal(py.status,i);
    await button.onclick();
    assert.equal(practice.textContent,button.textContent+' · '+i+' '+(py.stdout+py.stderr).trim());
    assert.equal(result.textContent,'');
  }
  assert.equal(accesses,before);
  await go.onclick();
  assert.equal(result.textContent,'match');
  assert.equal(practice.textContent,'');
  const old = original.onclick();
  await invalid.onclick();
  await old;
  assert.equal(practice.textContent,'invalid · 2 unverifiable');
  let release;
  const saved = pair[0];
  pair[0] = {size:saved.size,arrayBuffer:()=>new Promise(resolve=>{release=resolve})};
  let laterReads = 0;
  const later = pair[1];
  pair[1] = {size:later.size,arrayBuffer(){laterReads++;return later.arrayBuffer()}};
  const pending = go.onclick();
  assert.equal(go.disabled,true);
  await missing.onclick();
  release(await saved.arrayBuffer());
  await pending;
  assert.equal(practice.textContent,'missing · 1 mismatch');
  assert.equal(result.textContent,'');
  const late = go.onclick();
  exp.oninput();
  release(await saved.arrayBuffer());
  await late;
  assert.equal(laterReads,0);
  assert.equal(result.textContent,'');
  let reads = 0;
  pair[0] = {size:1,arrayBuffer(){reads++;throw Error('fictional secret')}};
  ref.onchange();
  assert.equal(reads,0);
  await go.onclick();
  assert.equal(reads,1);
  assert.equal(result.textContent,'unverifiable');
  Object.defineProperty(exp,'files',{value:[]});
  exp.onchange();
  assert.equal(go.disabled,true);
  assert.equal(result.textContent,'');
  env.crypto = undefined;
  await original.onclick();
  assert.equal(practice.textContent,'original · 2 unverifiable');
  console.log('3 practice CLI pairs, isolation, file mode, races, errors and unavailable crypto passed');
}
const dir = fs.mkdtempSync('/tmp/rop178-');
run(dir).finally(()=>fs.rmSync(dir,{recursive:true}));
