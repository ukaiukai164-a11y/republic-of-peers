// Run from the repository root with Node 24. Optional --ui uses installed Playwright and Chromium.
const fs = require('node:fs'), vm = require('node:vm'), assert = require('node:assert/strict');
const {spawnSync,execFileSync} = require('node:child_process');
const {createHash,webcrypto} = require('node:crypto');
const pageURL = require('node:url').pathToFileURL('experiments/R-177.html');
const source = fs.readFileSync(pageURL,'utf8').split('<script>')[1].split('</script>')[0];
const load = crypto => vm.runInNewContext(source+'\ncompare',{crypto,TextDecoder,TextEncoder});
const cli = 'experiments/R-088.py';
assert.equal(execFileSync('git',['hash-object',cli],{encoding:'utf8'}).trim(),'f18494d0137a37cb09aeea1ec35f1c562c89b2ac');
const hash = s => createHash('sha256').update(s).digest('hex');
const encode = x => Buffer.isBuffer(x) ? x : Buffer.from(JSON.stringify(x));
const e = [['a','No'],['反対','🌐']], r = e.map(([id,n]) => [id,hash(n)]);
const pad = (x,n) => Buffer.concat([encode(x),Buffer.alloc(1048576+n-encode(x).length,32)]);
const cases = [
  [r,e,0],[r,[],1],[r,[e[0]],1],[r,e.slice().reverse(),1],[r,[e[0],e[0]],1],
  [r,[['a','No '],e[1]],1],[r,[[' a','No'],e[1]],1],[[],[],2],[[...r,r[0]],e,2],
  [r,[['x','y'],['b',2]],2],[r,[['x','y'],['b','\ud800']],2],[r,[['\udfff','']],2],
  [r,[['a']],2],[r,{},2],[[['a',hash('No').toUpperCase()]],e,2],
  [r,Buffer.from([0xc0,0xaf]),2],[Buffer.concat([Buffer.from('﻿'),encode(r)]),e,2],
  [r,Buffer.alloc(0),2],[pad(r,0),pad(e,0),0],[pad(r,1),e,2],[r,pad(e,1),2],
  ...['\x1c','\x1d','\x1e','\x1f','\x85','\u3000',' '].map(id => [r,[[id,'']],2]),
  [[['\ufeff',hash('')]], [['\ufeff','']],0],
  [[['a',hash('é')]], [['a','e\u0301']],1]
];
async function run(dir) {
  const paths = [dir+'/reference',dir+'/export'];
  const compare = load(webcrypto);
  for (const [a,b,expected] of cases) {
    const bytes = [encode(a),encode(b)];
    bytes.forEach((buf,i) => fs.writeFileSync(paths[i],buf));
    const py = spawnSync('python3',['-I','-S',cli,...paths],{encoding:'utf8'});
    assert.equal(py.status,expected,'case '+cases.findIndex(c => c[0] === a && c[1] === b));
    const actual = await compare(...bytes.map(buf => new Blob([buf])));
    assert.equal(actual,['match','mismatch','unverifiable'][expected]);
    assert.equal((py.stdout+py.stderr).trim(),actual);
  }
  assert.equal(await load(undefined)(new Blob([encode(r)]),new Blob(['[]'])),'unverifiable');
  console.log(cases.length,'CLI comparisons passed, absent crypto rejected');
  if (!process.argv.includes('--ui')) return;
  const browser = await require('playwright').chromium.launch({executablePath:'/usr/bin/chromium',chromiumSandbox:true});
  try {
    const page = await browser.newPage({offline:true});
    await page.goto(pageURL.href);
    for (const [a,b,n] of [cases[0],cases[2],cases[9]]) {
      for (const [i,data] of [a,b].entries()) {
        fs.writeFileSync(paths[i],encode(data));
        await page.locator(['#ref','#exp'][i]).setInputFiles(paths[i]);
      }
      assert.equal(await page.locator('#result').textContent(),'');
      await page.click('#go');
      await page.waitForFunction(() => !document.querySelector('#go').disabled);
      assert.equal(await page.locator('#result').textContent(),['match','mismatch','unverifiable'][n]);
    }
    console.log('Offline Chromium',browser.version(),'three UI results passed');
  } finally { await browser.close(); }
}
const dir = fs.mkdtempSync('/tmp/rop177-');
run(dir).finally(() => fs.rmSync(dir,{recursive:true}));
