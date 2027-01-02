'use strict';
const fs = require('node:fs'), vm = require('node:vm'), assert = require('node:assert/strict');
const html = fs.readFileSync(__dirname+'/index.html','utf8');
const packet = fs.readFileSync(__dirname+'/../R-306/issue5.txt');
assert.equal(require('node:crypto').createHash('sha256').update(packet).digest('hex'),'9ab803e92b4a9359f080f9370a7d99725aa0c432b70abd6c63e96a96e069e58e');
assert(packet.includes(html.match(/<h1>(.*?)<\/h1>/)[1]));
assert.equal(html.match(/<textarea /g).length,4);
assert(!/innerHTML|fetch\(|clipboard|Storage|<form|src=|href=|<textarea[^>]*>[^<]/i.test(html));
assert(html.includes("default-src 'none'"));
const nodes = Object.fromEntries([...html.matchAll(/ id="(\w+)"/g)].map(m=>[m[1],{value:'old'}]));
const window = {};
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],{window,document:{getElementById:id=>nodes[id]}});
const fields = [...'abcd'].map(k=>nodes[k]);
const show = nodes.preview.onclick;
const empty = () => assert.equal(nodes.out.textContent,'');
const blank = () => { empty(); fields.forEach(f=>assert.equal(f.value,'')); };
blank();
show(); empty();
const lines = ['Readers keep paper at noon.','共有を断れる。','One original shows a change.','Authority remains unknown.'];
function fill(){
  fields.forEach((f,i)=>{f.value=lines[i];f.oninput();});
  empty(); show(); assert.equal(nodes.out.textContent,lines.join('\n'));
}
const bad = ['', ' ', 'word.'.repeat(32)+'x','x'.repeat(40), 'x\ny', 'a\u202eb', 'a\u200bb','\u2800','＠alias','&#64;abc','<b>test','secret example','api key','https://example.invalid','1234567',' tail'];
for(const value of bad){
  fill(); fields[1].value=value; fields[1].oninput(); empty(); show(); empty();
  assert(nodes.status.textContent.startsWith('Check'));
}
fill(); fields[2].value='word.'.repeat(32); fields[2].onchange(); empty(); show();
assert.equal(nodes.out.textContent.split('\n')[2].length,160);
fill(); fields[0].value='api'; fields[1].value='key'; show(); empty();
for(const reset of [nodes.reset.onclick,window.onpageshow,window.onpagehide]){
  fill(); reset(); blank();
}
console.log('Pinned title, exact preview, bounds, 17 refusals, edit and 3 resets passed');
