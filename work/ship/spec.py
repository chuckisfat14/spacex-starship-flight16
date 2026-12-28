from math import *
from pathlib import Path
W=Path(__file__).resolve().parent
O=W.parent.parent/'outputs'/'Ship43'
T=O/'Textures'
B=W/'stages'
H=52.10
R=4.5
PITCH=1.83
START=PITCH*21
TIP=.74
RAD=((H-TIP-START)**2+R*R-TIP*TIP)/(2*(R-TIP))
SEAT=38.55
AFT=8.27
FWD=7.13
JOIN=START+(H-TIP-START)*RAD/(RAD-TIP)
NOSE=[START,40.15,41.95,43.80,45.65,47.52,49.32,50.71,52.1]
FACES=['NoseRoot','Shoulder','Flare','Mid','Upper','CapBase','Cap','Apex']
LEVELS=['Scale and silhouette','Cylindrical hull','Ogive and crown','Control surfaces','Thermal protection','Skirt and engine bay','Six Raptor 3 assemblies','Exterior fittings and markings','Distance models','Breakup library','Assembly and export']
def radius(z):
    if z<=START:return R
    if z>JOIN:return sqrt(max(TIP*TIP-(z-H+TIP)**2,0.))
    return sqrt(max(RAD**2-(z-START)**2,0.))+R-RAD
def pos(a,z,r=None):
    if r is None:r=radius(z)
    return (sin(a)*r,-cos(a)*r,z)
def lerp(a,b,t):return a+(b-a)*t
def arc(a,b,n):return [lerp(a,b,i/n) for i in range(n+1)]
def fwdx(z):return 4.405-.278*(z-42.13)
def fwdy(z):return 1.04-.0425*(z-42.13)
def blade(fw):
    if fw:return [(fwdx(42.13),42.13),(FWD,41.39),(FWD,43.48),(fwdx(48.25),48.25)]
    return [(5.015,.045),(AFT,.045),(AFT,7.25),(5.015,12.63)]
def panel_y(fw,x,z):
    if fw:return fwdy(z)+.275*(x-fwdx(z))
    return .07+.026*(x-5.015)
def hinge(fw,s,t):
    z=lerp(42.13,48.25,t) if fw else lerp(.045,12.63,t)
    return (s*(fwdx(z) if fw else 5.015),fwdy(z) if fw else .07,z)
def hull_id(i):return f'S43_B{i:02}_'+('Skirt' if i<=2 else 'Aft' if i<=4 else 'Lower' if i<=11 else 'Common' if i<=14 else 'Upper' if i<=18 else 'Payload')
def nose_id(i):return f'S43_N{i+1:02}_{FACES[i]}'
def getside(s):return 'L' if s<0 else 'R'
def flap_id(fw,s):return 'S43_'+('Forward' if fw else 'Aft')+'Flap_'+getside(s)
def zone(i):return '06_Skirt' if i<=2 else '02_Hull'
def vers(i):return B/f'{i:02}.blend'
def area(poly):return sum(x*b-y*a for (x,y),(a,b) in zip(poly,poly[1:]+poly[:1]))*.5
def spectrum():
    return dict(height=H,diameter=R*2,studs_per_metre=3.5,barrel_top=START,estimated_profile_radius=RAD,crown_radius=TIP,nose_stations=NOSE,catch_x=[-4.82,4.82],catch_z=SEAT,qd=[0,4.7,4.1],forward=blade(True),aft=blade(False))

