import sys,os,json,html,math,itertools,base64,struct
from pathlib import Path
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parent/'deps'))
import numpy as np
from collections import defaultdict
out=p.parents[1]/'outputs'
rb=out/'Roblox'
lib=p/'Flight16_Stack'
prefix="rbxasset://Flight16_Stack/"
ids=itertools.count(1)
I=np.eye(3)
def xmltag(t,n,v):return f'<{t} name="{n}">{v}</{t}>'
def txt(n,v):return xmltag('string',n,html.escape(v,quote=False))
def item(t,n,props='',kids='',ref=None):
    ref=ref or f'RBX{next(ids):032X}'
    return f'<Item class="{t}" referent="{ref}"><Properties>{txt("Name",n)}{props}</Properties>{kids}</Item>'
def f(n,v):return xmltag('float',n,f'{v:.8g}')
def flag(n,v):return xmltag('bool',n,str(bool(v)).lower())
def token(n,v):return xmltag('token',n,v)
def fields(s,ar):return ''.join(f'<{k}>{v:.9g}</{k}>' for k,v in zip(s,ar))
def vec(n,ar):return xmltag('Vector3',n,fields('XYZ',ar))
def rgb(n,c):return xmltag('Color3',n,fields('RGB',np.array(c)/255))
def color(c):return xmltag('Color3uint8','Color3uint8',int.from_bytes(bytes([255,*c]),'big'))
def cf(pos=(0,0,0),rotation=I,n='CFrame'):
    return xmltag("CoordinateFrame",n,fields('XYZ',pos)+fields(['R'+str(i)+str(j) for i in range(3) for j in range(3)],np.ravel(rotation)))
def unit(v):return v/np.linalg.norm(v)
def look(pos,at):
    z=unit(np.array(pos)-np.array(at))
    x=unit(np.cross([0,1,0],z))
    return cf(pos,np.stack((x,np.cross(z,x),z),axis=1))
def content(n,path):return xmltag('Content',n,'<url>'+html.escape(path)+'</url>')
def script(t,n,src):return item(t,n,xmltag('ProtectedString','Source',html.escape(src,quote=False)))
def folder(n,kids):return item('Folder',n,'',kids)
def model(n,kids,primary=None):return item('Model',n,xmltag('Ref','PrimaryPart',primary) if primary else '',kids)
def rows(k):return json.loads((p/(k+'.json')).read_text())
def partbase(pos,size,r=I,collide=False,trans=0.,col=(255,255,255),material=256):
    return cf(pos,r)+vec('size',size)+flag("Anchored",1)+flag("CanCollide",collide)+flag("CanQuery",collide)+flag("CanTouch",0)+f('Transparency',trans)+color(col)+token("Material",material)+token('TopSurface',0)+token('BottomSurface',0)
def surface(mat):
    pre=mat.removeprefix('S43_')
    return item('SurfaceAppearance',mat,''.join(content(prop,prefix+'PBR/'+pre+'_'+stem+'.png') for prop,stem in [('ColorMap','BaseColor'),('MetalnessMap','Metallic'),('NormalMap','Normal'),('RoughnessMap','Roughness')]))
def mesh(n,path,mat,pos,size,r=I,origsize=None,pivot=(0,0,0)):
    return item('MeshPart',n,partbase(pos,size,r)+content('MeshId',prefix+path)+(content('TextureID',prefix+'PBR/'+mat.removeprefix('S43_')+'_BaseColor.png') if mat else '')+vec('InitialSize',size if origsize is None else origsize)+cf(pivot,n='PivotOffset')+token('CollisionFidelity',1)+token('RenderFidelity',1)+flag('DoubleSided',0),item('StringValue','Finish',txt('Value',mat)) if mat else '')
def location(n):
    return {'S':[0,266,117.25],'B':[0,12.95,117.25],'T':[0,0,0],'P':[0,0,0]}[n]
def owners(k):
    if k[0]=='S':
        info=json.load(open(out/'Ship43/Studio/S43_Assembly.json'))
        return {v['name']:v['component'] for v in info['assets'][int(k[1])]['items'] if v['kind']=='MESH'}
    if k[0]=='B':
        info=json.load(open(out/'Booster23/Studio/Booster23.json'))
        return {n:v['owner'] or n for n,v in info['levels']['LOD'+k[1]].items() if v['type']=='MESH'}
    return {}
