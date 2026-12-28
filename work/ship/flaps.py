from forge import *
def cross2(a,b):return a[0]*b[1]-a[1]*b[0]
def inset(poly,dist):
    out=[]
    for i,p in enumerate(poly):
        a=Vec(p)-Vec(poly[i-1]);a.normalize()
        b=Vec(poly[(i+1)%len(poly)])-Vec(p);b.normalize()
        nn=Vec((-a.y-b.y,a.x+b.x))/(1+a.dot(b))
        out.append(tuple(Vec(p)+nn*dist))
    return out
def xmax(poly,z):
    xs=[]
    for i,(x,y) in enumerate(poly):
        x1,y1=poly[(i+1)%len(poly)]
        if min(y,y1)<=z<=max(y,y1) and abs(y-y1)>1.e-5:xs.append(x+(x1-x)*(z-y)/(y1-y))
    return min(xs),max(xs)
def panelpoint(fw,s,x,z,d):return Vec((s*x,panel_y(fw,x,z)+d,z))
def thick(fw):return .108 if fw else .158
def panel(fw,s,level=0,collision=False):
    p=blade(fw);m=Mesh(COL if collision else STEEL);d=thick(fw)
    if collision or level>=2:profile=[(0,-d),(0,d)]
    else:
        profile=[(.028,-d),(.003,-d+.039),(.003,d-.05),(.052,d)]
    rings=[[panelpoint(fw,s,x,z,h) for x,z in inset(p,delta)] for delta,h in profile]
    def uv(pts):
        u=[x for x,y,z in pts];v=[z for x,y,z in pts]
        return [(.015+.97*(x-min(u))/(max(u)-min(u)),.023+.954*(z-min(v))/(max(v)-min(v))) for x,y,z in pts]
    m.loft(rings,0,False,uv(rings[0]),uv(rings[-1]))
    return m
def aero_points(fw,s,t):
    x,y,z=hinge(fw,1,t)
    if fw:
        return [(s*(x-.46),y-.20,z),(s*(x-.086),y-.173,z),(s*(x-.036),y-.098,z),(s*(x-.051),y+.069,z),(s*(x-.49),y+.033,z)]
    # Static fairing wraps the inner edge, exposing the steel hinge line on the lee side.
    return [(s*4.389,-.528,z),(s*4.637,-.454,z),(s*4.883,-.257,z),(s*4.967,-.10,z),(s*4.959,.026,z),(s*4.645,.084,z),(s*4.42,.115,z)]
def static_aero(fw,s,level=0,collision=False):
    m=Mesh(COL if collision else TRIM)
    r1=aero_points(fw,s,0);r2=aero_points(fw,s,1)
    m.loft([r1,r2],ABLATIVE)
    if not fw:
        mid=[(s*abs(x)*.955,y*.95,13.12) for x,y,z in r2]
        top=[(s*(4.45+(abs(x)-4.43)*.135),y*.48,14.21) for x,y,z in r2]
        bottom=[(x,y,z-.024) for x,y,z in r2]
        m.loft([bottom,mid,top],ABLATIVE)
    return m
def edge_dress(fw,s,level=0):
    m=Mesh(TRIM);p=blade(fw)
    # Three exposed edges. The polished return on the trailing edge is narrow.
    t=thick(fw)
    for i in range(3):
        a,b=inset(p,.002)[i:i+2];c,d=inset(p,.097 if i else .061)[i:i+2]
        r=[a,b,d,c]
        k=(BRIGHT if i==0 and fw else BLACK)
        m.loft([[panelpoint(fw,s,x,z,h) for x,z in r] for h in [-t-.017,t+.009]],k)
        if level<2:
            a,b=inset(p,.10)[i:i+2]
            n=max(3,int((Vec(b)-Vec(a)).length/(.155 if level==0 else .48)))
            for j in range(n):
                u,v=Vec(a).lerp(Vec(b),(j+.5)/n)
                q=panelpoint(fw,s,u,v,t)
                m.rod(q-Y*.001,q+Y*.020,.017 if i else .022,GRAPHITE,6,smooth=False)
    # Seam details, diagonal on the front pair as in the leeward rollout photograph.
    if level<2:
        pp=inset(p,.12)
        for j in range(1,10 if fw else 16):
            z=lerp(min(z for x,z in pp),max(z for x,z in pp),j/(10 if fw else 16))
            a,b=xmax(pp,z)
            if b-a<.15:continue
            rise=-(.39 if fw else .014)*(b-a)
            z2=max(min(z+rise,max(q[1] for q in pp)-.001),min(q[1] for q in pp)+.001)
            a2,b2=xmax(pp,z2)
            if (Vec((b2,z2))-Vec((a,z))).length<.09:continue
            q=panelpoint(fw,s,a,z,t);r=panelpoint(fw,s,b2,z2,t)
            m.rod(q,r,.0085,PANEL if fw else SATIN,5)
        if not fw:
            for dx in [.24,.62]:
                x=5.015+dx*(AFT-5.015)
                z1=12.63-dx*(12.63-7.25)
                p0=panelpoint(False,s,x,.16,t);p1=panelpoint(False,s,x,z1-.16,t)
                m.rod(p0,p1,.009,PANEL,5)
    return m
