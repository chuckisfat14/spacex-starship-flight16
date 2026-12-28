"""B23 aft exterior · tapered support plate, unshrouded collars, harnesses and two QD faces."""
from chines import *
AFTSRC='F16-CATCH, F16-ENG, V3-AFT'
AFTPIPES=[(4.030,.072),(4.380,.048),(4.930,.054),(5.180,.048),(5.410,.061)]
def underside(r):
    return 3.003+min(max((r-1.22)/1.32,0),1)*.284-min(max((r-2.54)/1.94,0),1)*.04
def shield(ctx,body):
    g=G();high=ctx.lod==0
    profile=[(.049,3.003),(1.22,3.003),(2.54,3.287),(4.48,3.247),(4.49,3.346),(.049,3.346)]
    g.lathe(OR,profile,ctx.L(180,92,48),3,False)
    g.wheel(Z*3.01,.057,.028,Z,ctx.L(24,12,6),3)
    ctx.detail(g,'B23_ThrustPlate',body,AFTSRC,Z*3.195)
    # Plate blankets cover only the visible underside. The tessellation is
    # a visual approximation of the small metallic shielding in the aft views.
    if high:
        g=G();rand=random.Random(160023)
        radii=np.linspace(.039,4.492,22)
        for ring,(r0,r1) in enumerate(zip(radii,radii[1:])):
            segs=int(round((r0+r1)*pi/.238*.25))*4
            if segs<8:segs=8
            for i in range(segs):
                p=(i+.5*(ring%2))*(360/segs)
                slot=rand.choices([0,1,9,15],[17,2,52,27])[0]
                # Plate patches share an edge direction in each annulus.
                low=.022+rand.random()*.007
                pts=[(r0+.003,p+.003*180/(pi*r0)),
                     (r1-.003,p+.003*180/(pi*r1)),
                     (r1-.003,p+360/segs-.003*180/(pi*r1)),
                     (r0+.003,p+360/segs-.003*180/(pi*r0))]
                corners=[rad(a)*r+Z*(underside(r)-low) for r,a in pts]
                g.prism(corners,Z*.03,slot)
        ctx.detail(g,'B23_ThrustPlate_Shields',body,AFTSRC,Z*3.15)
    collars=G();rim=G()
    for i,group,a,xyz in engines():
        w=rad(a);t=tan(a);z=xyz[2]
        p=V(xyz)
        if group=='Outer':
            collars.wheel(p+Z*2.681,.292,.193,Z,ctx.L(36,16,10),4)
            if ctx.lod<2:
                collars.wheel(p+Z*2.611,.309,.064,Z,ctx.L(32,12,8),3)
                collars.wheel(p+Z*2.72,.302,.037,Z,ctx.L(32,12,8),2)
            mid=w*4.542+Z*(Z0+.281)
            rim.box(mid,(.559,.551,.31),3,(t,Z,w),.099 if ctx.lod<2 else 0,4)
            if high:
                rim.box(mid+w*.153,(.472,.456,.028),2,(t,Z,w),.076,3)
                rim.box(mid+w*.17,(.366,.376,.018),4,(t,Z,w),.062,2)
                for side in [-1,1]:
                    for q in [-1,1]:
                        rim.wheel(mid+w*.177+t*(side*.210)+Z*(q*.19),.024,.021,w,6,1)
                # Shadowed apertures between neighbouring engine housings.
                d=rad(a+9);e=tan(a+9)
                port=d*4.508+Z*(Z0+.286)
                rim.box(port,(.176,.263,.037),3,(e,Z,d),.029)
                rim.box(port+d*.019,(.144,.228,.012),6,(e,Z,d),.021)
        else:
            collars.wheel(p+2.791*Z,.171,.438,Z,ctx.L(28,14,8),4)
            if ctx.lod<2:
                collars.wheel(p+2.632*Z,.198,.064,Z,ctx.L(22,12,8),3)
                collars.wheel(p+2.905*Z,.191,.053,Z,ctx.L(22,12,8),3)
                collars.wheel(p+2.979*Z,.247,.11,Z,ctx.L(22,12,8),2)
    ctx.detail(collars,'B23_ThrustPlate_Collars',body,AFTSRC,Z*3.023)
    ctx.detail(rim,'B23_ThrustPlate_OuterHousings',body,AFTSRC,Z*3.55)
