from exterior import *
def line_outline(pts,r):
    v=list(map(Vec,pts));t=[(b-a).normalized() for a,b in zip(v,v[1:])]
    def off(i):
        u=t[max(0,i-1)];w=t[min(len(t)-1,i)]
        return Vec((u.y+w.y,-(u.x+w.x)))*(r/(1.+u.dot(w)))
    out=[p+off(i) for i,p in enumerate(v)]
    rev=[p-off(i) for i,p in enumerate(v)]
    return out+rev[::-1]
def paint(m,aa,zc,poly,k=CABLE,front=.005,behind=-.006):
    rows=[[skin(aa+u/radius(zc),zc+v,d) for u,v in poly] for d in [behind,front]]
    m.loft(rows,k)
def stencil(s,level=0):
    # The identifier reads from the nose toward the aft skirt.
    a=s*radians(111.6);m=Mesh()
    path=[[(.72,.255),(.677,.181),(.599,.123),(.46,.09),(.338,.093),(.218,.136),(.139,.224),(.134,.324),(.175,.39),(.251,.433),(.551,.526),(.658,.581),(.728,.655),(.742,.765),(.701,.854),(.613,.918),(.473,.943),(.332,.941),(.21,.908),(.128,.847),(.09,.756)],
          [(.562,.052),(.076,.638),(.768,.638)],[(.54,.365),(.54,.995)],
          [(.128,.248),(.17,.18),(.25,.121),(.38,.09),(.529,.091),(.63,.131),(.691,.212),(.70,.291),(.662,.375),(.578,.427),(.489,.473),(.60,.514),(.704,.598),(.739,.69),(.729,.782),(.672,.869),(.583,.923),(.448,.948),(.30,.938),(.185,.882),(.113,.789)],
          [(.367,.477),(.53,.477)]]
    for pts,ix in zip(path,(0,1,1,2,2)):
        poly=[((.5-y)*.55, (.421-x)*.486+.482*(1-ix)) for x,y in line_outline(pts,.087)]
        paint(m,a,33.709,poly,CABLE,.011 if len(pts)==2 else .008,-.009)
    for r in range(3):
        b=s*radians(100.8-r*9.75)
        ribbon(m,lambda x,v,d:skin(b+x,v,d),arc(-.083,.083,6),[35.31,35.568],(-.005,.051),MESH)
    return m
def xmark():
    # Separate tapered ribbons for the two strokes visible on the leeward nose.
    m=Mesh()
    paint(m,pi,40.21,[(-.756,.202),(-.475,.202),(-.239,.046),(-.415,-.016)],CABLE,.017,-.021)
    paint(m,pi,40.21,[(-.186,-.031),(.16,-.226),(.003,-.226),(-.333,-.091)],CABLE,.017,-.022)
    def warp(t,u,d):
        x=-.758+1.64*t
        y=-.227+.920*t-.54*t*t+(.122*(1-t)**1.43+.009)*u
        return skin(pi+x/radius(40.21),40.21+y,d)
    ribbon(m,warp,arc(0,1,28),[0.,1.],(-.016,.018),CABLE,smooth=True)
    return m
def port(m,a,z,r,level=0,shallow=False):
    # An external dark face within concentric flanges, seated tangent to the shell.
    o=Vec(pos(a,z));n=az(a);ax=axes(a)
    k=[36,20,12][level]
    def disk(rad,b,t,key):
        m.rod(o+n*b,o+n*t,rad*r,key,k)
    def flange(rad,w,h,d,key):
        m.bandring(o+n*h,rad*r,w*r,d,key,k,ax)
    disk(1.20,-.079,.026,SATIN)
    flange(1.15,.175,.032,.042,FOIL)
    flange(1.012,.186,.046,.025,GRAPHITE)
    if shallow:disk(.899,.02,.052,GRILLE)
    else:
        disk(.874,.024,.039,RUBBER)
        if level<2:
            disk(.627,.036,.045,BLACK)
            disk(.529,.039,.046,CABLE)
            flange(.72,.061,.049,.015,GRAPHITE)
    if not level:
        flange(1.118,.027,.055,.016,BRIGHT)
        m.bolt_ring(o+n*.057,r*1.04,.012 if r>.2 else .0075,.015,BRIGHT,16 if r>.2 else 8,ax=ax)
        if not shallow:
            flange(.47,.044,.045,.01,CHAR)
            disk(.264,.043,.051,BLACK)
