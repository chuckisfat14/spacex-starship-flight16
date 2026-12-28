"""Assemble an isolated publishing candidate using files from this project."""
from assets import *
import subprocess
import functools

def colors(task):
    owner,k,v=task
    data=record(v)
    w,h,c=struct.unpack_from('<HHB',data)
    assert len(data)==5+w*h*c
    if c!=3:return owner,k,None
    rgb=np.frombuffer(data,dtype='u1',offset=5).reshape(-1,3).copy()
    rgb[:,::2]-=rgb[:,1:2]
    deltas=np.diff(rgb,axis=0,prepend=np.zeros((1,3),dtype='u1'))
    comp=zstd.ZstdCompressor(level=14)
    a,b=(comp.compress(data[:4]+bytes([i])+m.T.tobytes()) for i,m in ((5,rgb),(6,deltas)))
    win=min(a,b,key=len)
    if len(win)*4/3+550>=len(ET.tostring(v)):return owner,k,None
    dec=zstd.ZstdDecompressor().decompress(win)
    planes=np.frombuffer(dec,dtype='u1',offset=5).reshape(3,w*h).T.copy()
    if dec[4]==6:planes=np.cumsum(planes,axis=0,dtype='u1')
    planes[:,::2]+=planes[:,1:2]
    assert planes.tobytes()==data[5:]
    return owner,k,win

def swap(parent,k,new):
    parent.remove(kids(parent)[k])
    parent.append(new)

def script(v,changes):
    field=v.find('Properties/ProtectedString[@name="Source"]')
    s=field.text
    for a,b in changes:
        assert s.count(a)==1,(name(v),a,s.count(a))
        s=s.replace(a,b)
    field.text=s

def read(k):return ET.parse(here/(k+'.packed')).getroot()
def assemble():
    place.ids=itertools.count(0x2BA0<<112)
    doc=ET.parse(rb/'Flight16_Portable.rbxlx')
    rootxml=doc.getroot()
    rs=kids(rootxml)['ReplicatedStorage']
    modules=kids(rs)
    city,pack=modules['CityReserve'],modules['Packed']
    g=kids(modules['MissionDetails'])['GroundPackets']
    maps=kids(pack)['Maps']
    for key in kids(modules['ScalarMaps']):
        if key in kids(maps):
            assert key.endswith(('_Metallic','_Roughness'))
            maps.remove(kids(maps)[key])
    for k in ['S0','B0','T0','P0','Scrub','Banks','SF','BF','EF','RF']:
        swap(pack,k[0]+'1' if k in ('S0','T0','B0') else k,read(k))
    for k in ['City1','City2']:swap(city,k,read(k))
    district=read('City0')
    city.append(district)
    old=kids(g)
    for k,v in old.items():
        if k in ('Tips','Stone','GroundSeeds') or k.endswith(('_BaseColor','_Normal','_Roughness')):continue
        g.remove(v)
    g.extend(read('Terrain').findall('Item'))
    todo=[(owner,k,v) for owner in [maps,g,city] for k,v in kids(owner).items()
          if (owner is maps or k=='CityBase' or k.endswith('_BaseColor'))]
    with ThreadPoolExecutor(max_workers=4) as pool:
        for owner,k,data in pool.map(colors,todo):
            if data:swap(owner,k,ET.fromstring(packed(k,data)))
    ordinary=kids(kids(kids(rootxml)['StarterPlayer'])['StarterPlayerScripts'])
    script(modules['Portable'],[
        ('function Portable.image(name,container)',(here/'restore.luau').read_text()+'\nfunction Portable.image(name,container)'),
        ('if channels==4 then','if channels==5 or channels==6 then\n        rgbPlanes(src,dest,w*h,channels)\n    elseif channels==4 then'),
        ('local function build(src,shade)','local function build(src,shade)\n    src=geometry(src)'),
        ('occupied>=6','occupied>=4')])
    script(ordinary['Flight16'],[
        ("'T','T1'","'T','T0'"),("'S','S1'","'S','S0'"),("'B','B1'","'B','B0'"),
        ('local portable=rs:FindFirstChild("Packed")~=nil','local portable=rs:WaitForChild("Packed",60)~=nil\n    assert(portable,"Missing embedded models")'),
        ('portable and "Portable" or "Local"','"PublishHD"'),
        ('if view.msg and view.msg.Parent then view:progress(1,"Open Output for the Studio error.") end','''if view.msg and view.msg.Parent then
        local hint="Load failed. See F9 for the client error."
        if string.find(err,"budget") then hint="Out of graphics memory. Rejoin on a larger device."
        elseif string.find(err,"Editable") then hint="Check Mesh / Image APIs for this experience." end
        view:progress(1,hint)
    end''')])
    script(ordinary['Starbase'],[
        ('{"City2","City1"}','{"City2","City1","City0"}'),
        ('for _,level in {2,1} do','for _,level in {2,1,0} do'),
        ('if level==2 then .35*a else .35+.65*a','if level==2 then .1*a elseif level==1 then .1+.55*a else .65+.35*a'),
        ('local packed = rs:FindFirstChild("Packed")','local packed = rs:WaitForChild("Packed")')])
    script(modules['Soundtrack'],[("""if standalone then 'rbxasset://sounds/'..stock[name] else 'rbxasset://Flight16_Stack/Audio/'..name..'.ogg'""","'rbxasset://sounds/'..stock[name]")])
    script(modules['pbr'],[('else image=Asset:CreateEditableImageAsync(Content.fromUri("rbxasset://Flight16_Stack/Realtime/"..path..".png")) end','else error("Missing embedded material "..path) end')])
    script(modules['Effects'],[('obj.Texture="rbxasset://Flight16_Stack/FX/"..key..".png"','error("Missing embedded effect "..key)')])
    refs=[v.attrib['referent'] for v in rootxml.iter('Item')]
    assert len(set(refs))==len(refs)
    dest=here/'Source'
    dest.mkdir(exist_ok=True)
    for v in rootxml.iter('Item'):
        field=v.find('Properties/ProtectedString[@name="Source"]')
        if field is None:continue
        ext={'LocalScript':'.client','Script':'.server','ModuleScript':''}[v.attrib['class']]
        (dest/(name(v)+ext+'.luau')).write_bytes(field.text.encode('utf8'))
    assert len(list(dest.glob('*.luau')))==37
    subprocess.run([p.parent/'booster/runtime/luau/luau-compile.exe','--null',*dest.glob('*.luau')],check=True)
    raw=ET.tostring(rootxml,encoding='utf-8').replace(b'<roblox version=',b'<roblox xmlns:xmime="http://www.w3.org/2005/05/xmlmime" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" version=',1)
    assert b'Flight16_Stack/' not in raw
    print('Size (XML / compressed estimate)',len(raw),len(z.compress(raw)),flush=True)
    assert len(raw)<104857600
    target=here.parent/'Flight16_Publish.rbxlx'
    assert not Path(str(target)+'.lock').exists()
    target.write_bytes(raw)
    assert len(list(ET.parse(target).iter('Item')))==len(refs)
    test=here/'Flight16_HD_Test.rbxlx'
    assert not Path(str(test)+'.lock').exists()
    text=raw.replace(b'<string name="Name">ReplicatedStorage</string></Properties>',b'<string name="Name">ReplicatedStorage</string></Properties>'+item('BoolValue','SilentTest',flag('Value',True)).encode())
    assert len(text)>len(raw)
    test.write_bytes(text)
    print('Created',target.name,hashlib.sha256(raw).hexdigest())

if __name__=='__main__':assemble()
