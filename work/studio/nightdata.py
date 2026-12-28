"""Register night lights on existing City26 real geometry."""
from vehicles import *
import collections
def surface():
    dataset=json.loads((p.parent/'starbase/checks/City/L0.json').read_text())
    for row in dataset:
        d=row['name'].split('_')[1]
        data=(lib/'City/L0'/(row['name']+'.mesh')).read_bytes()
        nv,nf=struct.unpack_from('<II',data,17)
        a=np.ndarray((nv,8),dtype='<f4',buffer=data,offset=25,strides=(40,4))
        idx=np.frombuffer(data,dtype='<u4',offset=25+40*nv).reshape((-1,3))
        pos=(a[:,:3]+np.array(row['ctr']))/3.5
        assert np.linalg.norm(np.ptp(a[:,:3],axis=0)-row['size'])<.007
        tex=(a[:,6:]*8).astype(int)
        kind=tex[:,0]+tex[:,1]*8
        normals=a[idx[:,0],3:6]
        yield d,kind[idx[:,0]],pos[idx],normals
if __name__=='__main__':
    data=collections.defaultdict(list)
    lamps=[]
    for d,kind,pos,normal in surface():
        for j,threshold in [(51,-.95),(24,0),(25,0),(26,0),(27,0),(29,0)]:
            sel=(kind==j)&(normal[:,1]<threshold if j==51 else abs(normal[:,1])<.03)
            data[d,j].extend(pos[sel].mean(axis=1))
            if j==51:
                for tri in pos[sel]:
                    c=tri.mean(axis=0)
                    area=np.linalg.norm(np.cross(tri[1]-tri[0],tri[2]-tri[0]))*.5
                    lamps.append((d,*np.round(c,3),round(area,4)))
    print(sorted({d for d,j in data}))
    for k in (24,25,26,27,29,51):print(k,sum(len(data[d,j]) for d,j in data if j==k))
    print(len(lamps),[(i[0],*map(float,i[1:])) for i in lamps[::max(1,len(lamps)//8)]])
    print(collections.Counter(round(float(z[-1]),3) for z in lamps).most_common(12))

folderdata=storage/'night'
folderdata.mkdir(exist_ok=True)
def generate():
    # Sort the two triangles of a face by the midpoint of their common diagonal.
    # The extra render layer follows the actual frames, ledges and soffits.
    lights={};faces={};beacons=[]
    for d,kind,pts,normal in surface():
        sel=np.isin(kind,[24,25,26,27,38,51,61])
        p0=pts[sel]
        ds=np.linalg.norm(np.roll(p0,1,axis=1)-p0,axis=2)
        longest=np.argmax(ds,axis=1)
        center=(p0+np.roll(p0,1,axis=1))[np.arange(len(p0)),longest]*.5
        areas=np.linalg.norm(np.cross(p0[:,1]-p0[:,0],p0[:,2]-p0[:,0]),axis=1)*.5
        for j,n,tri,c,area in zip(kind[sel],normal[sel],p0,center,areas):
            q=tuple(np.round(c,2))
            if j==51:
                if n[1]<-.92 and .09<area<.8 and c[1]>-11.4:
                    lights[q]=(d,*map(float,q),round(float(area),3))
                continue
            if j==61:
                if n[1]>.91 and d=='Bays' and c[1]>76:
                    if not any(np.linalg.norm(c-e)<1.95 for e in beacons):beacons.append(c)
                continue
            if abs(n[1])>.02 or area<.099:continue
            if j==38 and (d not in ('Village','Civic','Residences') or area<.3): continue
            if j==27 and (area>4.5 or c[1]<-12.55):continue
            if j==26 and area>40:continue
            if j in (24,25) and (area>29 or area<.18):continue
            key=(d,j,*q)
            faces.setdefault(key,[]).append((tri,n))
    random=np.random.default_rng(231640)
    batches={}
    for key,arr0 in faces.items():
        d,j,x,y,z=key
        if len(arr0)!=2:continue
        home=j in (27,38)
        if random.uniform()>(.34 if home else .88 if j in (24,26) else .68):continue
        if home:co='Loft' if random.uniform()<.72 else 'Den'
        else:co='White' if random.uniform()<.57 else 'Office'
        name=('W'+str(90+int(np.floor(x/480)))+'_'+str(10+int(np.floor(z/480)))+'_'+co)
        if not name in batches:batches[name]=Mesh(name,'Windows')
        m=batches[name]
        for tri,n in arr0:
            verts=tri+n*(.022 if home else .043)
            m.face(verts,'white',n)
        if not home and random.uniform()<.21:
            pos=np.array([x,y,z])+arr0[0][1]*.95
            lights[tuple(pos)]=(d,*rnd(pos),-.32)
    dumped=[]
    for name,m in sorted(batches.items()):
        if len(m.data)<6:continue
        tri=np.array(m.data)[:,:,:3].reshape((-1,3))
        if np.ptp(tri,axis=0).min()<.024:
            # A single planar bank may only span a few mm.
            extent=tri.mean(axis=0)
            m.box(extent,(.035,.035,.035),'white')
        a=m.export()
        assert max(a[6:9])<2047
        dumped.append(a)
    lights=[v for k,v in sorted(lights.items())]
    data={'mesh':dumped,'lights':lights,'beacons':[rnd(c) for c in beacons]}
    (folderdata/'lights.json').write_text(json.dumps(data,separators=(',',':')))
    print('Windows',len(dumped),sum(len(m.data)//2 for m in batches.values()),'lamps',len(lights),'beacons',len(beacons))
    print('Lights by district',collections.Counter(q[0] for q in lights))
def getxml():
    import lightmaps
    d=json.loads((folderdata/'lights.json').read_text())
    meta=d.pop('mesh')
    patches,mask=lightmaps.xml()
    meta.extend(patches)
    return folder('AfterDark',mask+item('StringValue','Positions',txt('Value',json.dumps(d,separators=(',',':'))))+
        folder('Glazing',item('StringValue','Manifest',txt('Value',json.dumps(meta,separators=(',',':'))))+''.join(blob(n[0],(assets/(n[0]+'.bin')).read_bytes()) for n in meta)))
if __name__=='__main__':generate()