def assembly(k):
    meshes=defaultdict(list)
    pose=rows("Tpose")
    frag=k.endswith('F')
    labels={} if frag else owners(k)
    for row in rows(k):
        n=row['name']
        pos=np.array(row['ctr'])+(location(k[0]) if not frag else np.zeros(3))
        size=np.array(row['size'])
        r=I
        if k[0]=='T':
            pos,r,size=pose[n]
            group=n.split('_')[2]
        elif k[0]=='P':group='Launch hardware' if n.startswith(('P2_Release','P2_Bqd')) else 'Fixed'
        else:group=labels.get(n,n)
        meshes[group].append(mesh(n,k+'/'+n+'.mesh',row['mat'],pos,size,r,row['size'],np.array(row['pivot'])-row['ctr']))
    if frag:return folder(k,''.join(i for g in meshes.values() for i in g))
    rootid=f'RBX{next(ids):032X}'
    primary=item("Part","Origin",partbase(location(k[0]),[.1]*3,trans=1),ref=rootid)
    return model({'T':'Tower2','P':'Mount','S':'Ship43','B':'Booster23'}[k[0]],primary+''.join(folder(key,''.join(meshes[key])) for key in sorted(meshes)),rootid)
def camera(pos=(605,131,754),at=(0,222,65),fov=43):
    ref=f'RBX{next(ids):032X}'
    return xmltag("Ref","CurrentCamera",ref),item("Camera","Camera",look(pos,at)+cf(at,n="Focus")+f('FieldOfView',fov)+token("CameraType",0),ref=ref)
def light():
    return item("Lighting","Lighting",rgb('Ambient',(65,73,87))+rgb('OutdoorAmbient',(102,109,118))+rgb('ColorShift_Top',(18,12,6))+f('Brightness',2.24)+f('ClockTime',15.3)+txt('TimeOfDay','15:38:00')+f('GeographicLatitude',28)+f('EnvironmentDiffuseScale',.65)+f('EnvironmentSpecularScale',.92)+f('ExposureCompensation',-.18)+flag('GlobalShadows',1)+f('FogStart',1080)+f('FogEnd',13700)+rgb('FogColor',(171,218,236))+token('Technology',4)+token('LightingStyle',1)+flag('PrioritizeLightingQuality',1)+f('ShadowSoftness',.28),item('ColorCorrectionEffect','Coastal light',f('Contrast',.066)+f('Saturation',-.078)+f('Brightness',.008)+rgb('TintColor',(255,250,246)))+item("BloomEffect","Lens",f('Intensity',.21)+f('Size',34)+f('Threshold',1.32)))
def place(path,world,rep='',client='',other='',cam=None):
    ref,kid=cam or camera()
    services=item('Workspace','Workspace',ref+flag('StreamingEnabled',0)+f('FallenPartsDestroyHeight',-5000),kid+item('Terrain','Terrain','',item('Clouds','Marine layer',f('Cover',.49)+f('Density',.28)+rgb('Color',(253,247,243))))+world)
    services+=light()+item('ReplicatedStorage','ReplicatedStorage','',rep)
    services+=item('StarterPlayer','StarterPlayer',f('CameraMaxZoomDistance',1600),item('StarterPlayerScripts','StarterPlayerScripts','',client))
    services+=other
    path.write_text('<roblox xmlns:xmime="http://www.w3.org/2005/05/xmlmime" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" version="4"><External>null</External><External>nil</External>'+services+'</roblox>',encoding='utf8')
    print(path.name,path.stat().st_size)
if __name__=='__main__':
    world=''.join(assembly(k+'0') for k in 'SBT')+item('Part','Concrete',partbase([0,-2,0],[1500,4,1500],collide=True,col=(161,158,146),material=816))+item('SpawnLocation','SpawnLocation',partbase((70,1,250),(12,2,12),collide=True,trans=1))
    place(p/'RenderCheck.rbxlx',world)

