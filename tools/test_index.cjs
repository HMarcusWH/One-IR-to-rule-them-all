const fs = require('fs'), assert=require('assert/strict')
const els={};
const node=()=>({dataset:{},setAttribute(k,v){this[k]=v},scrollIntoView(){},replaceChildren(...args){this.kids=args}})
const document={getElementById(id){return els[id]??={...node(), value:''}},querySelectorAll(){return els.list.kids},querySelector(){return els.list.kids.find(v=>v['aria-current'])},createElement:node}
const code=fs.readFileSync('pilot/index.html','utf-8').split('<script>')[1].split('</script>')[0]
eval(code+`
assert.equal(els.list.kids.length,368)
assert(els.name.textContent.includes('Ashdown'))
els.search.value='167 Marshall'
els.search.oninput()
assert.equal(els.list.kids.length,1);els.list.kids[0].onclick()
assert(els.name.textContent.includes('Marshall 1960VB SM57'))
els.search.value=''
els.search.oninput()
for(let i=0;i<368;i++){
 els.list.kids[i].onclick()
 assert.equal(els.name.textContent,names[i])
 assert(!els.cards.innerHTML.includes('undefined'))
 assert(!els.plot.innerHTML.includes('NaN'))
 assert.equal(els.plot.innerHTML.split('<circle ').length-1,75)
 const links=[...els.cards.innerHTML.matchAll(/href="([^"]+)"/g)]
 assert.equal(links.length,2)
 for(let link of links)assert(fs.existsSync('pilot/'+link[1]))
}
console.log('368 index views, 736 local IR links, 27600 chart points, search and selection passed')
`)
