from aft import *
ENG='07_Propulsion'
SRCS='E2 R1 P3 M F1'
def engine_name(i):return f'S43_E{i:02}_'+('Vacuum' if i<=3 else 'SeaLevel')
def bell_dim(vac):
    return (1.196,1.997) if vac else (.651,1.162)
def bellrad(vac,t):
    # Normalized exterior, flared to the mouth, tangent at the upper collector.
    R0,h=bell_dim(vac)
    x=1 if vac else .58
    return R0 - (.11*t+.18*t*t+.30*t**5) * x if vac else R0-(.118*t+.106*t*t+.042*t**6)
def profile(vac,level=0):
    r,h=bell_dim(vac)
    k=h if not vac else h
    ts=arc(0.,1.,[12,7,4,2][level])
    wall=.032 if vac else .022
    mouth=[(bellrad(vac,t),h*t) for t in ts]
    top=mouth[-1][0]
    if vac:
        shoulder=[(.55,k+.058),(.474,k+.122),(.375,k+.177),(.29,k+.237),(.228,k+.312),(.199,k+.376),(.19,k+.423)]
    else:shoulder=[(.348,k+.037),(.301,k+.08),(.258,k+.143),(.208,k+.246),(.196,k+.315)]
    if level>1:shoulder=shoulder[::2]
    a=mouth+shoulder
    b=[(max(.109,x-wall-(.027*min(1,max(0,(y-h)*3)))),y) for x,y in reversed(a)]
    if level<2:
        a=[(r-.005,0),(r+.001,.007)]+a[1:]
        b=b[:-1]+[(r-wall,.005),(r-wall*.83,0)]
    return a,b
def bellmesh(vac,p,level=0):
    m=Mesh(BELL)
    outer,inner=profile(vac,level)
    cross=outer+inner
    n=[96,56,32,16][level] if vac else [80,44,24,16][level]
    def tex(i,j):
        band=int(j>=len(outer)-1 and j<len(cross)-1)+2*int(not vac)
        def pair(kk):
            v=cross[kk%len(cross)][1]/outer[-1][-1]
            return (band+.012+.972*v)*.25
        a=pair(j);b=pair(j+1)
        if abs(a-b)<.0001:b=a+.001
        return [(i/n,a),((i+1)/n,a),((i+1)/n,b),(i/n,b)]
    m.lathe(cross,n=n,center=p,mapper=tex,smooth=[j not in (len(outer)-1,len(cross)-1) for j in range(len(cross))])
    return m
def bell_ribs(p):
    m=Mesh()
    R0,h=bell_dim(True)
    for j in range(108):
        a=tau*j/108;N=az(a);T=tang(a)
        rows=[]
        for t in [.005,.074,.119,.147,.31,.48,.64,.77,.885,.951,.996]:
            point=p+Z*(h*t)+N*bellrad(True,t)
            w=.0075 if t<.13 else .0048
            rows.append([point+N*d+T*y for d,y in [(-.005,-w),(.006,-w),(.006,w),(-.005,w)]])
        m.loft(rows,GRAPHITE)
    return m
def bands(vac,p,level=0):
    r,h=bell_dim(vac);m=Mesh()
    n=[80,44,24,12][level]
    def ring(t,over,width,key,th=.017):
        y=bellrad(vac,t)+over
        # Keep the inside of each clamp buried in the exterior wall.
        r_bore=bellrad(vac,max(0,t-.5*width/h))-(.032 if vac else .022)
        m.bandring(p+Z*(h*t),y,min(th+over,max(.004,y-r_bore-.004)),width,key,n)
    ring(.994,.028,.049,GRAPHITE if vac else SATIN,.032)
    if vac:
        ring(.131,.028,.048,GRAPHITE)
        if not level:
            ring(.122,.031,.009,BRIGHT)
            ring(.146,.024,.012,SATIN)
            ring(.908,.016,.018,GRAPHITE)
    if level>1:return m
    ring(.008,.006,.012,GRAPHITE)
    ring(.948,.014,.024,SATIN if vac else BRIGHT)
    if not level:
        ring(.973,.032,.013,BLACK)
        ring(.961,.01,.012,BRONZE if not vac else BLACK)
        for i in range(16):
            a=tau*(i+.25)/16
            x=p+Z*(h*.98)+az(a)*(bellrad(vac,.98)+.026)
            m.box(x,(.033,.049,.019),GRAPHITE if i%2 else PANEL,axes(a),.003)
            m.rod(x+az(a)*.008,x+az(a)*.02,.009,BRIGHT,6,smooth=False)
    return m
