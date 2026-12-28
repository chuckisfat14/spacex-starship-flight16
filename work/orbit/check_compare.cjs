const assert=require('node:assert/strict')
const fs=require('node:fs')
const html=fs.readFileSync(__dirname+'/QA/OrbitCompare.html','utf8')
const js=html.split('<script>')[1].split('</script>')[0]
const items={views:{children:[],append(b){this.children.push(b)}},left:{},right:{},time:{}}
const document={
    getElementById(k){return items[k]},
    createElement(){return {setAttribute(k,v){this[k]=v}}}
}
new Function('document',js)(document)
assert(items.views.children.length>=4)
for(const [i,b] of items.views.children.entries()){
    b.onclick()
    assert.equal(b['aria-pressed'],'true')
    assert.equal(items.views.children.filter(x=>x['aria-pressed']==='true').length,1)
    for(let k of ['left','right']){
        const [type,src]=items[k].src.split(',')
        const image=Buffer.from(src,'base64')
        const header=image.subarray(0,3).toString('hex')
        assert.equal(type,header==='ffd8ff'?'data:image/jpeg;base64':'data:image/png;base64')
        assert(['89504e','ffd8ff'].includes(header))
        assert(image.length>1024)
    }
    assert.notEqual(items.left.src,items.right.src)
    console.log(i,b.textContent,items.time.textContent)
}
