"""Offline checks against actual XML streams, current motion keys and projection.
This reads the build inputs and writes only work/orbit/QA/check.json.
"""
import hashlib,base64,json,time,re,xml.etree.ElementTree as ET
from review import *
import assets
from scipy.interpolate import CubicHermiteSpline
from scipy.spatial import ConvexHull
def ship():
    st=HERE.parent/'studio'
    chunks=[]
    for obj in json.loads((st/'S0.json').read_text()):
        raw=(st/'Flight16_Stack'/'S0'/(obj['name']+'.mesh')).read_bytes()
        n=int.from_bytes(raw[17:21],'little')
        positions=np.frombuffer(raw,offset=25,dtype='<f4',count=n*10).reshape(n,10)[:,:3]
        chunks.append(positions+np.array(obj['ctr']))
    vertices=np.concatenate(chunks)-np.array([0,91.175,0])
    support=vertices[ConvexHull(vertices).vertices]
    return len(vertices),support
def streamTests():
    xml=assets.xml()
    doc=ET.fromstring(xml)
    refs=[k.attrib['referent'] for k in doc.iter('Item')]
    assert len(set(refs))==len(refs)
    maps={}
    sizes=[]
    sourcebytes=0
    def prop(a,key): return a.find('Properties').find("*[@name='"+key+"']").text
    for a in doc.findall('Item'):
        k=prop(a,'Name')
        chunks=[prop(i,'Value') for i in sorted(a.findall('Item'),key=lambda v:int(prop(v,'Name')))] if a.attrib['class']=='Folder' else [prop(a,'Value')]
        assert max(map(len,chunks))<=128000 and k not in maps
        data=base64.b64decode(''.join(chunks),validate=True)
        assert data==(cache/(k+'.zst')).read_bytes()
        sourcebytes+=len(data)
        raw=zstd.ZstdDecompressor().decompress(data)
        if k[1:].isdigit():
            n=1024 if k[0]=='T' else 512
            assert len(raw)==1024+n*n
            q=np.frombuffer(raw,dtype='u1')
            rgba=q[:1024].reshape(256,4)[q[1024:]].reshape(n,n,4)
            if k[0]=='T': assert np.min(rgba[...,3])==255
            else: assert np.max(rgba[...,3])<=88
            pixels=rgba.tobytes()
            stripe=512*1024
            chunks=[zstd.ZstdCompressor(level=1).compress(pixels[j:j+stripe]) for j in range(0,len(pixels),stripe)]
            assert len(chunks)==(8 if n==1024 else 2)
            assert b''.join(zstd.ZstdDecompressor().decompress(v) for v in chunks)==pixels
            sizes.append(sum(map(len,chunks)))
            maps[k]=rgba
        else:
            assert len(raw)==(512 if k in {'Sun','Boca','Heat'} else 256)**2*4
            maps[k]=None
    assert len(maps)==2*N+6
    errors=[]
    seams=[]
    for i in range(N):
        raw=np.load(cache/f'R{i:02d}.npz')
        errs,edge=[],[]
        for name,source,border in [('T','low',4),('C','high',2)]:
            x=maps[name+f'{i:02d}']
            y=maps[name+f'{(i+1)%N:02d}']
            original=raw[source]
            errs.append(float(np.mean(abs(x[:,:,:original.shape[-1]].astype('f4')-original))))
            def weighted(z):
                a=z[...,3:].astype('f4')/255.
                return z[...,:3]*a
            edge.append(float(np.mean(abs(weighted(x[:,-2*border:])-weighted(y[:,:2*border])))))
        errors.append(errs)
        seams.append(edge)
    return dict(xml_bytes=len(xml),map_bytes=sourcebytes,map_count=len(maps),unique_objects=len(refs),
        compressed_cpu_l1=sum(sizes),staging_bytes=5*1024**2,editable_image_bytes=4*(4*(1024**2+512**2)+3*256**2+3*512**2+2*128**2+8**2),
        max_mean_map_error_8bit_ground_cloud=np.max(errors,axis=0).tolist(),max_mean_overlap_error_8bit_ground_cloud=np.max(seams,axis=0).tolist())
