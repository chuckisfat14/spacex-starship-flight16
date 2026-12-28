from ground_kit import *
from PIL import ImageDraw
from scipy.ndimage import map_coordinates
import zstandard
# Cache binary buffers once for both XML passes. 500 m bins retain geometric
# seams of the mapped surfaces. Source land and OSM geometry remain untouched.
tileSize=500
masks=160
rng=np.random.default_rng(23043)
land=np.load(p/'classes.npy')
gravel=np.isin(land,[50,60])
scrub=np.isin(land,[10,20,95])
water=land==80
dry=ndi.distance_transform_edt(~water)
filt=lambda a:ndi.gaussian_filter(a.astype('f'),.61)
field=filt(1.+scrub.astype('f')-gravel.astype('f'))+.086*rng.standard_normal(water.shape,dtype='f')
# Keep the offshore water colour and original surf strips.
field=np.minimum(field,filt(dry)*1.6-1.92)
def sample(f,x,z):
    return map_coordinates(f,((z+5000)*.1-.5,(x+11000)*.1-.5),order=1,mode='nearest',prefilter=False)
def getmask(lod):
    a=np.repeat(np.repeat(np.where(scrub,3,np.where(gravel,1,2)).astype('u1'),5,axis=0),5,axis=1)
    a[np.repeat(np.repeat((dry<2.1),5,axis=0),5,axis=1)]=0
    slab=Image.fromarray(a).copy();draw=ImageDraw.Draw(slab)
    # Ascending height sorts highway, parking, roof and footpath masks over
    # underlying land cover. Never put plant details on the pad or in ponds.
    tasks=[]
    store=defaultdict(list)
    for (dist,q),t in readcity(lod).items():
        ht=t[:,:,1];y=ht.mean(axis=1)
        ok=(ht.min(axis=1)>-13.044)&(ht.max(axis=1)<-12.78)
        if q in (0,1,2,3,43):ok|=(abs(y-.001)<.0004)|((ht.min(axis=1)<-12.9)&(ht.max(axis=1)>-.1))
        if q in matgrid:
            for triplet in t[ok]:
                pt=triplet.mean(axis=0)
                k=int((pt[0]+11000)//500),int((pt[2]+5000)//500),matgrid[q]
                store[k].append(triplet)
        for j in np.where(ok | ((ht.mean(axis=1)>-12.8)&(ht.mean(axis=1)<1)&(np.ptp(ht,axis=1)<.2)))[0]:
            value=matlist.index(matgrid[q])+1 if ok[j] and q in matgrid else 0
            if q==5 or (not ok[j] and y[j]>-12.57 and q in (12,13,17,23,30,44,45,47,58)):continue
            tasks.append((y[j],value,t[j][:,[0,2]]))
    for _,q,points in sorted(tasks,key=lambda k:k[0]):
        draw.polygon([tuple(k) for k in ((points+[11000,5000])*.5).tolist()],fill=q)
    return slab,store
def terrain(home,r):
    tri,uv=read_mesh(r,home)
    a=tri.reshape(-1,3,3)
    n=round(sqrt(len(a)/2))
    origin=a[0,0]
    lo=np.rint(origin[[0,2]]).astype(int)
    h=a[0::2,:,1].reshape(n,n,3)
    b=a[1::2,:,1].reshape(n,n,3)
    def high(u,v):
        u=u*n;v=v*n
        i=np.minimum(u.astype('i'),n-1);j=np.minimum(v.astype('i'),n-1)
        a0,a1,a2=np.moveaxis(h[j,i],-1,0)
        d0,d1,d2=np.moveaxis(b[j,i],-1,0)
        du=u-i;dv=v-j
        return np.where(du+dv<1,a0+(a2-a0)*du+(a1-a0)*dv,d1+(d0-d1)*(1-du)+(d2-d1)*(1-dv))
    return lo,high,n
def clip(t,p,low,high):
    # Clip at interpolated thresholds. All neighbours share edge points.
    def step(poly,bound,sign):
        if len(poly)==0:return []
        out=[];a=poly[-1];va=sign*(a[3]-bound)
        for b in poly:
            vb=sign*(b[3]-bound)
            if va*vb<0:
                out.append(a+(b-a)*(va/(va-vb)))
            if vb>=0:out.append(b)
            a,va=b,vb
        return out
    inside=(p.min(axis=1)>=low)&(p.max(axis=1)<=high)
    cut=(~inside)&(p.min(axis=1)<high)&(p.max(axis=1)>low)
    fixed=t[inside]
    split=[]
    for poly in np.concatenate((t[cut],p[cut,:,None]),axis=2):
        group=step(step(poly,low,1),high,-1)
        for i in range(2,len(group)):split.append([group[0][:3],group[i-1][:3],group[i][:3]])
    return fixed if not split else np.concatenate((fixed,np.array(split)),axis=0)
def fieldtris(lo,high,n):
    k=2*n if n>=15 else (4*n if n>=8 else 5*n)
    v,u=np.indices((k+1,k+1),dtype='f')/k
    x,z=lo[0]+500*u,lo[1]+500*v
    q=sample(field,x,z)
    if q.max()<-.38:return
    y=high(u,v)
    pts=np.stack((x,y,z),-1).reshape(-1,3)
    a=np.arange(len(pts)).reshape(u.shape)[:-1,:-1].ravel()
    idx=np.stack((a,a+k+1,a+1,a+k+1,a+k+2,a+1),1).reshape(-1,3)
    points=pts[idx];levels=q.ravel()[idx]
    for mat,low,hi in [('Dune',-.38,.51),('Prairie',.51,1.55),('Scrubland',1.55,4)]:
        tri=clip(points,levels,low,hi)
        if len(tri):yield mat,tri
def matpart(mat,tri,coast):
    t=np.array(tri,'f8')
    n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
    valid=n[:,1]>.001
    t=t[valid];n=n[valid]
    if not len(t):return
    t[:,:,1]+=.0026 if coast else .0045
    normal=np.repeat(np.round(n/np.linalg.norm(n,axis=1)[:,None],4),3,axis=0)
    verts=t.reshape(-1,3)
    scale=repeat[matlist.index(mat)]
    uv=verts[:,[0,2]]@np.array([[.96,-.28],[.28,.96]])/scale
    uv-=np.floor(uv.min(axis=0))
    # Match the terrain normals while keeping smooth ground single sided.
    # A small vertical return stabilizes dimensions of zero-height flat lots.
    if np.ptp(verts[:,1])<.022:
        pt=verts[0]
        verts=np.concatenate((verts,[pt,pt+V(.038,0,0),pt+V(0,-.034,0)]))
        normal=np.concatenate((normal,[[0,0,-1]]*3))
        uv=np.concatenate((uv,[[0,0],[.01,0],[0,.01]]))
    pts=verts*3.5
    a=pts.min(axis=0);b=pts.max(axis=0)
    mid=(a+b)/2
    assert max(b-a)<2048.03,(mat,a,b)
    data=[];arrays=[];counts=[]
    for arr in (pts-mid,normal,uv):
        xyz,inv=np.unique(np.round(arr,5).astype('<f4'),axis=0,return_inverse=True)
        data.append(xyz.tobytes())
        arrays.append(inv.ravel());counts.append(len(xyz))
    nface=len(verts)//3
    assert max(counts)<65536 and nface<20000
    fmt=struct.pack('<HHHH',*counts,nface)+b''.join(data)+np.stack(arrays,axis=1).astype('<u2').tobytes()
    return [mat,*packing.rnd(mid),*packing.rnd(b-a),nface],fmt
def makeclumps():
    defs=[]
    rng=np.random.default_rng(161983)
    for s in range(3):
        a=Geo()
        for j in range(11):
            x,z=rng.uniform(-1.2,1.2,2) if j else (0,0)
            for g in range(9):
                angle=(g+.17*rng.normal())*(2*pi/9)
                c=V(x+rng.normal(0,.057),-.044,z+rng.normal(0,.057))
                v=V(cos(angle),0,sin(angle))
                w=V(sin(angle),0,-cos(angle))*(.007+.010*rng.random())
                height=(.101+.147*rng.random())*(1.31 if s==2 else 1 if s else .79)
                d=(rng.random()+.58)*.175
                h=c+Y*(.78*height)+v*d*.35
                tip=c+Y*height*.91+v*d+X*.036
                # Double-sided bent blade, independently tapered towards the tip.
                q=(g+j)%4
                u=(q+.5)*.25
                for pts,uv in [([c-w,c+w,h+w*.55,h-w*.55],[(u-.05,.99),(u+.05,.99),(u+.04,.48),(u-.04,.48)]),
                               ([h-w*.55,h+w*.55,tip],[(u-.04,.48),(u+.04,.48),(u,.02)])]:
                    a.face(pts,None,tex=uv)
                    a.face(pts[::-1],None,tex=uv[::-1])
        # Tussocks are lit like a continuous canopy. Both sides of a paper
        # blade inherit the upward-facing terrain normal, with a little curl.
        for idx,vert in enumerate(a.vertices):
            n=unit(Y+np.array(vert[3:6])*.23)
            a.vertices[idx]=(*vert[:3],*n,*vert[6:])
        defs.append(a.save('Reeds'+str(s),group='GroundSeeds'))
    for s in range(2):
        o=Geo()
        for i in range(7):
            c=V(rng.uniform(-1.16,1.16),-.008,rng.uniform(-1.16,1.16))
            r=rng.uniform(.027,.087)
            last=None
            for k in range(6):
                ax=k*pi*.4
                p0=c+r*V(cos(ax),.0,sin(ax))
                p1=c+r*V(.55*cos(ax),.25+rng.random()*.17,.57*sin(ax))
                if k==0:initial=(p0,p1)
                if k==5:p0,p1=initial
                f=(.12+i*.25)%1
                if last:
                    o.face([last[0],last[1],p1,p0],None,tex=[(f,.92),(f+.02,.47),(f+.015,.52),(f-.01,.84)])
                    o.face([c+Y*r*.51,p1,last[1]],None,tex=[(f,.22),(f+.01,.42),(f-.01,.43)])
                last=(p0,p1)
        defs.append(o.save('Shale'+str(s),group='GroundSeeds'))
    (p/'GroundSeeds.json').write_text(json.dumps(defs))
    y=np.linspace(1,.58,32)[:,None,None]
    colors=np.ones((32,32,3))*y*np.repeat([[154,158,82],[193,168,97],[191,186,99],[126,146,72]],8,axis=0)
    Image.fromarray(colors.astype('u1')).save(folderG/'Tip.png')
    shale=rng.normal(0,12,(32,32,1))+[183,167,147]
    Image.fromarray(np.clip(shale,0,255).astype('u1')).save(folderG/'Stone.png')
def generate(lod):
    name='Banks' if lod else 'Coast'
    folder=folderG/name
    folder.mkdir(exist_ok=True)
    mask,city=getmask(lod)
    print('footprints',name,len(city),flush=True)
    desc=[]
    def district(mat,t,key):
        d=np.ptp(t.reshape(-1,3),axis=0)
        if max(d)*3.5>2047.9:
            assert len(t)>1,(mat,key,d)
            order=np.argsort(t.mean(axis=1)[:,np.argmax(d)])
            for j,sub in enumerate(np.array_split(t[order],2)):district(mat,sub,key+str(j))
        else:
            meta,binary=matpart(mat,t,False)
            desc.append([key,*meta]);(folder/key).write_bytes(binary)
    for (i,j,mat),t in city.items():
        district(mat,np.array(t),f'C{i:02}{j:02}{mat}')
    for rec in rows(name):
        lo,high,n=terrain(name,rec)
        i,j=(lo+[11000,5000])//500
        present=False
        for mat,t in fieldtris(lo,high,n):
            res=matpart(mat,t,True)
            if not res:continue
            meta,binary=res
            key=f'U{i:02}{j:02}{mat}'
            desc.append([key,*meta]);(folder/key).write_bytes(binary)
            present=True
        if present or any((i,j,q) in city for q in matlist):
            xx,yy=i*250,j*250
            q=np.array(mask.crop((xx,yy,xx+250,yy+250)).resize((masks,masks),Image.Resampling.NEAREST))
            v,u=(np.indices(q.shape)+.5)/masks
            ht=high(u,v)
            z=np.rint((ht+13.046)*100).clip(-32000,32000).astype('<i2')
            # Disable vegetation on boundaries of water, hardstand and roads.
            m=(q==0)|(q>5)
            q[ndi.minimum_filter((~m).astype('u1'),size=3)==0]=0
            (folder/f'G{i:02}{j:02}').write_bytes(q.tobytes()+z.tobytes())
    (folder/'lots.json').write_text(json.dumps(desc,separators=(',',':')))
    print(name,len(desc),sum(c[-1] for c in desc),'triangles',flush=True)
if __name__=='__main__':
    makeclumps()
    for lod in [0,1]:generate(lod)