def upper(vac,p,a,level=0):
    m=Mesh()
    r,h=bell_dim(vac)
    if vac:
        z0=p.z+h+.346
    else:z0=p.z+h+.253
    z1=CEIL-.063
    L=z1-z0
    ax=az(a)
    v=Vec((p.x,p.y,z0))
    n=[48,24,12,8][level]
    def cylinder(ta,tb,ra,rb,k):
        m.rod(v+Z*(ta*L),v+Z*(tb*L),ra,k,n,rb)
    shape=[
        (0.,.191,BLACK),(.048,.19,BLACK),(.079,.214,GRAPHITE),(.118,.231,GRAPHITE),(.168,.238,SATIN),
        (.22,.221,GRAPHITE),(.32,.238,GRAPHITE),(.368,.231,BLACK),(.448,.252,BLACK),(.52,.262,GRAPHITE),
        (.566,.227,SATIN),(.625,.207,GRAPHITE),(.71,.219,BLACK),(.746,.194,BLACK),(.806,.142,GRAPHITE),
        (.837,.143,PANEL),(.875,.146,SATIN),(.915,.115,SATIN),(.965,.108,GRAPHITE),(1.01,.119,GRAPHITE)]
    if level>1:
        cylinder(0.,.7,.225,.25,BLACK);cylinder(.65,1.02,.217,.11,SATIN)
        return m
    if level:shape=shape[::3]+[shape[-1]]
    rows=[m.vert([v+Z*(t*L)+(X*x+Y*y)*rr for x,y in circle(n)]) for t,rr,k in shape]
    for j,(row,nxt) in enumerate(zip(rows,rows[1:])):m.band(row,nxt,shape[j][2],True)
    m.face(rows[0][::-1],RUBBER);m.face(rows[-1],GRAPHITE)
    for t,rr,d,k in [(.168,.247,.026,PANEL),(.348,.256,.035,SATIN),(.522,.288,.064,BLACK),(.71,.244,.042,PANEL),(.812,.182,.047,BLACK),(.91,.134,.039,GRAPHITE)]:
        m.bandring(v+Z*(t*L),rr,.052,d,k,n)
        if not level and t in (.168,.522,.71,.812):
            m.bolt_ring(v+Z*(t*L-d*.52),rr-.016,.008,.016,BRIGHT,20)
    return m