def getcurve(name):
    data=(HERE.parent/'studio'/'Recovery.luau').read_text(encoding='utf8')
    body=data.split('local '+name+'={')[1].split('\n}')[0]
    knots=np.array([[float(x.strip()) for x in q.split(',')] for q in re.findall(r'{([^{}]+)}',body)])
    return CubicHermiteSpline(knots[:,0],knots[:,1],knots[:,2])
def poses(positions):
    phase=getcurve('lap')
    altitude=getcurve('heights')
    visits=set()
    dist=1e8
    fov=[1e8,0]
    coverage=[]
    margins=[]
    rows=[]
    for t in np.linspace(44,191,1471):
        p,alt=float(phase(t)),float(altitude(t))
        attitude=sat(p)
        assert np.max(np.abs(attitude.T@attitude-np.eye(3)))<1e-8
        assert np.linalg.det(attitude)>.9999999
        for ext in (False,True):
            frame=pose(p,ext,alt)
            if ext:fov=[min(fov[0],frame['view']),max(fov[1],frame['view'])]
            eye=np.array(frame['localEye'])
            view=np.array(frame['cam'])[2]
            heading=norm(view-upvec*view[1])
            real=frame['visual']*R/6371
            room=max(128.,163+53*ramp(p,.90,.955)+eye[1])
            height=max(real,room)
            expected=math.acos(R/(R+real))
            actual=math.acos(R/(R+height))
            corr=expected-actual
            tilted=upvec*cos(corr)+heading*sin(corr)
            origin=eye-tilted*(R+height)
            # A ray down by the intended angular dip should graze the Earth.
            tangent=heading*cos(expected)-upvec*sin(expected)
            assert abs(np.linalg.norm(np.cross(tangent,eye-origin))-R)<1e-6
            d=positions@attitude.T-eye
            # A linear support bound covers the interior of the convex hull
            # as well as the entire S0 mesh. Positive means no clipping.
            margin=d@tilted+height-R*5.25/6371
            dist=min(dist,float(margin.min()))
            assert np.min(margin)>0
            if ext:
                x,y,z=(d@np.array(frame['cam']).T).T
                half=z*math.tan(rad(frame['view']/2))
                margins.append([1-np.max(np.abs(x)/(half*(w/h))),1-np.max(np.abs(y)/half)])
                assert min(margins[-1])>0
            assert math.sqrt((R+height)**2-R**2)<1900
            run=p*N
            i=math.floor(run)
            nearest=(1.5+min(run-i,i+1-run))*math.tau/N
            coverage.append([math.degrees(nearest-actual),math.degrees(latLimit-actual)])
            assert actual<min(latLimit,nearest)
            visits.add(i%N)
            rows.append(t)
    assert len(visits)==N
    assert np.max(abs(sat(.88)[:,1]-np.array([-1,0,0])))<1e-8
    assert sat(.96)[0,2]>.6 and sat(.96)[1,2]<-.68
    return dict(phase_pose_samples=len(rows),surface_clearance_studs=dist,exterior_vfov_min_max=fov,
       min_coverage_margin_in_degrees_along_cross=np.min(coverage,axis=0).tolist(),visited_sectors=len(visits),
       min_viewport_horizontal_vertical_edge_margin_in_frame_fractions=(np.min(margins,axis=0)*.5).tolist())
def ground(positions):
    st=HERE.parent/'studio'
    radius=float(np.max(np.linalg.norm(positions,axis=1)))
    rows=[]
    for path in sorted(list(st.glob('rideS*.json'))+list(st.glob('cv[024]_*.json'))):
        try:shot=json.loads(path.read_text())
        except (ValueError,OSError):continue
        t=shot.get('Time',0)
        if not (25<=t<44 or 191<=t<207) or not shot.get('SRoot') or not shot.get('SDir'):continue
        eye=np.array(shot['Eye'])
        if eye[1]/1000<2.8:continue
        center=np.array(shot['SRoot'])+np.array(shot['SDir'])*26.05
        d=(center-eye)*3.5
        clearance=120-d[1]
        target=180+6*eye[1]/1000
        depth=max(clearance,target)+12*max(0,1-abs(clearance-target)/48)**2
        offset=np.linalg.norm((eye-[0,0,33.5])*[1,0,1])*(1800/96000)
        edge=math.hypot(offset+.34*1800,depth)
        margin=[depth+d[1]-radius,990-np.linalg.norm(d)-radius,990-edge]
        assert min(margin)>0,(path,margin)
        rows.append(margin)
    return dict(ground_camera_samples=len(rows),ground_clearance_studs_minimum_land_sky_texture=np.min(rows,axis=0).tolist()) if rows else {}