def hinges(fw,s,level=0):
    m=Mesh(TRIM)
    hh=Vec(hinge(fw,s,1))-Vec(hinge(fw,s,0));d=hh.normalized()
    u=Vec((s,0,0));b=Vec((0,1,0));w=d.cross(b).normalized()
    if w.dot(u)<0:w=-w
    tip=Vec(hinge(fw,s,0));rad=.053 if fw else .086
    m.rod(tip,tip+hh,rad,GRAPHITE,12)
    if not fw:
        for k in range(2):
            c=tip+Y*(.148+.069*k)-u*(.302-.096*k)
            m.rod(c+Z*.025,c+hh-Z*.087,.032 if k else .047,BRIGHT if k else SATIN,9)
        if not level:
            for j in range(66):
                q=tip+hh*((j+.5)/66)+Y*.124-u*.255
                m.box(q,(.43,.045,.024),PANEL,(w,b,d))
    samples=[.059,.493,.893] if fw else [.073,.315,.59,.905]
    for i,t in enumerate(samples):
        ctr=tip+hh*t
        big=i==1
        offset=.205 if fw else .33
        dr=rad*(2.35 if big else 1.84)
        for j in [-1,0,1]:
            u1=ctr+d*(j*offset*.66)
            m.rod(u1-d*(offset*.28),u1+d*(offset*.28),dr if j else dr*1.13,GRAPHITE if j==0 else SATIN,14 if not level else 8)
            if not level:
                for q in [-1,1]:
                    e=u1+d*(q*offset*.249)
                    m.rod(e-d*.013,e+d*.013,dr*1.12,BRIGHT,12)
        a=ctr-w*(.44 if fw else .59)+b*offset*.64
        if fw:
            a.x=s*sqrt(max((radius(a.z)+.055)**2-a.y*a.y,.05))
        m.box(a,(.14,.245 if fw else .31,offset*1.93),GRAPHITE,(w,b,d),.022 if not level else 0)
        p=ctr+b*(offset*.97)+w*.021
        v=ctr+w*(.206 if fw else .31)+b*(thick(fw)+.041)
        m.box(v,(.22 if fw else .32,.067,offset*1.56),PANEL,(w,b,d),.019 if not level else 0)
        m.beam(p,v,.08,.069,SATIN);m.rod(ctr,p,dr*.58,GRAPHITE,10)
        for j in [-1,1]:
            st=a+d*j*offset*.56
            to=p+d*(j*offset*.32)
            m.beam(st,to,.058 if fw else .096,.043 if fw else .062,SATIN)
            if not level:
                m.rod(st-b*.015,st+b*.192,.038,BRIGHT,8)
                m.rod(to-b*.036,to+b*.041,.043 if fw else .059,BRIGHT,8)
                m.rod(v+d*j*offset*.49,v+d*j*offset*.49+b*.052,.033,GRAPHITE,6)
        if big:
            # Outer representation of the visible linkage. Internals are deliberately omitted.
            q=a+b*(offset*.79)
            m.rod(q,v,rad*.63,BRIGHT,10)
            m.rod(q,q.lerp(v,.59),rad*1.16,GRAPHITE,14)
            m.rod(q.lerp(v,.49),q.lerp(v,.585),rad*1.27,SATIN,12)
            m.rod(a-d*.2,q,.055,SATIN,10)
    return m
def doflap(fw,s):
    label=flap_id(fw,s);origin_h=hinge(fw,s,.5);refs='P2 P4 P5 F1 F2 F3 E1'
    root=primary(panel(fw,s),'%s'%label,'04_Flaps',origin_h,refs,panel(fw,s,collision=True))
    axis=(Vec(hinge(fw,s,1))-Vec(hinge(fw,s,0))).normalized()
    root['hinge_axis']=list(axis);root['hinge_start_m']=hinge(fw,s,0);root['hinge_end_m']=hinge(fw,s,1)
    root['fold_sign']=s;root['breakout']='hinge';root.rotation_mode='AXIS_ANGLE'
    root.rotation_axis_angle=(0,*axis)
    newpart(root,'Return',edge_dress(fw,s),refs)
    fair='S43_'+('Fore' if fw else 'Aft')+'Aero_'+getside(s)
    fix=primary(static_aero(fw,s),fair,'04_Flaps',origin_h,refs,static_aero(fw,s,collision=True))
    newpart(fix,'Pivots',hinges(fw,s),refs)
    return root