def collector(vac,p,a,level=0):
    # Match the silhouette of the integrated Raptor 3 powerhead and the
    # exposed exterior loop. Unseen manifold internals are left solid.
    m=Mesh();n=[24,12,8][level]
    x=tang(a);y=az(a)
    _,h=bell_dim(vac)
    base=p+Z*(h+(.346 if vac else .253))
    L=CEIL-.063-base.z
    def loc(u,v,t):return base+x*u+y*v+Z*t*L
    def vert(u,v,a,b,r,t,k):m.rod(loc(u,v,a),loc(u,v,b),r,k,n,t)
    # Outboard vertical body and stepped rim.
    vert(.35,-.036,.03,.122,.056,.084,SATIN)
    vert(.35,-.036,.11,.232,.089,.123,GRAPHITE)
    vert(.35,-.036,.223,.265,.127,.137,SATIN)
    vert(.35,-.036,.258,.412,.109,.133,GRAPHITE)
    vert(.35,-.036,.397,.443,.136,.223,BLACK)
    vert(.35,-.036,.439,.536,.216,.207,GRAPHITE)
    vert(.35,-.036,.519,.60,.176,.17,SATIN)
    vert(.35,-.036,.583,.659,.167,.176,GRAPHITE)
    vert(.35,-.036,.656,.702,.173,.136,PANEL)
    vert(.35,-.036,.691,.747,.098,.081,BLACK)
    m.rod(loc(.356,-.036,.488),loc(-.19,-.036,.488),.113,BLACK,n)
    path=[(-.163,.143,.018),(-.204,.182,.018),(-.246,.223,.028),(-.286,.24,.043),(-.312,.246,.075),(-.325,.247,.115),(-.326,.247,.439),(-.319,.247,.50),(-.295,.247,.55),(-.26,.247,.59),(-.204,.247,.619),(-.148,.247,.632),(.12,.247,.632),(.211,.24,.631),(.267,.205,.63),(.301,.15,.63),(.328,.081,.63)]
    m.tube([loc(*q) for q in (path if not level else [path[i] for i in (0,2,4,6,8,10,12,14,16)])],.055,SATIN,14 if not level else 8)
    if level:return m
    for t,r,k in [(.203,.127,BRONZE),(.368,.14,SATIN),(.441,.216,BLACK),(.51,.22,BLACK),(.664,.18,BRIGHT)]:
        m.bandring(loc(.35,-.036,t),r,.045,.017,k,32)
        if t in (.441,.664):m.bolt_ring(loc(.35,-.036,t+.009),r-.019,.008,.023,BRIGHT,16)
    def pipe(ps,rad,k):m.tube([loc(*q) for q in ps],rad,k,8)
    pipe([(-.18,.108,.59),(-.17,.202,.538),(-.157,.252,.451),(-.145,.265,.348),(-.08,.266,.31),(.147,.219,.23),(.306,.108,.19)],.016,PANEL)
    pipe([(.07,.18,.108),(.17,.22,.13),(.193,.205,.165),(.184,.194,.225),(.114,.219,.307),(.099,.229,.389),(.123,.226,.576)],.019,BLACK)
    pipe([(-.123,-.135,.306),(-.16,-.244,.319),(-.102,-.303,.355),(.185,-.273,.361),(.211,-.243,.438),(.215,-.194,.553)],.031,PANEL)
    pipe([(-.104,.058,.712),(-.248,.021,.65),(-.282,-.028,.511),(-.249,-.133,.452),(-.12,-.159,.291)],.041,GRAPHITE)
    for u in [.127,.189]:
        m.rod(loc(u-.014,.247,.632),loc(u+.03,.247,.632),.067,BRIGHT,24)
    m.rod(loc(-.323,.247,.442),loc(-.323,.247,.482),.06,GRAPHITE,20)
    for i in range(16):
        aa=tau*i/16
        m.box(base+az(aa)*.145+Z*(L*.843),(.026,.060,.023),SATIN,axes(aa))
    return m
def build_engine(i,vac,a,p):
    label=engine_name(i);seat=Vec((p.x,p.y,CEIL-.08));c=Mesh(COL)
    r,h=bell_dim(vac)
    c.rod(p,p+Z*h,r,n=14,r1=bellrad(vac,1))
    c.rod(p+Z*h,seat,.285,n=12,r1=.269)
    ob=primary(bellmesh(vac,p),label,ENG,seat,SRCS,c)
    ob['family']='Raptor 3';ob['vacuum']=vac;ob['gimbal']=not vac
    ob['breakout']='nozzle';ob['exit_radius_m']=r
    newpart(ob,'Rim',bands(vac,p),SRCS)
    if vac:newpart(ob,'Channels',bell_ribs(p),SRCS)
    newpart(ob,'Head',upper(vac,p,a),SRCS)
    newpart(ob,'Loop',collector(vac,p,a),SRCS)
    em=empty(f'S43_Exit_{i:02}',p,sub(ENG),ob,'CIRCLE',r-.046)
    em['role']='exhaust';em['radius_m']=r;em['direction']=(0.,0.,-1.)
    return dict(id=i,primary=label,socket=em.name,exit=list(p),radius=r,roblox=[3.5*p.x,3.5*p.z,-3.5*p.y],gimballed=not vac,cluster='Vacuum' if vac else 'Core')

