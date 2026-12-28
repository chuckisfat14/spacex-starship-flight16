"""Assemble new copies from the two verified local pre-recovery places."""
from release import *
import place, itertools, html, hashlib, shutil
sys.path[:0]=[str(p.parent/sub) for sub in ('orbit','ride')]
import assets,avatar,vehicles,nightdata,burnmap
import packing, struct, mission_kit
from PIL import Image
def scalar_maps():
    chunks=[]
    for path in sorted((p/'Flight16_Stack/Realtime').glob('*.png')):
        key,suffix=path.stem.rsplit('_',1)
        if suffix not in ('Metallic','Roughness'):continue
        flat=key in ('B23_Shell','Ceramic','Steel')
        with Image.open(path) as m:
            # Steel and ceramic metalness are nearly constant. Keep the
            # normal maps and colour maps at their original resolutions.
            if suffix=='Metallic':n=32 if flat else m.width//4
            else:n=m.width//(3 if flat else 2)
            small=m.convert('L').resize((n,n),Image.Resampling.LANCZOS)
            chunks.append(packing.blob(path.stem,struct.pack('<HHB',n,n,1)+small.tobytes()))
    return folder('ScalarMaps',''.join(chunks))
def h(data):return hashlib.sha256(data).hexdigest()
def code(name):
    return (p/(name+'.luau')).read_text(encoding='utf8')
def inject(document, cls, children, properties=''):
    j=document.index('</Properties>',document.index('<Item class="'+cls+'"'))
    return document[:j]+properties+'</Properties>'+children+document[j+13:]
def build(n, portable=False, quiet=True, proof=False):
    place.ids=itertools.count(0xFF1620000)
    orig=p/('LocalRun30Final.rbxlx' if portable else 'LocalRun29Final.rbxlx')
    original=orig.read_bytes()
    assert h(original)==rows('release')['portable' if portable else 'local']['sha256']
    doc=original.decode('utf8').replace('\r\n','\n')
    source=sources(ET.fromstring(doc))
    replacements={'Flight16.client':code('Show'),'pbr':code('pbr'),'Portable':code('Portable')}
    if not proof:
        replacements.update({name:code(name) for name in ('Flight','Rig','Tower','TowerDamage','Breakup','Overlay','Places','Soundtrack','Effects')})
        replacements['Starbase.client']=source['Starbase.client.luau'].replace('gui.Brightness = 1.43','gui.Brightness = .88').replace('gui.LightInfluence = 0','gui.LightInfluence = .36').replace('255,100,42','242,182,107')
    if proof:
        replacements['Flight16.client']=source['Flight16.client.luau']
        replacements['Flight16.client']=replacements['Flight16.client'].replace('local function paint(force)','local orb=require(rs.Orbit).new(models.S)\n    local function paint(force)').replace('else Director.haze(0) end','''else Director.haze(0) end
        if st.testOrbit then orb:draw(cam,st.testOrbit,st.testOutside,275) else orb:hide() end''').replace('local function command(key,x)','''local function command(key,x)
        if key=="testOrbit" then st.pause=true st.hide=true st.testOrbit=math.abs(x) st.testOutside=x<0 paint(true) return end''')
    for key,new in replacements.items():
        old=html.escape(source[key+'.luau'],quote=False)
        assert doc.count(old)==1,key
        doc=doc.replace(old,html.escape(new,quote=False))
    modules=['Orbit']
    modules+=['Payload','Vectoring']
    if not proof: modules+=['Cinema','Rider','Road','RoadTime','Recovery','Magnetic','Convoy','Night','Sensors','Instruments','FreeCam','GroundDetail']
    rs=''.join(script('ModuleScript',name,code(name)) for name in modules)+assets.xml()
    rs+=scalar_maps()
    rs+=mission_kit.bundle(portable)
    if not proof:rs+=vehicles.packvehicles()+nightdata.getxml()+burnmap.xml()
    if quiet:rs+=folder('SilentTest','')
    doc=inject(doc,'ReplicatedStorage',rs)
    doc=inject(doc,'ServerScriptService',script('Script','RiderSetup',code('RiderSetup')))
    doc=inject(doc,'StarterPlayer',avatar.starter(),flag('LoadCharacterAppearance',True))
    data=doc.encode('utf8')
    root=ET.fromstring(data)
    ids=[v.get("referent") for v in root.iter('Item')]
    assert len(set(ids))==len(ids)
    for name,src in replacements.items():
        assert sources(root)[name+'.luau']==src
    for name in modules:assert sources(root)[name+'.luau']==code(name)
    if not proof:
        built=sources(root)
        for key,text in built.items():
            if (p/key).exists():assert text.strip()==(p/key).read_text('utf8').strip(), key
        keys={k for k,v in built.items() if any(x in v for x in ('KeyCode','IsKeyDown','BindAction','KeyDown:Connect'))}
        assert keys=={'Rider.luau','Flight16.client.luau'},keys
        assert built['Flight16.client.luau'].count('Enum.KeyCode')==1 and 'Enum.KeyCode.Space' in built['Flight16.client.luau']
        assert '"Attach"' in built['Rider.luau'] and 'then "Detach" else "Attach"' in built['Rider.luau']
    assert n>=31
    result=p/f'LocalRun{n}.rbxlx'
    result.write_bytes(data)
    shutil.copyfile(result,p/f'LocalRun{n}Final.rbxlx')
    print(result.name, len(data), len(ids),h(data))
if __name__=='__main__':build(int(sys.argv[1]),'portable' in sys.argv,'release' not in sys.argv,'proof' in sys.argv)

