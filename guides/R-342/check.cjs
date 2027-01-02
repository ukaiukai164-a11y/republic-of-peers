'use strict'
const assert=require('node:assert/strict'),vm=require('node:vm')
const html=require('node:fs').readFileSync(__dirname+'/index.html','utf8')
const d={},events={}
const c={URL,TextEncoder,document:{getElementById:id=>d[id]={value:'',textContent:''}},addEventListener:(k,f)=>events[k]=f}
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],c)
const base='https://example.invalid/',src=base+'p?tag=A&tag=B&q=x%20y&z=~&v=%2f+a#section?x'
const old=new URL(src)
old.searchParams.delete('tag')
assert.equal(old.href,base+'p?q=x+y&z=%7E&v=%2F+a#section?x')
function inspect(s){d.raw.value=s;d.raw.oninput();d.inspect.onclick();return d.report.textContent}
function show(n){d.pick.value=n;d.pick.oninput();assert.equal(d.result.textContent,'');d.show.onclick();return d.result.textContent}
assert.doesNotMatch(inspect(src),/section|x%20y|tag=A/)
assert.equal(show('2'),src.replace('&tag=B',''))
assert.equal(show('1,2,3,4,5'),base+'p#section?x')
for(const n of ['','0','1,1','6','01','2 '])assert.match(show(n),/Hold/)
assert.match(inspect('https://friendly.invalid@例え.invalid/p?q=1'),/xn--r8jz45g.invalid\nIDN 1.*\n.*userinfo 1/)
const bad=['https://@example.invalid/?x=1','https://EXAMPLE.invalid/?a=1','https://例え.invalid/?a=1','ftp://example.invalid/?a=1',
 ...['a=1&&b=2','SIG=x','x-AmZ-Signature=a','%73ig=x','x=%ZZ','x=<script>','x=a;b','x=a b','x=1\\a','x','x=a=b','x='+'a'.repeat(4096),Array(33).fill('a=b').join('&')].map(q=>base+'?'+q)]
for(const s of bad){assert.match(inspect(s),/Hold/);assert.match(show('1'),/Hold/)}
assert.doesNotMatch(inspect(base+'?<img>=VALUE'),/img|VALUE/)
assert.equal(c.parse((base+'?x=').padEnd(4096,'a')).edit,true)
assert.equal(c.parse(base+'?'+Array(32).fill('a=b').join('&')).edit,true)
for(const reset of [d.raw.oninput,d.clear.onclick,events.pagehide,events.pageshow]){
 inspect(src);show('2');reset();assert.equal(d.result.textContent,'');assert.equal(d.report.textContent,'');assert.match(show('2'),/Hold/)
}
assert.doesNotMatch(html,/innerHTML|fetch\(|clipboard|localStorage|href=("|')/)
console.log('reserialization reproduced, 2 previews, 6 selections held,',bad.length,'URLs held, IDN, literal, 2 bounds, 4 resets')
