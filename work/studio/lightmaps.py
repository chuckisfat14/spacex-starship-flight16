"""Projected falloff for distant lamps in Studio, registered on the original
civil/topside surfaces. Real lights are switched on near the active camera.
The original map, named buildings, roads and collision model stay intact."""
from nightdata import *
out=folderdata/'spill.json'
def build():
    d=json.loads((folderdata/'lights.json').read_text())
    rng=np.random.default_rng(1626)
    batches={}
    def sheet(c,dx,dz,n,co,tile,tag='P'):
        name=tag+str(90+int(np.floor(c[0]/407)))+'_'+str(10+int(np.floor(c[2]/407)))+'_'+co
        if name not in batches:batches[name]=Mesh(name,'Spill')
        m=batches[name]
        pts=[c-dx-dz,c+dx-dz,c+dx+dz,c-dx+dz]
        uv=(np.array([[0,0],[1,0],[1,1],[0,1]])*.98+[tile+.01,.01])/[4,1]
        points=np.column_stack([pts,np.repeat([n],4,0),uv])
        if np.dot(np.cross(dx,dz),n)<0:points=points[::-1]
        for f in [[0,1,2],[0,2,3]]:m.data.append(points[f])
    def foot(x,z,size,co='Cold',height=-12.89,alpha=1):
        v=rng.uniform(0,2*np.pi)
        h=size*rng.uniform(.88,1.11)
        sheet(VV(x,height+rng.uniform(-.003,.003),z),h*(X*np.cos(v)+Z*np.sin(v)),size*(Z*np.cos(v)-X*np.sin(v)),Y,co,alpha)
    def vv(x,y,z):return np.array([x,y,z])
    VV=vv
    for i,(district,x,y,z,a) in enumerate(d['lights']):
        if a<0:continue
        bay=district=='Bays'
        tall=y>-4.2
        tint='Sodium' if i%6==0 else 'Cold' if bay or i%3==0 else 'Sun'
        width=(12.05 if bay else 15.0) if tall else (4.14 if bay else 7.84)
        foot(x,z,width,tint,alpha=0 if tall else 1)
        if tall and not bay:foot(x,z,width*1.55,tint,alpha=1)
    # Small warm spill cast by the illuminated residences. Each patch follows
    # the position and facing of a specific visible window, in actual metres.
    spots={}
    for row in d['mesh']:
        if row[0].split('_')[-1] not in ['Loft','Den']:continue
        a=np.load(assets/(row[0]+'.npz'))['tri']
        for pts in a[::2]:
            cx,cy,cz=pts[:,:3].mean(axis=0)+pts[0,3:6]*1.375
            if cy>-7.2:continue
            cell=(int(cx/8),int(cz/8))
            if cell in spots or rng.random()>.32:continue
            spots[cell]=1
            foot(cx,cz,rng.uniform(3.1,5.9),'Sodium' if rng.random()>.25 else 'Sun',alpha=1)
    # Illuminated panels follow exact edges of installed doors and cladding.
    # The falloff is strongest at the working floors and lower door tracks.
    seen=set()
    for dist,k,pos,normals in surface():
        if dist not in ('Bays','Works','Civic','Farm','Massey','Sanchez','Approach','PadOne'):continue
        idx=np.where(np.isin(k,[8,9,10,28,29,30])&(np.abs(normals[:,1])<.002))[0]
        for j in idx:
            tri,n,slot=pos[j],normals[j].astype(float),k[j]
            mid=(tri.max(0)+tri.min(0))*.5
            height=np.ptp(tri[:,1])
            width=np.linalg.norm(np.ptp(tri[:,[0,2]],axis=0))
            if width<2.6 or height<4:continue
            bay=dist=='Bays'
            door=(slot==28 or slot==29)
            if bay and height>65 and (door or slot==10):pass
            elif not bay and 7<height<26 and width<80 and mid[1]<1.5 and tri[:,1].min()<-11.8 and (door or slot in (8,9,10)):pass
            else:continue
            key=(slot,*mid.round(1),*n.round(2))
            if key in seen:continue
            seen.add(key)
            base=tri[:,1].min()
            top=tri[:,1].max()
            n/=np.linalg.norm(n)
            horizontal=norm(np.cross(n,Y))
            c=mid+n*.046
            dy=min(26 if bay else 12,height-.02)
            c[1]=base+dy/2+.008
            for u in range(max(1,int(np.ceil(width/14)))):
                count=int(np.ceil(width/14))
                q=c+horizontal*((u+.5)/count-.5)*width
                tint='Alu' if door or rng.random()<.73 else 'Gates'
                sheet(q,horizontal*width*.498/count,Y*dy*.499,n,tint,2,'F')
            if bay and not door and height>78:
                c[1]=top-5.73
                sheet(c+n*.075,horizontal*width*.463,5.58*Y,n,'Louvre',3,'F')
    # Mount apron zones are clipped to the two original deck boundaries.
    for m in (-1,1):
        h=np.deg2rad(33)
        u,v=X*np.cos(h)+Z*np.sin(h),X*np.sin(h)-Z*np.cos(h)
        for i in (-36,-23,-10,10,23,36):
            c=Z*33.5+u*i+v*m*18.62+Y*.066
            sheet(c,u*8.6,v*7.86,Y,'Sun' if i<0 else 'Cold',0)
    # Concentrate reflected light on the loading side of the apron.
    for u0,v0 in [(3,31.1),(17,31.5),(32,30.12)]:
        c=Z*33.5+u*u0+v*v0+Y*.052
        sheet(c,u*11,v*8.55,Y,'Cold',0)
    meta=[]
    for name,m in sorted(batches.items()):
        if len(m.data)<2:continue
        points=np.array(m.data)[:,:,:3].reshape(-1,3)
        if np.ptp(points,axis=0).min()<.024:
            # Widen the bounds within the soft edge. No dummy visible triangle.
            for idx in [0,1]:
                m.data[idx][0,:3]+=m.data[idx][0,3:6]*.028
        if np.ptp(np.array(m.data)[:,:,:3].reshape(-1,3),axis=0).min()<.009:continue
        result=m.export()
        assert max(result[6:9])<2047
        meta.append(result)
    out.write_text(json.dumps(meta,separators=(',',':')))
    print(len(meta),'draw groups',sum(len(m.data)//2 for m in batches.values()),'light fields',len(spots),'residential')
def xml():
    meta=json.loads(out.read_text())
    resolution=128
    y,x=np.mgrid[0:resolution,0:resolution]/(resolution-1)
    y,x=2*y-1,2*x-1
    r2=x*x+y*y
    edge=(1-np.clip(r2,0,1))**2
    a=(.92-.25*r2)*edge
    b=.38*edge
    c=(1-np.abs(x)**2)**2*np.maximum(0,1-(y+.58)**2*.53)**2
    c*=np.maximum(0,np.minimum(1,10*(1-np.abs(y))))
    g=(1-abs(x)**6)*np.exp(-3*y**2)*(.26+.74*(np.cos(y*np.pi*11))**4)
    a=np.concatenate([a,b,c*.70,g*.74],axis=1)
    rgba=np.stack((a*0+255,a*255),axis=2).clip(0,255).astype('uint8')
    Image.fromarray(rgba).save(folderdata/'Irradiance.png')
    buf=struct.pack('<HHB',resolution*4,resolution,2)+rgba.tobytes()
    data=blob('Falloff',buf)
    return meta,data
if __name__=='__main__':build();xml()
