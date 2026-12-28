"""Write unpacked Studio edit sources and verify both places without contacting a network endpoint."""
from bundle import *
import xml.etree.ElementTree as ET
from pathlib import Path
import subprocess,collections,sys
def subjects(root,k):return [i for i in root.iter('Item') if i.get("class")==k]
def label(node):return node.find('./Properties/string[@name="Name"]').text
def prop(node,k,ty):return node.find('./Properties/'+ty+'[@name="'+k+'"]')
def nameMap(root):
    return {label(i):i.get("class") for i in root.iter("Item")}
def sources(root):
    suffix={'LocalScript':'.client','Script':'.server','ModuleScript':''}
    scripts={}
    for entry in root.iter('Item'):
        ty=entry.get('class')
        if ty not in suffix:continue
        name=label(entry)+suffix[ty]+'.luau'
        assert name not in scripts
        scripts[name]=prop(entry,"Source","ProtectedString").text
    return scripts
def edition(stem,qa,portable,base=None):
    path=(base or rb)/(stem+'.rbxlx')
    edited=ET.parse(path).getroot()
    built=subjects(edited,"MeshPart")
    allIds=[i.get("referent") for i in edited.iter("Item")]
    assert len(allIds)==len(set(allIds)) and None not in allIds
    allIds=set(allIds)
    for z in edited.iter('Ref'):assert z.text in allIds or z.text in ('null','nil')
    scripts=sources(edited)
    assert len(scripts)==(37 if 'Payload.luau' in scripts else 33 if 'Recovery.luau' in scripts else 21),sorted(scripts)
    original=ET.parse(p/(qa+'.rbxlx')).getroot()
    assert scripts==sources(original)
    assert not subjects(edited,'HttpService')
    names=nameMap(edited)
    assert 'SilentTest' not in names and 'SilentTest' in nameMap(original)
    assert ('Packed' in names)==portable
    assert 'Starbase' in names and "DebrisContacts" in names
    assert 'mode="Live"' in scripts['Dynamics.luau']
    assert 'if not testing then music:mute' in scripts['Flight16.client.luau']
    assert 'mode==4' in scripts['Director.luau']
    assert 'physics.since=st.t' in scripts['Flight16.client.luau']
    assert not any(re.search(r'\brbxassetid://\d+|:PostAsync|:GetAsync|:RequestAsync|:PublishAsync|:UploadAsset',t) for t in scripts.values())
    cards={}
    if not portable:
        for e in subjects(edited,'Model'):
            l=label(e)
            if l in ('Ship43','Booster23','Tower2','Mount','Starbase'):
                cards[l]={'meshParts':len(subjects(e,'MeshPart')),'parts':len(subjects(e,'Part')),'folders':len(e.findall('./Item[@class="Folder"]'))}
        assert cards['Ship43']['folders']==50 and cards['Booster23']['folders']==60
        assert cards['Tower2']['meshParts']==47 and cards['Mount']['meshParts']==36
        assert cards['Starbase']['meshParts']==148
        for k,num in {'SF':36,'BF':36,'RF':20,'DF':310}.items():
            entry=next(i for i in subjects(edited,'Folder') if label(i)==k)
            cards[k]={'meshParts':len(subjects(entry,'MeshPart'))}
            assert cards[k]['meshParts']==num
    else:
        assert len(built)==0
    uris={u.text for u in edited.iter("url")}
    if portable:assert not any('Flight16_Stack' in u for u in uris if u)
    return dict(filename=path.name,sha256=digest(path.read_bytes()),bytes=path.stat().st_size,objects=len(allIds),assetURLs=len(uris),staticMeshParts=len(built),parts=len(subjects(edited,'Part')),scripts=len(scripts),sameSourceAsPlaytest=True,silentFlag=False,localOnly=True,editAssemblies=cards),scripts
def main():
    info={}
    metas=rows('bundle_meta')
    assert metas['sha256']==digest((rb/'Flight16_Stack.zip').read_bytes())
    files=rows('bundle_keys')
    targets=collect(rb/'Flight16.rbxlx')
    assert set(files)==set(targets)
    assert all(digest((install/key).read_bytes())==sha for key,sha in files.items())
    info['content']=metas
    info['local'],code=edition('Flight16','LocalRun29Test',False)
    info['portable'],small=edition('Flight16_Portable','LocalRun30Test',True)
    assert small==code
    d=rb/'Source'
    d.mkdir(exist_ok=True)
    for name,src in code.items():
        (d/name).write_bytes(src.encode('utf8'))
    subprocess.run([p.parent/'booster/runtime/luau/luau-compile.exe','--null',*sorted(d.glob('*.luau'))],check=True)
    info['source']={key:digest(s.encode()) for key,s in code.items()}
    (p/'release.json').write_text(json.dumps(info,indent=1))
    print(info['local'])
    print(info['portable'])
if __name__=='__main__':main()

