from mission_kit import *
def collar():
    o=Geo()
    # S43 ring 20. Continue the same circumferential UV phase as the steel skin.
    h=35.23; bot=34.772; top=36.598
    cut=4.18; r=.33
    us=sorted(set([i*9*pi/192 for i in range(-96,97)]+[s*(cut-r+r*sin(j*pi/22)) for j in range(12) for s in (-1,1)]))
    radial=lambda u:V(sin(u/4.5),0,-cos(u/4.5))
    def at(u,y,r):return radial(u)*r+Y*y
    def bounds(u):
        x=max(abs(u)-cut+r,0)
        d=.398-r+sqrt(max(0,r*r-x*x))
        return h-d,h+d
    for l,q in zip(us,us[1:]):
        inside=abs((l+q)/2)<cut
        al,bl=bounds(l)
        ar,br=bounds(q)
        # Ring steel copied from cylinder_section(20); UV has four wraps.
        m=math.floor((l+q)/2/(2.25*pi))
        def uv(a,y):return (a/(2.25*pi)-m,1-((2-m)%4+.001+.998*(y-34.77)/1.83)*.25)
        for lowL,highL,lowR,highR in ([(bot,al,bot,ar),(bl,top,br,top)] if inside else [(bot,top,bot,top)]):
            for idx,d in enumerate([4.5,4.467]):
                keys=[(l,lowL),(l,highL),(q,highR),(q,lowR)]
                if idx:keys.reverse()
                o.face([at(u,y,d) for u,y in keys],None,[radial(u)*(1-2*idx) for u,y in keys],[uv(*key) for key in keys])
        for y,sign in [(top,1),(bot,-1)]:
            keys=[at(l,y,4.5),at(l,y,4.467),at(q,y,4.467),at(q,y,4.5)]
            o.face(keys if sign==1 else keys[::-1],None,tex=[(.1,.1),(.1,.11),(.2,.11),(.2,.1)])
        if inside:
            for a,b,s in [(al,ar,1),(bl,br,-1)]:
                keys=[at(l,a,4.5),at(l,a,4.467),at(q,b,4.467),at(q,b,4.5)]
                o.face(keys if s==1 else keys[::-1],None,tex=[(.2,.5),(.2,.55),(.3,.55),(.3,.50)])
    for s in (-1,1):
        l=cut*s
        a,b=bounds(l)
        keys=[at(l,a,4.5),at(l,b,4.5),at(l,b,4.467),at(l,a,4.467)]
        o.face(keys if s>0 else keys[::-1],None,tex=UV)
    return o.save('S43OpenRing','S43_Steel',(0,35.685,0))
def rack():
    m=Geo()
    box=m.box;rod=m.rod
    # Dark open frame around the loaded cassette. The back remains ribbed
    # even when the last sled has cleared the launcher.
    for s in [-1,1]:
        for i in [-1,1]:
            z=i*1.997
            box((s*2.965,39.02,z),(.146,8.42,.161),SPAR)
            box((s*2.894,39.09,z),(.028,8.10,.085),FRAME)
            rod((s*3.05,34.89,z),(s*3.05,43.17,z),.045,MLI,9)
            for j in range(13):
                y=35.04+j*.666
                box((s*2.969,y,z),(.234,.09,.263),STEEL)
                rod((s*2.855,y,z),(s*2.919,y,z),.045,BRONZE,8,SPAR)
        for j in range(6):
            y=34.94+1.36*j
            for t in (-1,1):
                m.beam((s*3.014,y,2.017*t),(s*3.014,y+1.36,0),.082,SPAR)
                box((s*3.012,y+.25,1.92*t),(.084,.464,.086),CABLE)
            box((s*3.014,y,0),(.117,.112,4.07),SPAR)
            box((s*3.014,y+.095,0),(.074,.052,3.984),STEEL)
        box((s*3.012,39.005,0),(.158,8.38,.115),BLACK)
        for k in (-1,0,1):
            rod((s*2.963,34.967,.107+k*.087),(s*2.963,43.112,.107+k*.087),.026,CABLE if k==0 else BRONZE,7)
        # Bronze bearing blocks, front drive rails and exit wheels.
        for z in np.arange(-3.21,2,.371):
            box((s*2.44,34.927,z),(.409,.171,.273),STEEL)
            rod((s*2.225,34.976,z),(s*2.635,34.976,z),.10,BRONZE,12,SPAR)
            for a in (2.294,2.566):
                rod((s*(a-.037),34.976,z),(s*(a+.037),34.976,z),.101,BLACK,10)
        box((s*2.44,34.79,-.64),(.236,.178,5.397),SPAR)
        for z in (-2.78,-1.78,-.78,.22,1.22):
            rod((s*2.961,35.064,z),(s*2.961,35.356,z),.104,BLACK,12,FRAME)
            rod((s*2.961,35.35,z),(s*2.961,35.398,z),.059,BRONZE,10)
        box((s*2.92,35.02,-.608),(.171,.064,4.813),FRAME)
        for i in range(6):
            y=34.92+i*1.36
            m.beam((s*2.91,y,2.11),(0,y+1.36,2.11),.125,SPAR)
            box((s*1.434,y,2.113),(2.924,.119,.11),FRAME)
    for i in range(10):
        box(((i-4.5)*.589,39.049,2.289),(.576,8.301,.051),GAP)
    box((0,39.02,2.21),(.123,8.473,.111),STEEL)
    box((0,43.251,0),(5.999,.062,4.05),BLACK)
    box((0,34.772,0),(5.999,.062,4.05),GAP)
    for z in [-3.352,-2.893,-2.23,-1.562,-.938,-.314,.31,.934,1.558]:
        box((0,34.879,z),(4.899,.15,.132),SPAR)
        if z<-2:
            rod((-2.19,34.966,z),(2.19,34.966,z),.083,STEEL,12)
            for i in range(11):
                x=(i-5)*.399
                rod((x-.083,34.965,z),(x+.083,34.965,z),.101,BRONZE,10)
    for s in (-1,1):
        for j in range(9):
            a=j*.421
            rod((s*(a-.104),34.927,-4.294+a*a*.125),(s*(a+.104),34.927,-4.294+(a+.14)**2*.125),.046,STEEL,8)
    return m.save('Dispenser',pivot=(0,35.23,0))
def sled():
    o=Geo()
    o.box((0,0,2.099),(5.59,.109,.116),SPAR)
    for i in range(6):
        x=(i-2.5)*.977
        o.box((x,0,2.005),(.284,.173,.039),MLI)
        o.box((x,0,2.035),(.305,.194,.047),FRAME)
    return o.save('FeedBar')
def topplate():
    o=Geo()
    for s in (-1,1):
        o.box((s*2.476,0,0),(.224,.124,3.642),SPAR)
        o.beam((s*2.476,0,-1.64),(-s*2.476,0,1.64),.107,STEEL)
        for j in range(-2,3):
            o.box((2.54*s,.012,j*.82),(.446,.126,.154),BRONZE)
        o.box((0,0,1.718*s),(4.824,.097,.097),SPAR)
    return o.save('Follower')
if __name__=='__main__':
    atlas()
    result=[bus(),wing(),inspector(),collar(),rack(),sled(),topplate()]
    (p/'OrbitParts.json').write_text(json.dumps(result))
    for r in result:print(r['name'],r['tri'],'triangles',np.round(np.array(r['size'])/3.5,3))

