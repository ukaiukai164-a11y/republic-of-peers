'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const hash = s => require('node:crypto').createHash('sha256').update(s).digest('hex');
const html = fs.readFileSync(__dirname + '/index.html', 'utf8');
const raw = fs.readFileSync(__dirname + '/../R-212/issue.json');
assert.equal(hash(raw), '001c9e24f40ef549b752c985c5ca14be940b40c4dae483a8fe8723197fc48eb7');
const issue = JSON.parse(raw);
const start = issue.observedAt * 1000, end = start + 86400000;
assert.equal(new Date(end).toISOString(), '2027-01-02T15:06:41.000Z');
assert.match(html, /default-src 'none'.*form-action 'none'/);
assert.match(html, /<pre id="text" tabindex="0">/);
assert.match(html, /<aside>[\s\S]+R-192[\s\S]+<\/aside>/);
assert.doesNotMatch(html, /<a\b|<form|<iframe|<link|src=|href=|url\(|fetch\(|XMLHttpRequest|WebSocket|sendBeacon|storage|cookie|indexedDB|location|window\.open|clipboard\.read|innerHTML|http-equiv="refresh"/i);
assert.deepEqual(html.match(/https?:[^"]+/g), [issue.html_url]);
const script = new vm.Script(html.split('<script>')[1].split('</script>')[0]);

function page(now = start, clipboard) {
  const p = {now, writes: [], events: {}};
  for (const [tag,id] of html.matchAll(/<[^>]* id="(\w+)"[^>]*>/g)) {
    p[id] = {textContent:'', disabled:tag.includes(' disabled'), hidden:tag.includes(' hidden'),
      focus(){}, addEventListener(type, fn){this[type] = fn;}};
  }
  const listen = (type, fn) => {p.events[type] = fn;};
  script.runInNewContext({
    document:{getElementById:id => p[id], addEventListener:listen},
    window:{addEventListener:listen},
    navigator:{clipboard:clipboard === null ? undefined : {
      writeText(s){p.writes.push(s); return clipboard?.();}
    }},
    Date:{now(){if (p.now === 'throw') throw Error(); return p.now;}},
    setTimeout(fn, ms){assert(ms > 0 && ms <= 1000); p.timer = fn; return 1;},
    clearTimeout(){p.timer = null;}
  });
  assert.equal(p.writes.length, 0);
  assert(p.draft.hidden);
  assert.equal(p.address.textContent, '');
  return p;
}

function cleared(p) {
  assert(p.draft.hidden && p.choose.disabled && p.show.disabled && p.copy.disabled);
  for (const id of ['text','original','address','result']) assert.equal(p[id].textContent, '');
  assert(!p.review.checked && !p.timer);
}

function reveal(p) {
  p.review.checked = true;
  p.review.onchange();
  assert.equal(p.address.textContent, '');
  p.show.onclick();
  assert.equal(p.address.textContent, issue.html_url);
}

async function test() {
  for (const time of [start-1,end,end+1,NaN,Infinity,true,null,'throw',String(start),start+0.5]) {
    const p = page(time);
    p.now = start;
    p.choose.onclick();
    cleared(p);
  }
  const p = page();
  p.show.onclick();
  await p.copy.onclick();
  assert.equal(p.writes.length, 0);
  p.now = end-1;
  p.choose.onclick();
  p.choose.onclick();
  assert(!p.draft.hidden && p.choose.disabled);
  assert.equal(p.original.textContent, issue.body);
  const msg = p.text.textContent;
  assert.equal(Buffer.byteLength(msg), 963);
  assert.equal(hash(msg), 'c74647a9978b5687c08f060e52c63168f006e486f6202f148c16a60a8b351b4f');
  await p.copy.onclick();
  assert.deepEqual(p.writes, [msg]);
  assert.match(p.result.textContent, /reported/);
  p.show.onclick();
  assert.equal(p.address.textContent, '');
  reveal(p);
  p.review.checked = false;
  p.review.onchange();
  assert.equal(p.address.textContent, '');
  reveal(p);
  p.now = end;
  p.timer();
  cleared(p);

  for (const action of ['choose','copy','show','review','manual','focus','pageshow','visibilitychange']) {
    const q = page();
    if (action !== 'choose') q.choose.onclick();
    if (action === 'show') { q.review.checked = true; q.review.onchange(); }
    q.now = end;
    if (action === 'manual') {
      let blocked = false;
      q.events.copy({preventDefault(){blocked = true;}});
      assert(blocked);
    } else if (action === 'review') q.review.onchange();
    else if (action !== 'copy' && q.events[action]) q.events[action]();
    else await q[action].onclick();
    cleared(q);
    assert.equal(q.writes.length, 0);
  }
  for (const clipboard of [null, () => Promise.reject(Error()), () => {throw Error();}]) {
    const q = page(start, clipboard);
    q.choose.onclick();
    await q.copy.onclick();
    assert.match(q.result.textContent, /manually/);
    assert.equal(q.text.textContent, msg);
    assert(!q.copy.disabled);
  }
  for (const next of [end, NaN, start, 'skip']) {
    let resolve;
    const q = page(start+1, () => new Promise(r => {resolve = r;}));
    q.choose.onclick();
    reveal(q);
    const pending = q.copy.onclick();
    await q.copy.onclick();
    assert.deepEqual(q.writes, [msg]);
    if (next === 'skip') q.skip.onclick();
    else q.now = next;
    resolve();
    await pending;
    cleared(q);
  }
  const skip = page();
  skip.skip.onclick();
  skip.skip.onclick();
  skip.choose.onclick();
  cleared(skip);
  skip.events.copy({preventDefault(){assert.fail('paper alternative blocked');}});
  const before = process.hrtime.bigint();
  for (let i=0; i<100; i++) {
    const q = page();
    q.choose.onclick();
    await q.copy.onclick();
    assert.deepEqual(q.writes, [msg]);
  }
  console.log('PASS. 100 mock page + choose + copy cycles (ms)', Number(process.hrtime.bigint()-before)/1e6);
}
test().catch(err => {console.error(err); process.exitCode = 1;});