def harness(ctx,body):
    g=G();high=ctx.lod==0
    for k,(z,r) in enumerate(AFTPIPES):
        if ctx.lod<2:g.torus(Z*z,4.57,r,4,Z,ctx.L(176,96,48),ctx.L(10,6,4))
        else:g.ring(Z*z,4.57+r,.10,1.8*r,4,Z,48)
    ctx.detail(g,'B23_Aft_Conduits',body,AFTSRC,Z*4.705)
    if high:
        g=G()
        for k in [4.498,4.605,4.708]:g.torus(Z*k,4.566,.027,2,Z,160,8)
        ctx.detail(g,'B23_Aft_SmallLines',body,AFTSRC,Z*4.604)
    boxes=G();straps=G();snaps=G()
    for k in range(40):
        a=k*9;w=rad(a);t=tan(a)
        p=w*4.576+Z*4.605
        boxes.box(p,(.225,.453,.167),2,(t,Z,w),.045 if high else 0,2)
        if high:
            boxes.box(p+.088*w,(.182,.365,.027),4,(t,Z,w),.027,2)
            boxes.box(p+.108*w,(.119,.036,.016),3,(t,Z,w),.009,1)
            for side in [-1,1]:
                for s0 in [-1,1]:
                    boxes.wheel(p+w*.105+t*(side*.066)+Z*(s0*.148),.011,.018,w,6,0)
            for z,r in AFTPIPES:
                # Steel buckles wrap the outer arc locally.
                rs=4.57
                d=rad(a+4.5);e=tan(a+4.5)
                straps.wheel(d*rs+Z*z,r+.008,.056,e,12,3 if k%2 else 0)
            for zz in [4.24,4.876,5.292]:
                d=rad(a+4.5);e=tan(a+4.5)
                snaps.box(d*4.526+Z*zz,(.076,.26,.082),2,(e,Z,d),.021,1)
                snaps.wheel(d*4.57+Z*zz,.019,.019,d,6,1)
    ctx.detail(boxes,'B23_Aft_Junctions',body,AFTSRC,Z*4.605)
    if high:
        ctx.detail(straps,'B23_Aft_Buckles',body,AFTSRC,Z*4.723)
        ctx.detail(snaps,'B23_Aft_Retainers',body,AFTSRC,Z*4.73)
def quick_disconnect(ctx,body):
    # Foil-faced enclosures at the two visible plate positions. Do not infer the
    # concealed mating pattern or assign propellant sides from the oblique view.
    for suffix,a in [('L',190),('R',170)]:
        c=rad(a);e=tan(a);p=c*4.545+Z*5.99
        g=G()
        g.box(p,(.736,.797,.212),3,(e,Z,c),.079 if ctx.lod<2 else 0,3)
        g.box(p+c*.112,(.668,.73,.063),9,(e,Z,c),.062 if ctx.lod<2 else 0,2)
        if ctx.lod==0:
            for side in [-1,1]:
                g.box(p+c*.148+e*(side*.304),(.03,.6,.02),0,(e,Z,c),.006)
                g.box(p+c*.148+Z*(side*.338),(.55,.032,.021),0,(e,Z,c),.006)
                for q in [-1,1]:g.wheel(p+c*.163+e*(side*.292)+Z*(q*.306),.022,.022,c,6,3)
        obj=ctx.detail(g,'B23_QD_'+suffix,body,'F16-CATCH, V3-QD',p+c*.146)
        obj['azimuth_deg']=a;obj['registration']='Estimated pair on either side of lower pipe'
def aft(ctx):
    g=G('Shell');skin(g,1,2,ctx.lod)
    pg=prox()
    pg.lathe(OR,[(1.22,2.914),(4.67,3.11),(4.67,5.44),(4.5,AFT)],24,0,False)
    body=ctx.primary(g,'B23_Skirt','06_Aft',Z*((AFT+Z0)/2),AFTSRC,pg)
    body['course_first']=1;body['course_last']=2
    attach_fork(ctx)
    skin0=G()
    n=ctx.L(200,112,64)
    skin0.ring(Z*((5.458+3.837)/2),4.512,.037,5.458-3.837,5,Z,n)
    skin0.ring(Z*((3.837+Z0)/2),4.509,.035,3.837-Z0,0,Z,n)
    skin0.ring(Z*(Z0+.04),4.521,.038,.081,7,Z,n)
    if ctx.lod<2:
        for z in [3.87,5.468]:skin0.ring(Z*z,4.529,.033,.043,0,Z,n)
        skin0.ring(Z*3.943,4.524,.041,.039,2,Z,n)
    ctx.detail(skin0,'B23_Aft_Bands',body,AFTSRC,Z*4.33)
    shield(ctx,body);harness(ctx,body);quick_disconnect(ctx,body)

