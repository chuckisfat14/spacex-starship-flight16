from route import *
from scipy.ndimage import gaussian_filter1d
def export(path):
    spec=[]
    for d,x,y,h,k in path:
        spec.append('{%.3f,%.3f,%.3f,%.4f,%.3f},'%(d,x,-y,h,np.pi-k))
    (p/'Road.luau').write_text("""-- Route in metres. Station, east, south, apron elevation, tangent yaw (rad).
-- Road alignments derived from OpenStreetMap contributors (ODbL) https://www.openstreetmap.org/copyright
-- The yard paths are specific to the reconstructed scenery.
return {
"""+'\n'.join(spec)+'\n}\n',encoding='utf8')
def pad(u,v):
    a=np.deg2rad(33)
    return [math.cos(a)*u+math.sin(a)*v,-33.5-math.sin(a)*u+math.cos(a)*v]
def dist(xy):
    return np.r_[0,np.linalg.norm(np.diff(xy,axis=0),axis=1).cumsum()]
def track(pts):
    s=dist(pts)
    points=np.array(pts)[np.r_[True,np.diff(s)>.5]]
    def soften(a):
        out=[a[0]]
        for i in range(1,len(a)-1):
            left,middle,right=a[i-1:i+2]
            take=lambda p:middle+(p-middle)*min(.36,11/np.linalg.norm(p-middle))
            out.extend([take(left),take(right)])
        return np.vstack(out+[a[-1]])
    positions=soften(soften(points))
    raw=np.array(positions)
    s=dist(raw)
    dx=CubicSpline(s,raw,axis=0)
    t=np.linspace(0,s[-1],int(s[-1]*3))
    sample=dx(t)
    sample=gaussian_filter1d(sample,sigma=7.5,axis=0,mode='mirror')
    sample[:34]=dx(t[:34])
    sample[-34:]=dx(t[-34:])
    return sample
def test(pts):
    whole=LineString(pts)
    issues=[]
    for n,d,q,z in objects:
        if z<-12.8 or n in ['PadSlab','Road','TransportRamp','Bank','Ramp','Walkway']:continue
        poly=Polygon(q)
        nearest=whole.distance(poly)
        if nearest<6.58:issues.append([round(nearest,2),n,d,tuple(map(int,q.mean(axis=0).round())),round(z,2)])
    print('possible conflicts',len(issues),sorted(issues)[:16])
def apron_height(pts):
    # The SH4 access road doubles back beside the ramp. After the first exit
    # the same longitudinal coordinates describe level pavement, not a climb.
    angle=np.deg2rad(33)
    u=np.cos(angle)*pts[:,0]-np.sin(angle)*(pts[:,1]+33.5)
    exit_index=np.flatnonzero(u>=110)[0]
    z=np.full(len(pts),-12.97)
    z[:exit_index]=.015-12.96*np.clip((u[:exit_index]-45)/65,0,1)
    z[z< -12.914]=-12.97
    assert np.all(np.diff(z)<=1e-8), 'Unexpected uphill leg on the outbound ramp'
    return z

def build():
    # Keep the full twin trailer clear of the east feed tray and vault.
    # Align with the 14 m apron ramp after the last pair of axles clears.
    btr=pad(3.785,32.58)
    raw=[btr,pad(15,32.58),pad(22,32.34),pad(34,30.46),pad(42,30),pad(52,30),pad(110,30),(117.5,-61),(122,-52),(121,-34),(116,-16),*way(904006523)[2::-1],*way(1286526317)[-2::-1],
         *way(697324661)[54::-1],*way(1488562833)[-2::-1],*way(1436120303)[-2::-1],*way(1436120304)[-2::-1],
         *way(140641138)[-2:20:-1],*way(460952428)[-2::-1],(-3153,-1222.7),(-3153,-1205.3),(-3097.3,-1149),(-3091,-1145),(-3084,-1145),(-3048.7,-1126.7),(-3034,-1126.7),(-3010,-1149),(-3006.1,-1153.5),(-3006.6,-1159.2)]
    a=track(raw);d=dist(a)
    # Keep the wheel packs away from the lift on the inside bend and from parked cars.
    a+=np.exp(-((d-336.63)/10)**2)[:,None]*[2.45,1.61]
    a+=np.exp(-((d-311.63)/10)**2)[:,None]*[-.62,-.69]
    a+=(.5*(np.tanh((d-2550)/36)-np.tanh((d-2950)/32)))[:,None]*[.40,-1.20]
    d=dist(a)
    t=np.r_[np.arange(0,355,1.4),np.arange(355,d[-1]-520,6.75),np.arange(d[-1]-520,d[-1]-1.3,1.7),d[-1]]
    path=CubicSpline(d,a,axis=0)
    pts=path(t)
    test(pts)
    yaw=np.unwrap(np.arctan2(*path(t,1).T))
    z=apron_height(pts)
    final=np.column_stack((t,pts,z,yaw))
    export(final)
    diagrams(pts)
    print('D, P, initial yaw',d[-1],len(pts),yaw[0])
    print('turn/arrival stations', [(an,int(d[np.argmin(np.linalg.norm(a-an,axis=1))])) for an in [(118,-61),(-74,125),(-2600,-1070),(-2952,-1418),(-3153,-1210),(-3006,-1159)]])
    print('minimum bend radius',1/max(abs(np.gradient(yaw,t))))
    np.save("transit.npy",final)
if __name__=='__main__':build()
