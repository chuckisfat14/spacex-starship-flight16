"""Package anchored Starbase scenery, clean proxy solids and offline client reserves."""
from pathlib import Path
import sys
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent/'studio'))
from place import *
from packing import compactmesh,blob,rnd
from PIL import Image
from clearance import proxies
import re,xml.etree.ElementTree as ET
K=3.5
T=np.array([[1.,0,0],[0.,0,1.],[0,-1.,0]])
C=base/'checks'/'City'
def rowset(level):return json.loads((C/f'L{level}.json').read_text())
def mkfolders(data):return ''.join(folder(d,''.join(v)) for d,v in sorted(data.items()))
def proxydata():
 for num,(name,d,pt,s,m,k) in enumerate(proxies()):
  # Orthonormalize the tiny rounding errors left by the JSON hand-off.
  t=np.array(m).T
  u,_,v=np.linalg.svd(t)
  basis=T@u@v
  if k==2:
   # Roblox cylinders have local X as their axis. Blender cylinders use Z.
   assert abs(s[0]-s[1])<.001,(name,s)
   size=np.array(s)[[2,0,1]]*K;rot=basis[:,[2,0,1]]
  else:size=(abs(T)@s)*K;rot=basis@T.T
  assert abs(np.linalg.det(rot)-1)<.00001 and max(size)<2048 and min(size)>.01
  yield f'SC_{num+1:04}_{name}',d,K*(T@pt),size,rot,k
def solids():
 data=defaultdict(list)
 for name,d,pos,size,r,k in proxydata():
  data[d].append(item('Part',name,partbase(pos,size,r,collide=True,trans=1)+token('shape',k)+flag('CastShadow',False)))
 return folder('Collisions',mkfolders(data))
def clock():
 q=json.loads((base/'checks'/'clock.json').read_text())
 t=np.deg2rad(q['angle'])
 c,s=np.cos(t),np.sin(t)
 r=np.array([[c,0,s],[0,1,0],[-s,0,c]])
 return item('Part','Countdown',partbase(K*(T@q['c']),[q['w']*K,q['h']*K,.035],r,trans=1)+flag('CastShadow',False))
def bounds():
 data=defaultdict(list)
 for q in rowset(0):
  d=q['name'].split('_')[1];c=np.array(q['ctr']);s=np.array(q['size'])/2
  data[d].extend([c-s,c+s])
 return item('StringValue','Extents',txt('Value',json.dumps({d:[*rnd(np.min(pts,axis=0)),*rnd(np.max(pts,axis=0))] for d,pts in data.items()},separators=(',',':'))))
def local_lod(l):
 data=defaultdict(list);src=prefix+'City/'
 for q in rowset(l):
  name=q['name'];dist=name.split('_')[1]
  pos,size=q['ctr'],q['size']
  path=f'City/L{l}/{name}.mesh'
  assert (lib/path).is_file(),path
  body=partbase(pos,size)+content('MeshId',prefix+path)+content('TextureID',src+'Starbase_BaseColor.png')+vec('InitialSize',size)+cf(np.array(q['pivot'])-pos,n='PivotOffset')
  body+=token('CollisionFidelity',1)+token('RenderFidelity',1)+flag('DoubleSided',False)+flag('CastShadow',l<2)
  data[dist].append(item('MeshPart',name,body))
 return folder(f'City{l}',mkfolders(data))
def offline(l):
 pack=[];meta=[]
 for r in rowset(l):
  n=r['name'];d=n.split('_')[1]
  meta.append([n,'CityBase',d,*rnd(r['ctr']),*rnd(r['size']),*rnd(np.array(r['pivot'])-r['ctr'])])
  pack.append(blob(n,compactmesh(f'City/L{l}',n)))
 return folder(f'City{l}',item('StringValue','Manifest',txt('Value',json.dumps(meta,separators=(',',':'))))+''.join(pack))
def portablelib():
 cached=C/'atlas.xml'
 inputs=[base/'portable_albedo.png',Path(__file__),p/'packing.py',C/'L1.json',C/'L2.json']
 if cached.exists() and cached.stat().st_mtime>max(f.stat().st_mtime for f in inputs):return cached.read_text()
 atlas=Image.open(inputs[0]).convert('RGB')
 assert atlas.size==(1024,1024)
 s=blob('CityBase',struct.pack('<HHB',*atlas.size,3)+atlas.tobytes())+offline(1)+offline(2)
 # Packed rocket assets use an RBX9 prefix. Keep integrated city references disjoint.
 packed=s.replace('referent="RBX0','referent="RBX8')
 cached.write_text(packed)
 return packed
def build(portable,trial=False):
 near='' if portable else local_lod(0)
 district=model('Starbase',folder('Current',near)+solids()+clock())
 storage=folder('CityReserve',bounds()+(portablelib() if portable else local_lod(1)+local_lod(2)))
 ctrl=script('LocalScript','Starbase', (base/'city.luau').read_text(encoding='utf8'))
 return district,storage,ctrl
if __name__=='__main__':
 report=[]
 for portable in [False,True]:
  payload=build(portable)
  src='<roblox>'+''.join(payload)+'</roblox>'
  doc=ET.fromstring(src)
  refs=[i.get('referent') for i in doc.iter('Item')]
  assert len(refs)==len(set(refs))
  assert len(doc.findall('.//Item[@class="Part"]'))==len(proxies())+1
  assert len(doc.findall('.//Item[@class="MeshPart"]'))==(0 if portable else sum(len(rowset(l)) for l in range(3)))
  assert bool('rbxasset://' in src)!=portable
  stats=dict(portable=portable,bytes_by_service=[len(v.encode()) for v in payload],instances=len(refs),proxy_parts=len(proxies()),districts=len(set(i[1] for i in proxies())),triangle_budgets=[sum(r['tri'] for r in rowset(l)) for l in range(int(portable),3)])
  report.append(stats);print(stats)
 (C/'proof.json').write_text(json.dumps(report,indent=1))