def windowTest():
    slots={i%4:i%N for i in range(-1,3)}
    forward=np.linspace(0,1,2501)
    rng=np.random.default_rng(4316)
    order=np.concatenate([forward,forward[::-1],rng.random(5500)])
    changes=[]
    for p in order:
        k=math.floor(N*p)
        desired=[j%N for j in range(k-1,k+3)]
        writes=0
        for j in desired:
            if slots[j%4]!=j:
                slots[j%4]=j
                writes+=1
        assert set(slots.values())==set(desired)
        changes.append(writes)
    assert sum(changes[:len(forward)])==N and max(changes[:len(forward)*2])==1
    return dict(pool_samples=len(order),updates_per_continuous_lap=N,peak_changes_per_random_seek=max(changes))
def plasmaTest():
    v,u=np.indices((13,45))/np.array([12,44])[:,None,None]
    y=154-u*227
    aft=1-ramp(y,8,56)
    swell=.3+.7*ramp(u,0,.48)
    x=16.53+2.5*u+aft*8.7+v*12*swell+v*v*4
    x+=63*(1+.65*v)*np.maximum(0.,u-.56)*ramp(u,.56,.617)
    z=8-v*(38+u*24)-.11*np.maximum(-y,0)
    extrema=[]
    for side in [-1,1]:
        pts=np.stack([x*side,y-91.175,z],axis=-1).reshape(-1,3)
        for dx in [-.63,.63]:
            for run in [0,1]:
                extrema.append(pts+np.array([side*(dx+1.65*run),-26*run,-12*run]))
    wake=np.vstack(extrema)
    hull=wake[ConvexHull(wake).vertices]
    lap=getcurve('lap');heights=getcurve('heights')
    coverage=[]
    for t in np.linspace(181,189,401):
        p,h=float(lap(t)),float(heights(t))
        if h>=111 or h<=33 or p<=.96:continue
        for ext in (True,False):
            frame=pose(p,ext,h)
            eye=np.array(frame['localEye'])
            view=np.array(frame['cam'])[2]
            heading=norm(view-upvec*view[1])
            visual=frame['visual']*R/6371
            height=max(visual,128.,163+53*ramp(p,.90,.955)+eye[1])
            corr=math.acos(R/(R+visual))-math.acos(R/(R+height))
            axis=upvec*cos(corr)+heading*sin(corr)
            d=hull@sat(p).T-eye
            clearance=d@axis+height-R*5.25/6371
            coverage.append(float(np.min(clearance)))
    assert min(coverage)>0,min(coverage)
    return dict(wake_pose_samples=len(coverage),wake_clearance_studs=min(coverage))
def exhaustTest():
    packed=zstd.ZstdDecompressor().decompress((cache/'Jet.zst').read_bytes())
    image=np.frombuffer(packed,dtype='u1').reshape(256,256,4)
    code=(HERE.parent/'studio'/'Orbit.luau').read_text(encoding='utf8')
    match=re.search(r'throat,tail=(\d+)/256,(\d+)/256',code)
    throat,tail=[int(v)/256 for v in match.groups()]
    def peak(u,n):
        layer=image[:,:,3].reshape(n,256//n,n,256//n).mean(axis=(1,3))
        x=u*n-.5
        i=int(np.floor(x))
        t=x-i
        return float(np.max((1-t)*layer[:,i%n]+t*layer[:,(i+1)%n]))
    sizes=[256,128,64,32,16]
    ends=[peak(tail,n) for n in sizes]
    assert min(peak(throat,n) for n in sizes)>120
    assert max(ends)<1
    return dict(jet_mip_sizes=sizes,tail_peak_opacity_8bit=ends)
if __name__=='__main__':
    count,vertices=ship()
    out=dict(ship_vertices=count,convex_support_points=len(vertices))
    out.update({**streamTests(),**poses(vertices),**windowTest(),**ground(vertices),**plasmaTest(),**exhaustTest()})
    out['digest_luau']=hashlib.sha256((HERE.parent/'studio'/'Orbit.luau').read_bytes()).hexdigest()
    print(json.dumps(out,indent=2))
    (HERE/'QA'/'check.json').write_text(json.dumps(out,indent=2)+'\n')