def diskpair(s,level=0):
    m=Mesh()
    for a in (radians(136),radians(150)):
        port(m,a*s,30.66,.17,level)
    if not level:
        lo,hi=sorted([radians(131)*s,radians(155)*s])
        hollow_patch(radians(143)*s,30.66,m,1.913,.61,.226,-.031,.007,PANEL)
        for k in range(17):
            a=lerp(lo,hi,(k+.5)/17)
            for z in [30.379,30.941]:
                p=Vec(pos(a,z,4.502))
                m.rod(p,p+az(a)*.021,.014,SATIN,6,smooth=False)
    return m
def antennae(s,level=0):
    m=Mesh()
    a=s*radians(143)
    hollow_patch(a,40.16,m,.766,.818,.112,-.02,.038,GRAPHITE,level)
    hollow_patch(a,40.16,m,.693,.741,.099,.036,.066,LENS,level)
    if not level:
        for j in range(3):
            for v in [-.307,.307]:
                aa=a+radians(j*3.47-3.47)
                p=Vec(skin(aa,40.16+v,.052))
                m.rod(p,p+az(aa)*.019,.014,PANEL,6,smooth=False)
    return m
def noselens(level=0):
    m=Mesh()
    z=49.09;n=normal_dr(z);tv=sqrt(1.-n*n)
    ax=(-X,tv*Z-n*Y,tv*Y+n*Z)
    p=Vec(skin(pi,z,.047))
    m.plate(p,.448,.306,.124,BLACK,.109,ax,4)
    m.rod(p,p+ax[2]*.079,.121,CABLE,22)
    m.rod(p+ax[2]*.051,p+ax[2]*.084,.09,LENS,24)
    if not level:m.bolt_ring(p+ax[2]*.081,.105,.007,.01,SATIN,8,ax)
    return m
def aft_patch(level=0):
    # Only the +image-right panel from F2, mounted on the world -X flap.
    m=Mesh();s=-1
    x=5.84;z=9.268
    def at(u,v,d):return panelpoint(False,s,x+u,z+v,.158+d)
    n=4 if not level else 2
    ax=(Vec((-1,.026,0)).normalized(),Z,Vec((.026,1,0)).normalized())
    m.box(at(0,-.033,.008),(.635,1.203,.026),FOIL,ax)
    for i in [-1,1]:
        for j in range(3):
            off=(j-1)*.373-.04
            m.plate(at(i*.141,off,.032),.28,.368,.046,ABLATIVE,.013,ax,n)
            if not level:
                for dx,dz in [(.092,.112),(-.078,0),(.092,-.112)]:
                    p=at(i*(.14+dx),off+dz,.052)
                    m.rod(p,p+Y*.009,.0062,BRIGHT,6)
        u0,u1=sorted([.001*i,.277*i])
        def top(u,v,d):
            return at(u,.519+v*(.115+.063*sqrt(max(0,1-(u/.277)**2))),d+.019*(1-v*v))
        ribbon(m,top,arc(u0,u1,n),[0,.66,1],(.009,.038),BLACK)
    return m
def flap_seats(s,level=0):
    m=Mesh()
    ax=(Vec((-1,-s*.026,0)).normalized(),Z,Vec((-s*.026,1,0)).normalized())
    for z in (3.266,4.326):
        for j in range(6):
            x=5.455+.463*j
            p=panelpoint(False,s,x,z,.158)
            m.rod(p-Y*.007,p+Y*.021,.163,PANEL,18)
            m.bandring(p+Y*.027,.141,.019,.024,BRIGHT,18,ax)
            m.rod(p+Y*.015,p+Y*.03,.118,GRAPHITE,18)
            if not level:
                m.rod(p+Y*.024,p+Y*.032,.091,SATIN,18)
                m.bolt_ring(p+Y*.033,.129,.008,.017,GRAPHITE,8,ax)
    return m
def markers(s,i):
    m=Mesh();zlist=[.40,4.80,8.60,14.0,19.0,20.65,25.1,28.5,30.25,33.2,37.9]
    for z in zlist:
        if not ((i-1)*PITCH<=z<i*PITCH):continue
        a=s*radians(61.4)
        p=Vec(skin(a,z,.043))
        m.plate(p,.156,.118,.013,MESH,.005,axes(a),1)
        if z in [19.,28.5,30.25]:
            p=Vec(skin(a,z+.258,.043));m.plate(p,.113,.095,.012,WHITE,.006,axes(a),1)
    return m
