"""Rollout fit for S43. Anchors in metres, angular choice under tower on +Y."""
from forge import *
from ceramics import ribbon,Batch,rect,hexuv,W0,P
from flaps import panelpoint
FX='08_Exterior'
PANELREF='F2 F1 P4 E1'
DOOR='S43_PayloadDoor'
QD='S43_Umbilical'
def race_id(s):return 'S43_Raceway_'+getside(s)
def seat_id(s):return 'S43_Catch_'+getside(s)
def hollow_patch(a,z,m,width,height,rad,d0,d1,k,level=0):
    n=(7 if level==0 else 4)
    count=max(1,ceil(width/(.28 if not level else .51)))
    def edge(x):
        j=max(0.,abs(x)-width*.5+rad)
        return height*.5-rad+sqrt(max(0,rad*rad-j*j))
    us=arc(-width/2+rad,width/2-rad,count)
    us=[-width/2+rad-rad*cos(t) for t in arc(0,pi/2,n)[:-1]]+us+[width/2-rad+rad*sin(t) for t in arc(0,pi/2,n)[1:]]
    def fn(x,v,d):
        return skin(a+x/R,z+v*edge(x),d)
    # The shorter vertical sides still have finite width.
    ribbon(m,fn,us,[-1.,1.],(d0,d1),k)
def door_mesh(level=0,collision=False):
    m=Mesh(COL if collision else TRIM)
    # Rounded-corner opening, not the outline of a flat rectangular hatch.
    if collision:hollow_patch(pi,35.23,m,8.68,1.033,.417,-.052,.061,0,1)
    else:
        hollow_patch(pi,35.23,m,8.92,1.099,.472,-.019,.018,FOIL,level)
        hollow_patch(pi,35.23,m,8.72,.965,.417,.006,.024,RUBBER,level)
        hollow_patch(pi,35.23,m,8.65,.897,.38,.021,.035,PANEL,level)
        if not level:hollow_patch(pi,35.23,m,8.58,.842,.36,.026,.041,SATIN,level)
    return m
def doorhardware():
    m=Mesh()
    for s in [-1,1]:
        for i in range(108):
            a=pi+lerp(-.89,.89,i/107)
            p=Vec(pos(a,35.23+s*.52,R+.018))
            m.rod(p-az(a)*.004,p+az(a)*.009,.013,GRAPHITE,6,smooth=False)
        for i in range(15):
            a=pi+s*(4.03+.395*cos(lerp(-1.57,1.57,i/14)))/R
            p=Vec(pos(a,35.23+.47*sin(lerp(-1.57,1.57,i/14)),R+.018))
            m.rod(p-az(a)*.005,p+az(a)*.007,.014,BRIGHT,6)
        for i in range(32):
            a=pi+s*lerp(.035,.85,i/31)
            p=Vec(pos(a,34.53,R+.004))
            m.box(p,(.014,.103,.014),PANEL,axes(a))
    return m
def sqd(level=0,collision=False):
    m=Mesh(COL if collision else TRIM)
    if collision:
        m.box((0,4.514,4.10),(2.07,.372,1.364))
        return m
    ax=(-X,Z,Y)
    m.plate((0,4.418,4.10),2.109,1.506,.218,PANEL,.102,ax,4)
    for s in [-1,1]:
        x=.593*s
        m.plate((x,4.536,4.10),.917,1.293,.11,FOIL,.077,ax,3)
        m.plate((x,4.592,4.10),.886,1.242,.031,GRAPHITE,.052,ax,3)
        m.plate((x,4.617,4.10),.845,1.2,.041,SATIN,.035,ax,3)
        p=Vec((x,4.7,4.10))
        n=40 if not level else 20
        m.rod(p-Y*.083,p-Y*.038,.396,PANEL,n)
        m.bandring(p-Y*.027,.382,.071,.054,BRIGHT,n,ax)
        m.bandring(p-Y*.023,.315,.062,.039,BLACK,n,ax)
        m.rod(p-Y*.068,p-Y*.015,.276,GRAPHITE,n)
        m.rod(p-Y*.045,p-Y*.009,.215,GRILLE,n)
        if level:continue
        m.bolt_ring(p-Y*.018,.349,.018,.023,GRAPHITE,16,ax)
        m.bandring(p-Y*.011,.185,.025,.011,SATIN,32,ax)
        for t in [-1,1]:
            q=p+Z*(.491*t)-Y*.06
            m.plate(q,.669,.128,.042,BLACK,.017,ax,2)
            for j in range(5):
                b=q+X*(.122*(j-2))
                m.rod(b+Y*.01,b+Y*.038,.038,SATIN,12)
                m.rod(b+Y*.03,b+Y*.043,.023,GRILLE if j%2 else CABLE,10)
            for dx in [-.386,.386]:
                b=q+X*dx
                m.rod(b-Y*.014,b+Y*.02,.019,BRIGHT,6,smooth=False)
        for j in range(4):
            q=Vec((s*.09,4.55,3.65+.29*j))
            m.rod(q-Y*.057,q+Y*.046,.049,GRAPHITE,14)
            m.bandring(q+Y*.041,.058,.023,.026,BRIGHT,16,ax)
    return m
