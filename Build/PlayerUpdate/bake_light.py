"""Project artificial light onto the surveyed Starbase exterior faces.

Run once when changing lighting geometry. Terrain and venue scale are metres.
No downloaded textures, screen overlays, new buildings or collisions.
"""
from pathlib import Path
from collections import defaultdict,Counter
import sys,math,base64,json,struct,itertools
from xml.etree import ElementTree as ET
HOME=Path(__file__).resolve().parent
sys.path.insert(0,str(HOME.parents[1]/"work/studio"))
from nightdata import surface,folderdata,assets
import numpy as np
import zstandard
rng=np.random.default_rng(160213)
X,Y,Z=np.eye(3)
def unit(d):
    return d/np.linalg.norm(d)
def sat(x):return np.clip(x,0,1)
def atlas():
    # Light functions for the motor doors, recessed overhead floods, office
    # glass, exterior lamp glow, apron wash, service windows and clerestory.
    side=192
    v,u=(np.mgrid[:side,:side]+.5)/side
    x,y=u*2-1,v*2-1
    def feather(z,m=18):return sat((1-abs(z))*m)
    def gauss(x,y):return np.exp(-(x*x+y*y))
    edge=feather(x)*feather(y)
    ground=sat(1-x*x-y*y)**2
    flutes=.86+.14*np.cos(v*math.tau*30)
    door=(.20+.36*gauss(x*1.15,(v-.85)*2.6)+.39*gauss(x,(v-.02)*8))*edge*flutes
    # Tapered, ceiling-mounted down-lighters and kick plates.
    cone=(.83*gauss(x/(.08+.8*v),(v-.065)*2.1)+.23*gauss(x*1.6,v*1.6))*edge
    panel=(.35+.34*(.64+.36*np.cos(24*x))+.24*gauss(x*1.25,(y+.64)*5.8))
    panel*=np.where(abs(x)>.975,.19,1)*np.where(abs(y)>.94,.15,1)
    panel*=.91+.09*sat(np.cos(x*math.tau*5))
    louvre=(.19+.65*np.cos(v*math.pi*9)**12)*edge*(.47+.53*gauss(x*1.5,y))
    roof=.49*gauss(x*1.86,(y+.58)*1.67)*edge
    bay=(.48*gauss(x*1.7,(y+.83)*2.1)+.38*gauss(x*1.52,(y-.8)*2.7)+.07)*edge
    sidewash=(.89*gauss(x*2.8,v*1.7)+.11)*edge
    masks=[door,cone,panel,louvre,ground,roof,bay,sidewash]
    arr=np.vstack([np.hstack(masks[:4]),np.hstack(masks[4:])])
    arr=np.rint(255*sat(arr)).astype('uint8')
    return encode(np.stack([np.full_like(arr,255),arr],axis=-1))
def optics():
    y,x=np.mgrid[-1:1:128j,-1:1:128j]
    r=np.sqrt(x*x+y*y)
    a=(.14*np.exp(-4*r)+.34*np.exp(-42*r*r)+.76*np.exp(-355*r*r)+
       .19*np.exp(-abs(y)*96-abs(x)*3.8)+.13*np.exp(-r*11))*(sat(1-r*r)**2)
    a=np.rint(sat(a)*255).astype('uint8')
    return encode(np.stack([np.full_like(a,255),a],axis=-1))
def encode(img):
    h,w,c=img.shape
    return struct.pack('<HHB',w,h,c)+img.tobytes()
