"""Compile shared contact volumes and both authored vehicle silhouettes into static Luau data."""
import sys, math, json
from pathlib import Path
from collections import defaultdict,Counter
W=Path(__file__).resolve().parent
P=W.parents[1]/'studio'
sys.path.insert(0,str(P))
from place import *
def read(q):return json.loads(q.read_text())
native=rows('DF')
portable=rows('EF')
assert {(r['name'],r['zone'],r['yaw']) for r in native}=={(r['name'],r['zone'],r['yaw']) for r in portable}
assert len(native)==len({r['zone'] for r in native})
proxies=read(W/'proxies.json')
zones=[r['zone'] for r in native if not r['zone'].startswith('Shard')]
slots=sorted({r[1] for r in proxies})
groups={r['zone']:r for r in native}
lo=defaultdict(list);hi=defaultdict(list)
def shape(pts,radius):
    return [[*p,radius] for p in pts]
def ring(y,xz,r,n=16):
    return [[math.cos(a*math.tau/n)*xz,y,math.sin(a*math.tau/n)*xz,r] for a in range(n)]
def line(q,a,b,r,step):
    v=np.array(b)-np.array(a)
    n=max(1,math.ceil(np.linalg.norm(v)/step))
    for p in np.linspace(a,b,n+1):q.append([*p,r])
def hull(ship):
    spheres=[]
    if ship:
        # The last 48 studs taper through the actual eight Ship nose proxy sections.
        for y in np.linspace(15.82,133.7,25):spheres.append([0,y,0,15.82])
        spheres+=ring(3.87,11.97,3.87,16)
        for y,r in [(138.,15.69),(142.4,15.38),(146.,14.92),(150.,14.14),(154.,13.22),(157.6,12.18),(160.4,11.3),(163.,10.37),(166.,9.12),(169.,7.78),(171.5,6.62),(174.,5.3),(176.,4.24),(178.,3.11),(179.7,2.03),(181.38,.97)]:
            spheres.append([0,y,0,r])
        # Wing perimeter and interior. Points track the swept trapezoids in SC.json.
        for side in (-1,1):
            def p(x,y,z):return [side*x,y,z]
            line(spheres,p(27.9,1.30,-.48),p(27.9,25.,-.48),1.12,2.35)
            line(spheres,p(16.7,1.4,-.42),p(26.7,1.4,-.44),1.24,2.2)
            line(spheres,p(27.5,25.65,-.53),p(16.82,43.36,-.38),1.24,2.4)
            line(spheres,p(22.,3.,-.58),p(22.,31.6,-.58),2.,4.45)
            line(spheres,p(16.74,4.,-.36),p(16.74,44.,-.36),1.59,3.55)
            line(spheres,p(24.02,145.88,-6.22),p(24.02,152.05,-6.35),.99,2.17)
            line(spheres,p(23.64,152.17,-6.35),p(10.02,167.82,-2.82),1.01,2.45)
            line(spheres,p(15.4,148.35,-3.66),p(23.4,146.,-5.95),1.,2.14)
            line(spheres,p(15.45,157.8,-3.98),p(19.75,150.,-4.9),1.66,2.95)
            spheres.append([16.35*side,137.38,-.22,1.2])
    else:
        for y in np.linspace(25.0,230.,39):spheres.append([0,y,0,15.82 if y>27 else 16.24])
        spheres+=ring(21.0,11.9,4.38,14)
        spheres+=ring(13.6,13.36,2.97,20)
        spheres+=ring(242.24,11.87,4.51,16)
        spheres+=ring(250.67,13.47,2.38,24)
        # Real ring of engine bells. Keep axial and annular clearance at the open interstage.
        for rec in rows('BC'):
            if 'Outer' in rec['name']:
                x,y,z=rec['ctr']
                spheres.append([x,2.29,z,2.28])
                spheres.append([x,7.68,z,2.27])
        for sign in (1,-1):
            for side in (-4.68,0,4.68):
                line(spheres,[sign*21.,229.1,side],[sign*29.08,229.1,side],1.31,2.49)
            line(spheres,[17.37*sign,227.,0],[19.45*sign,229.,0],1.19,2.)
        for side in (-4.68,0,4.68):line(spheres,[side,229.1,21.],[side,229.1,29.08],1.31,2.49)
        for sign in (-1,1):
            line(spheres,[sign*15.32,22.,9.08],[sign*15.32,97.,9.08],2.83,6.1)
            line(spheres,[sign*6.0,22.,-16.8],[sign*6.0,127.8,-16.8],2.35,5.7)
    return spheres
def fmt(n):
    if isinstance(n,str):return json.dumps(n)
    t=f'{float(n):.4f}'.rstrip('0').rstrip('.')
    if t in ('','-0'):return '0'
    if t.startswith('0.'):return t[1:]
    if t.startswith('-0.'):return '-'+t[2:]
    return t
def row(t):
    return '{'+','.join(fmt(q) for q in t)+'},'
lines=['-- Auto-built from the tower launch pose and the Ship/Booster collision shapes. All distances in studs.',
       '-- Cells store name and yaw. Each proxy stores a cell, surface, centre, half-size, X and Y axes.',
       'return {','cells={']
for z in zones:lines.append(row([z,groups[z]['yaw']]))
lines.extend(['},','surfaces={'+','.join(fmt(k) for k in slots)+'},','boxes={'])
for zone,slot,pos,half,u,v in proxies:
    assert zone in zones
    assert abs(np.dot(u,v))<1e-4
    lines.append(row([zones.index(zone)+1,slots.index(slot)+1,*pos,*half,*u,*v]))
lines.append('},')
stats={}
for kind in ['S','B']:
    a=hull(kind=='S')
    stats[kind]=len(a)
    lines.append(kind+'={')
    for q in a:lines.append(row(q))
    lines.append('},')
from support import compile_support
lines.extend(compile_support(native,portable,lib))
lines.append('}')
s='\n'.join(lines)+'\n'
(W/'map_report.json').write_text(json.dumps(dict(bytes=len(s),sectors=len(zones),samples=stats,proxy_counts=Counter(q[1] for q in proxies)),indent=2))
assert len(s)<197000,len(s)
(P/'TowerMap.luau').write_text(s,encoding='ascii',newline='\n')
print('TowerMap',len(s),'bytes',len(zones),'zones',len(proxies),'boxes',stats)
print('untouched',set(zones)-set(k[0] for k in proxies))