# Radius and height of the semicircular covers, pulled from the rollout profile.
spine=[(3.34,.49,.28),(3.50,.49,.388),(3.78,.46,.452),(4.84,.435,.423),(5.12,.377,.375),(5.87,.37,.36),(6.17,.261,.269),(6.43,.215,.204),
       (19.68,.211,.202),(20.13,.236,.236),(20.56,.277,.257),(21.09,.23,.212),(21.35,.224,.212),(28.31,.222,.221),(28.59,.313,.274),
       (28.95,.327,.341),(30.45,.327,.339),(30.95,.434,.417),(32.85,.417,.405),(34.12,.391,.383),(34.31,.307,.332),(34.53,.16,.110),(34.57,.114,.024)]
def rway(z):
    for (z0,w0,d0),(z1,w1,d1) in zip(spine,spine[1:]):
        if z<=z1+.0001:
            t=(z-z0)/(z1-z0)
            return lerp(w0,w1,t),lerp(d0,d1,t)
    return spine[-1][1:]
def race_shell(m,s,stations,k,n=18,over=0):
    a=pi-asin(s*1.46/R);u,w=tang(a),az(a)
    rows=[]
    for z,r,d in stations:
        p=w*(R-.037)+Z*z
        ring=[p+u*((r+over)*cos(q))+w*((d+over)*sin(q)) for q in arc(0,pi,n)]
        if over<=0:ring+=[p+u*(-r*.90)-w*.026,p+u*(r*.90)-w*.026]
        rows.append(ring)
    m.loft(rows,k,True)
def linebody(s,level=0,collision=False):
    m=Mesh(COL if collision else TRIM)
    sts=spine
    if level>1 or collision:sts=[spine[j] for j in (0,2,6,7,13,15,17,19,22)]
    race_shell(m,s,sts,SATIN,4 if collision else [20,10,6][level])
    if collision:return m
    a=pi-asin(s*1.46/R);u,w=tang(a),az(a)
    if level<2:
        for sign in [-1,1]:
            m.tube([w*(R-.017)+Z*z+u*((r+.012)*sign) for z,r,d in spine],.026,BRIGHT,8)
    return m
def rail_bands(s,level=0):
    a=pi-asin(s*1.46/R);u,w=tang(a),az(a)
    m=Mesh()
    zs=[3.55,3.85,4.86,5.13,5.92,6.153,6.385,19.7,20.10,20.56,21.09,28.33,28.6,28.95,30.46,30.96,32.09,32.81,34.08]
    if not level:zs=sorted(zs+arc(7.02,18.93,10)+arc(21.83,27.66,5)+arc(5.264,5.805,6)+arc(3.953,4.75,5)+arc(31.15,31.89,6))
    for i,z in enumerate(zs):
        h=.027 if z<6.5 or z>29 or 19<z<21.5 else .009
        race_shell(m,s,[(zz,*rway(zz)) for zz in [z-h,z+h]],GRAPHITE if z==4.86 or z==28.6 else (PANEL if i%2 else BRIGHT),7 if level else 15,.0145)
        if level or h<.014:continue
        r,d=rway(z)
        for side in [-1,1]:
            p=w*(R+.008)+Z*z+u*((r+.032)*side)
            m.box(p,(.096,.092,.047),PANEL,axes(a))
            m.rod(p+w*.021,p+w*.042,.017,BRIGHT,6,smooth=False)
    for side in [-1,1]:
        for z in (6.24,20.12,30.71,34.30):
            r,d=rway(z)
            p=w*(R+.031)+Z*z+u*((r+.043)*side)
            m.box(p,(.109,.272,.064),SATIN,axes(a))
            for t in [-1,1]:
                q=p+Z*(t*.081)
                m.rod(q+w*.022,q+w*.051,.024,GRAPHITE,6,smooth=False)
    return m
def seat(s,level=0,collision=False):
    m=Mesh(COL if collision else TRIM)
    # Surface normal of the flat bearing points down. Its lowermost point
    # is the rail plane. The tapered cover sits above this contact.
    p=Vec((s*4.82,0,SEAT))
    m.plate(p+Z*.045,.395,.616,.09,SATIN,.069,n=3 if not collision else 1)
    if not collision:m.plate(p+Z*.107,.424,.668,.066,BLACK,.075,n=3)
    rows=[]
    for t,wid,x0,x1 in [(0,.679,4.262,4.995),(.08,.665,4.25,4.99),(.40,.446,4.247,4.816),(.80,.27,4.30,4.609),(1,.137,4.32,4.483)]:
        z=SEAT+.091+t*1.352
        row=[(s*x,y*wid,z) for x,y in [(x0,-1),(x1-.118,-.71),(x1,-.45),(x1,.45),(x1-.118,.71),(x0,1)]]
        rows.append(row)
    m.loft(rows,ABLATIVE,True)
    return m
def pads(s,level=0):
    p=Vec((s*4.82,0,SEAT));m=Mesh()
    for t in [-1,1]:
        m.box(p+Y*(.267*t)+Z*.045,(.377,.043,.046),GRAPHITE)
        for x in (-.109,.109):
            q=p+X*x+Y*(.292*t)+Z*.051
            m.rod(q,q+Y*(.022*t),.017,BRIGHT,6,smooth=False)
    if not level:
        for i in range(6):
            u=(i+.39)/6
            x=lerp(4.974,4.408,u)
            z=SEAT+.142+u*1.305
            y=lerp(.308,.069,u)
            m.rod((s*(x+.026),-y,z),(s*(x+.026),y,z),.011,CABLE,5)
    return m