batches=defaultdict(list)
counts=Counter()
def sheet(c,u,v,n,mat,tile,tag):
    # V=0 corresponds to the top of a facade.
    pts=np.array([c-u+v,c+u+v,c+u-v,c-u-v])
    uv=(np.array([[0,0],[1,0],[1,1],[0,1]])*.98+[tile%4+.01,tile//4+.01])/[4,2]
    p=np.column_stack([pts,np.tile(n,(4,1)),uv])
    if np.dot(np.cross(pts[1]-pts[0],pts[2]-pts[0]),n)<0:p=p[::-1]
    key=f'Pool{int(np.floor((c[0]+130)/420))+32}_{int(np.floor((c[2]-130)/420))+12}_{mat}'
    batches[key].extend([p[[0,1,2]],p[[0,2,3]]])
    counts[tag]+=1

def panes(c,u,n,w,h,cols,rows,fill):
    # Preserve the steel divisions and stagger lit rooms deterministically.
    dy=h/rows
    dx=w/cols
    for a in range(cols):
        for b in range(rows):
            q=c+u*(a+.5-cols/2)*dx+Y*(b+.5-rows/2)*dy
            if rng.random()>fill: continue
            tint=rng.choice(['Office','Snow','Desk','Dim'],p=[.45,.18,.10,.27])
            sheet(q+n*.04,u*(dx*.483),Y*dy*.463,n,tint,2,'window lights')
def geometry():
    seen=set()
    for d,k,pts,normals in surface():
        if d not in ('Bays','Works','Civic','Farm','Massey','Sanchez','Approach','PadOne'):continue
        for j in np.nonzero(np.isin(k,[8,9,10,24,25,26,28,29,30])&(np.abs(normals[:,1])<.002))[0]:
            tri=pts[j]; slot=int(k[j]);n=normals[j].astype(float)
            n=unit(n);u=unit(np.cross(n,Y))
            c=(tri.max(axis=0)+tri.min(axis=0))*.5
            h=np.ptp(tri[:,1]);w=np.ptp(tri@u)
            # Only rectangular exterior walls and openings.
            if h<2.65 or w<2.45 or w>360:continue
            area=np.linalg.norm(np.cross(tri[1]-tri[0],tri[2]-tri[0]))
            if area<.997*h*w:continue
            key=(d,slot,*c.round(2),*n.round(2))
            if key in seen:continue
            seen.add(key)
            low=c[1]-h/2;top=c[1]+h/2
            if d=='Bays':
                if slot in (28,29) and h>65:
                    # Closed fabric door panels, still readable as fabric.
                    sheet(c+n*.086,u*w*.497,Y*h*.499,n,'Fabric',0,'high doors')
                    for s in [-1,1]:
                        q=c+n*.138+u*s*w*.439
                        sheet(q,u*w*.052,Y*h*.498,n,'Dim',7,'reflected jambs')
                    continue
                if slot==30 and abs(h-3.72)<.1 and top>75:
                    m=max(1,round(w/7.1))
                    for i in range(m):
                        q=c+n*.035+u*w*((i+.5)/m-.5)
                        sheet(q,u*w*.492/m,Y*h*.487,n,'High',3,'louvres')
                    continue
                # The short panels directly over the rollers are separate
                # faces in the surveyed high-bay model. Keep the downlights
                # level across both those faces and their full-height peers.
                header=17.5<w<18.6 and 21<h<28 and top>75
                if slot!=10 or (h<72 and not header):continue
                m=max(1,round(w/11.4))
                for i in range(m):
                    q=c+n*.079+u*w*((i+.5)/m-.5)
                    sheet(q,u*w*.499/m,Y*h*.498,n,'Washed',6,'gate header' if header else 'tall wall spill')
                    dy=min(8.63,(h-7.48)*.5)
                    q[1]=top-7.47-dy
                    sheet(q+n*.038,u*w*.49/m,Y*dy,n,'Rim',1,'roof spill')
                continue
            if d=='Works' and slot in (24,25,26):
                if abs(h-9.57)<.1:
                    panes(c,u,n,w,h,7,3,.83)
                elif abs(h-3.04)<.1 and w>30:
                    panes(c,u,n,w,h,round(w/3.58),1,.94)
                elif h>15 and w>9:
                    panes(c,u,n,w,h,round(w/2.25),4,.74)
                continue
            if slot==28 and 5<h<15:
                sheet(c+n*.083,u*w*.491,Y*h*.491,n,'Rim',0,'loading doors')
                continue
            if slot not in (8,9,10) or h<(3.32 if d=='Civic' else 6) or h>26 or low>-11.1 or w<9:continue
            m=math.ceil(w/14.5)
            tint='Warehouse' if d in ('Civic','Massey','Sanchez','Farm','PadOne','Approach') else 'Work'
            for i in range(m):
                q=c+n*.081+u*w*((i+.5)/m-.5)
                sheet(q,u*w*.494/m,Y*h*.497,n,tint,1,'eave spill')
                if d in ('Civic','Farm','Approach','Sanchez') and i%2==0:
                    q+=n*1.35
                    q[1]=-12.872+rng.uniform(-.01,.01)
                    t='Apron' if (i+m)%3 else 'Amber'
                    a=min(12.5,h*1.68)
                    sheet(q,u*min(11.7,w*.46),n*a,Y,t,4,'work apron')
    d=json.loads((folderdata/'lights.json').read_text())
    for i,(district,x,y,z,a) in enumerate(d['lights']):
        if a<=0 or district=='PadOne' and y>10:continue
        cool='Warm' if i%6==0 else 'Blue' if district=='Bays' or i%3==0 else 'Pearl'
        reach=9.45 if y<-4.25 else 18.5 if district=='Bays' else 22.8
        sheet(np.array([x,-12.84+rng.uniform(-.012,.012),z]),X*reach,Z*reach*.89,Y,cool,4,'lamp spill')
    # Low, warm pools directly underneath selected illuminated rooms.
    # A cell budget avoids summing every trailer window at one point.
    cells=set()
    for row in d['mesh']:
        family=row[0].split('_')[-1]
        if family not in ('Loft','Den'):continue
        for tri in np.load(assets/(row[0]+'.npz'))['tri'][::2]:
            n=tri[0,3:6]
            c=(tri[:,:3].min(0)+tri[:,:3].max(0))*.5
            if abs(n[1])>.02 or not -12.74<c[1]<-8.25 or not -3400<c[0]<-1850:continue
            c=c+n*1.39
            cell=tuple(np.floor(c[[0,2]]/9.4))
            if cell in cells or rng.random()>.55:continue
            cells.add(cell)
            c[1]=-12.882+rng.uniform(-.01,.01)
            u=unit(np.cross(n,Y))
            sheet(c,u*rng.uniform(3.6,6.6),n*rng.uniform(3.7,6.9),Y,
                  'Amber' if family=='Loft' else 'Apron',4,'residential spill')

refs=itertools.count(1)
def new(parent,kind,name,value=None):
    node=ET.SubElement(parent,'Item',{'class':kind,'referent':f'RBXFEED1602{next(refs):024X}'})
    props=ET.SubElement(node,'Properties')
    ET.SubElement(props,'string',name="Name").text=name
    if value is not None: ET.SubElement(props,'string',name="Value").text=value
    return node
def put(parent,name,raw):
    payload=base64.b64encode(zstandard.ZstdCompressor(level=14).compress(raw)).decode('ascii')
    if len(payload)<119000:
        new(parent,'StringValue',name,payload)
    else:
        home=new(parent,'Folder',name)
        for num,i in enumerate(range(0,len(payload),119000)):
            new(home,'StringValue',str(num+1),payload[i:i+119000])
def write():
    geometry()
    doc=ET.Element('root')
    kit=new(doc,'Folder','Exterior')
    put(kit,"FacadeLight",atlas())
    put(kit,"Lens",optics())
    meshes=new(kit,'Folder','Illumination')
    specs=[]
    for name,arr in sorted(batches.items()):
        z=np.array(arr)
        t=z[:,:,:3].reshape(-1,3)
        assert len(z)<20000
        n=np.cross(z[:,1,:3]-z[:,0,:3],z[:,2,:3]-z[:,0,:3])
        assert (np.sum(n*z[:,0,3:6],axis=1)>.00001).all()
        if len(np.unique(t.round(5),axis=0))<6:continue
        if np.ptp(t,axis=0).min()<.02:
            z[0,0,:3]+=.018*z[0,0,3:6]
            z[1,0,:3]=z[0,0,:3]
        size=np.ptp(t,axis=0)*3.5
        if max(size)>2047:raise ValueError((name,size))
        if min(size)<.01:continue
        center=(t.min(axis=0)+t.max(axis=0))*.5
        off=center*3.5
        t[:]=(t-center)*3.5
        specs.append([name,'WorkLight','Surfaces',*np.round(off,5),*np.round(size,5),*np.round(-off,5)])
        counts0=[];blocks=[];inds=[]
        for attr in (z[:,:,:3],z[:,:,3:6],z[:,:,6:]):
            raw=np.ascontiguousarray(attr.reshape(-1,attr.shape[-1]).round(6),dtype='<f4')
            vals,idx=np.unique(raw.view('V'+str(raw.strides[0])).ravel(),return_inverse=True)
            counts0.append(len(vals));blocks.append(vals.tobytes());inds.append(idx)
        assert max(counts0)<65536
        put(meshes,name,struct.pack('<4H',*counts0,len(z))+b''.join(blocks)+np.column_stack(inds).astype('<u2').tobytes())
    new(meshes,'StringValue','Manifest',json.dumps(specs,separators=(',',':')))
    data=ET.tostring(kit,encoding='utf-8')
    (HOME/'Exterior.xml').write_bytes(data)
    print('Light masks',len(specs),len(data),counts)
if __name__=='__main__':write()

