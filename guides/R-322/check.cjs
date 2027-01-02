const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const sha=x=>require('node:crypto').createHash('sha256').update(x).digest('hex')
const html=fs.readFileSync(__dirname+'/index.html','utf8')
const script=html.split('<script>')[1].split('</script>')[0]
assert(html.includes("default-src 'none'"))
assert(!/<(?:a |img|form|iframe|link)|\b(?:href|src)=|innerHTML|localStorage|sessionStorage|navigator|fetch\(|XMLHttpRequest|sendBeacon|clipboard\./i.test(html))
const nodes={},window={}
const getElementById=id=>nodes[id]??={}
const context={window,document:{getElementById}}
vm.runInNewContext(script,context)
const n=nodes
n.read.onclick()
assert.equal(sha(n.text.textContent),'9ab803e92b4a9359f080f9370a7d99725aa0c432b70abd6c63e96a96e069e58e')
n.write.onclick()
const hostile='<img src=x onerror=alert(1)>'
n.draft.value=hostile
n.ai.onclick()
assert.equal(n.draft.value,'')
assert(n.notes.hidden)
assert.equal(sha(n.text.textContent),'94ffd278e232dfa72a4b0d0cfc8a1221f66bcdc4f351085d1cbad18644070736')
assert(n.text.textContent.includes('No tools, searches, sending, posting'))
assert(!n.text.textContent.includes(hostile))
vm.runInNewContext("show('','',"+JSON.stringify(hostile)+")",context)
assert.equal(n.text.textContent,hostile)
for(const stop of [n.exit.onclick,window.onpagehide,window.onpageshow]){
 n.write.onclick()
 n.draft.value='fixture'
 stop()
 assert(n.panel.hidden && n.notes.hidden && !n.draft.value && !n.text.textContent)
}
console.log('packet, prompt, draft isolation, literal data, decline, hide, restore and static checks passed')
