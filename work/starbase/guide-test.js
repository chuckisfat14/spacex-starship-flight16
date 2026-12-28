const fs=require('fs')
const assert=require('node:assert/strict')
const source=fs.readFileSync('../../outputs/Starbase/Explore.html','utf8').split('<script>')[1].split('</script>')[0]
class Node{
 constructor(nodeName){this.nodeName=nodeName;this.children=[];this.dataset={};this.offsetLeft=0;this.clientWidth=160;this.attrs={}}
 setAttribute(n,v){this.attrs[n]=v}
 append(...elems){this.children.push(...elems)}
 querySelectorAll(){return this.children}
}
const ids={}
const document={
 getElementById:id=>ids[id]??=(new Node(id)),
 createElement:id=>new Node(id),
 createTextNode:title=>title,
 addEventListener:(key,fn)=>document[key]=fn
}
for(let label of ['All','Production','Village','West','Launch']){
 let n=new Node('button')
 n.dataset.filter=label
 document.getElementById('filters').append(n)
}
let location={hash:'#03'}
let history={replaceState:(q,t,hash)=>{location.hash=hash}}
const harness=source+'\n'+String.raw`
assert.equal(now.id,'03')
assert.equal(thumbs.length,23)
for(let b of filters){
 b.onclick()
 let members=list.slice()
 let seen=new Set()
 for(let n=0;n<members.length;n++){
  document.keydown({key:'ArrowRight',preventDefault(){}})
  seen.add(now.id)
  assert.equal($('photo').href,now.file)
  assert.equal($('view').src,now.file)
  assert.equal($('name').textContent,now.title)
  assert.ok($('drawing').innerHTML.includes('measure'))
  assert.equal(thumbs.filter(b=>b.attrs['aria-current']==='true').length,1)
  assert.equal(thumbs.filter(b=>!b.hidden).length,members.length)
  $('units').onclick()
  assert.ok($('focus').textContent.endsWith('studs'))
  $('units').onclick()
  assert.ok($('focus').textContent.endsWith(' m'))
 }
 assert.equal(seen.size,members.length)
 const q=now.id
 $('prev').onclick();$('next').onclick()
 assert.equal(now.id,q)
 console.log(b.dataset.filter,members.length,'pass')
}
filterBy('All')
thumbs.forEach((btn,i)=>{btn.onclick();assert.equal(now.id,views[i].id)})
`
eval(harness)
