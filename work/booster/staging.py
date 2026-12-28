"""Super Heavy 23 · forward dome and the open integrated staging frame."""
from geom import *
SRC='F16-CATCH, F16-STACK, V3-TRUSS'
def staging(ctx):
    high=ctx.lod==0;mid=ctx.lod==1
    # Exposed steel over the tank dome, not a separate decorative top ring.
    g=G();depth=1.9
    n=ctx.L(180,96,48);v=ctx.L(29,12,6)
    profile=[(4.467,ZT-.035),(4.499,ZT-.018)]
    def shape(a):
        return (4.499*cos(a),ZT+depth*sin(a))
    profile.extend(shape(pi*.49*i/v) for i in range(v+1))
    mapping=[(0,True,.01,.02,4),(7,True,.02,.03,4)]
    mapping.extend((0,True,.03+.96*i/v,.03+.96*(i+1)/v,4) for i in range(v))
    g.lathe(OR,profile,n,0,False,mapping=mapping)
    pg=prox()
    pg.lathe(OR,[(4.5,ZT-.025),(4.17,ZT+.83),(3.15,ZT+1.42),(.65,ZT+1.895)],24,0,False)
    dome=ctx.primary(g,'B23_Dome','03_Staging',(0,0,ZT+.74),SRC,pg)
    if high:
        trim=G();rivets=G()
        for i in range(20):
            a=i*18;axis=rad(a);t=tan(a)
            stations=np.linspace(.006,1.426,23)
            points=[axis*r+z*Z for r,z in map(shape,stations)]
            trim.pipe(points,.009,3,6)
            for t0 in np.linspace(.095,1.415,15):
                r,z=shape(t0)
                normal=(axis*(cos(t0)/4.499)+Z*(sin(t0)/1.9)).normalized()
                p=axis*r+Z*z+t*.033
                rivets.wheel(p+normal*.001,.012,.009,normal,6,1)
        for arc in (.84,1.43):
            r,z=shape(arc);trim.torus(Z*z,r,.012,3,Z,160,6)
        ctx.detail(trim,'B23_Dome_PanelEdges',dome,SRC)
        ctx.detail(rivets,'B23_Dome_Fasteners',dome,SRC)
    # Upper rolled rail. The narrow double flange reaches the Ship joint at z=H.
    rim=G();pg=prox()
    if high:
        rim.lathe(OR,[(4.456,H-.30),(4.489,H-.292),(4.5,H-.28),(4.5,H-.045),(4.496,H-.04),
            (4.496,H-.032),(4.503,H-.026),(4.503,H-.006),(4.50,H),(4.369,H),(4.361,H-.012),
            (4.361,H-.036),(4.435,H-.048),(4.435,H-.26),(4.39,H-.267),(4.39,H-.3)],200,0)
        rim.ring(Z*(H-.207),4.504,.009,.017,7,Z,200)
    else:rim.ring(Z*(H-.15),4.50,.12,.30,0,Z,ctx.L(0,112,60))
    # Coarse contact hull, for simulation on a standing booster.
    pg.ring(Z*(H-.15),4.50,.2,.30,0,Z,20)
    legs=G();feet=G();tabs=G()
    for i in range(20):
        a=18*i;w=rad(a);t=tan(a)
        base=w*4.51+Z*(ZT-.30)
        if high:
            feet.box(base,(.30,.61,.089),4,(t,Z,w),.045,3)
            feet.box(base+w*.065-Z*.025,(.156,.50,.036),6,(t,Z,w),.053,2)
            for sign in [-1,1]:
                feet.box(base+w*.084+t*(.099*sign),(.042,.562,.139),3,(t,Z,w),.015,2)
                feet.wheel(base+w*.161+t*(.10*sign)-Z*.201,.023,.029,w,6,1)
            feet.wheel(base+w*.097+Z*.231,.065,.292,t,16,3)
            feet.wheel(base+w*.097+Z*.231,.041,.304,t,12,1)
        elif mid:feet.box(base,(.28,.61,.14),4,(t,Z,w),.038)
        for sign in [-1,1]:
            b=a+sign*6.50
            p=rad(a+sign*.54)*ctx.L(4.563,4.521,4.456)+Z*ctx.L(ZT-.067,ZT-.041,ZT-.036)
            q=rad(b)*4.447+Z*(H-.268)
            direction=q-p;length=direction.length
            if high:
                profile=[(.042,0),(.067,.082),(.114,.335),(.115,length-.294),(.071,length-.06),(.058,length)]
                legs.lathe(p,profile,16,0,False,axis=direction)
                tabs.box(rad(b)*4.443+Z*(H-.302),(.242,.16,.160),0,(tan(b),rad(b),Z),.032,2)
                tabs.wheel(rad(b)*4.535+Z*(H-.288),.042,.023,rad(b),10,3)
                tabs.wheel(rad(b)*4.555+Z*(H-.288),.026,.025,rad(b),6,1)
            else:legs.rod(p,q,.112,0,ctx.L(16,9,6))
            pg.rod(p,q,.126,0,4)
    frame=ctx.primary(rim,'B23_HotStage','03_Staging',(0,0,H-1.32),SRC,pg)
    frame['strut_count']=40;frame['paired_connections']=20
    ctx.detail(legs,'B23_HotStage_Struts',frame,SRC)
    if ctx.lod<2:ctx.detail(feet,'B23_HotStage_Clevises',frame,SRC)
    if high:ctx.detail(tabs,'B23_HotStage_UpperSockets',frame,SRC)