def hoops(z,height,pitch,level=0):
    m=Mesh()
    # Short exposed flutes in the bands. The windward side is tiled.
    n=round(2*radians(72)*R/pitch)
    if level:n=n//2
    a0=radians(108)
    for j in range(n):
        a=a0+2*(pi-a0)*(j+.5)/n
        q=Vec(pos(a,z,R+.003))
        m.box(q,(pitch*.258,height,.048),GRAPHITE if z>10 else SATIN,axes(a))
        if not level:
            m.box(q+az(a)*.025,(pitch*.53,height*.988,.016),PANEL if z>10 else BRIGHT,axes(a))
            for t in [-1,1]:
                h=q+az(a)*.014+Z*(t*.42*height)
                m.rod(h,h+az(a)*.026,.008,GRAPHITE,6,smooth=False)
    if level<2:
        for t in [-1,1]:
            zz=z+height*.425*t
            ribbon(m,lambda a,z,d:skin(a,z,d),arc(a0,tau-a0,72),[zz-.012,zz+.012],(.002,.017),PANEL)
    return m
def lightseams(i,level=0):
    m=Mesh()
    # Cover the inter-ring assembly clearance from inside.
    if i<21:m.bandring(Z*i*PITCH,4.474,.012,.038,GRAPHITE,96)
    return m
def attach_sl(m,parent,label,desc=PANELREF):
    if m.count:return detail(m,parent+'_'+label,FX,parent,desc)
def smallskin():
    for s in [-1,1]:
        tag=getside(s)
        attach_sl(stencil(s),hull_id(19),'ID_'+tag,'F1 F2')
        attach_sl(antennae(s),nose_id(1),'Antenna_'+tag,'F2 F1')
        attach_sl(diskpair(s),hull_id(17),'TwinVent_'+tag,'F2 P4')
        attach_sl(flap_seats(s),flap_id(False,s),'Circles','F2')
        m=Mesh()
        port(m,s*radians(134.5),21.01,.127,0,True)
        attach_sl(m,hull_id(12),'Vent_'+tag)
        m=Mesh()
        port(m,s*radians(134.7),4.494,.137,0,True)
        attach_sl(m,hull_id(3),'Service_'+tag,'F2')
        # Diamond-like upper side bumps adjacent to the catch pads are covered at rollout.
        a=radians(89.4)*s;m=Mesh()
        p=Vec(skin(a,40.88,.026))
        m.plate(p,.416,.693,.096,ABLATIVE,.107,axes(a))
        m.plate(p+az(a)*.038,.275,.588,.094,BLACK,.062,axes(a))
        attach_sl(m,nose_id(1),'Cover_'+tag,'P2 F1')
        for j in range(1,22):
            attach_sl(markers(s,j),hull_id(j),'Marks_'+tag,'P1 E1 F1')
    for j in range(1,22):attach_sl(lightseams(j),hull_id(j),'Joint','P4 F2')
    attach_sl(noselens(),nose_id(5),'Optic','F2')
    attach_sl(xmark(),nose_id(1),'X','F2')
    attach_sl(aft_patch(),flap_id(False,-1),'TestPanels','F2')
    # Asymmetric spots at lower and upper levels on the steel side.
    for a,z,k in [(-134,8.08,.341),(139,24.71,.328)]:
        m=Mesh()
        port(m,radians(a),z,k,0,False)
        attach_sl(m,hull_id(ceil(z/PITCH)),'RoundCover')
    m=Mesh()
    for a,r in [(187,.317),(177,.062),(173.,.061)]:port(m,radians(a),34.074,r)
    attach_sl(m,hull_id(19),'UpperPorts','F2')
    for z,h,p,it in [(5.516,.886,.117,'Wide'),(4.702,.626,.197,'Stiffeners'),(3.868,.177,.079,'Fine'),(1.839,.181,.083,'SeamBand'),(21.900,.856,.245,'Thin'),(31.966,.841,.138,'Upper')]:
        attach_sl(hoops(z,h,p),hull_id(ceil(z/PITCH)),it)
def main_exterior():
    ob=primary(door_mesh(),DOOR,FX,(0,4.453,35.23),'F2 P4',door_mesh(1,True))
    ob['breakout']='panel';newpart(ob,'Bezel',doorhardware(),'F2')
    ob=primary(sqd(),QD,FX,(0,4.498,4.10),'F2 P4 F3',sqd(collision=True))
    ob['breakout']='panel'
    for s in [-1,1]:
        p=Vec((s*4.82,0,SEAT))
        ob=primary(seat(s),seat_id(s),FX,p,'P2 E1 F1 F2 F3',seat(s,1,True));ob['breakout']='lug'
        newpart(ob,'Plate',pads(s),'P2 F2 F3')
        ob=primary(linebody(s),race_id(s),FX,(s*1.46,4.382,18.881),PANELREF,linebody(s,2,True))
        ob['breakout']='spine'
        newpart(ob,'Clamps',rail_bands(s),PANELREF)
    smallskin()

