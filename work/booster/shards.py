"""Separate, reusable VFX fragment library. Damage silhouettes are illustrative."""
from geom import *
from metrics import audit
from fbx_ops import to_stud
CATEGORIES=[('Large','L',[3.60,3.25,4.20,2.91,2.32,3.58,2.79,3.42,2.45,2.1,2.64,2.21]),
            ('Medium','M',[1.51,1.13,1.76,1.19,1.05,1.42,1.36,1.33,.96,.94,1.27,1.18]),
            ('Small','S',[.48,.31,.42,.34,.38,.29,.51,.43,.26,.21,.33,.37])]
FAMILIES=['HullFold','HullPeel','SeamStrip','Flange','FinCell','Loom','Tubular','Chine','ArcBand','Junction','Sliver','BellLip']
def foil(g,rg,ix,cat):
    n=[10,8,6][cat]
    m=[5,4,3][cat]
    h={0:.66,1:.462,2:.245,10:.44,11:.605}.get(ix,.56)
    thick=[.0085,.013,.019][cat]
    step=.7 if ix==1 else .48
    phase=rg.random()*tau
    coords=[]
    # A torn strip with nonuniform edges and a bent corner. Keep tessellation
    # coarse enough for a few hundred copies in an effects pool.
    for i in range(n+1):
        u=i/n
        up=rg.uniform(.84,1.08)
        bot=rg.uniform(-.15,.125)
        row=[]
        for j in range(m+1):
            v=j/m
            x=u+(.055*rg.uniform(-1,1) if i in (0,n) else 0.)
            y=h*((1-v)*bot+v*up)
            x+=.20*(v-.5)*(1.-u*.33)
            x,y=x-.5,y-h*.5
            if ix==0:
                z=x*x*.35+abs(v-.35)*.135+.014*cos(u*5+phase)
            elif ix==1:
                alpha=(u-.5)*2.31
                z=sin(alpha)*y+.24*u**2
                y=cos(alpha)*y
            elif ix==2:
                z=.16*abs(u-.62)+.24*max(0.,u-.62)+.21*v*(u-.5)
                y*=1.-u*.42
            elif ix==10:
                x-=.082*cos(5*y)
                y*=1.018-.76*u
                z=.17*sin(u*3+phase)+.27*abs(y-.045)
            elif ix==11:
                theta=(u-.5)*(1.97-cat*.32)+.036*sin(v*3+phase)
                r=.582-.17*v-.059*v*v
                x=r*sin(theta);z=r*cos(theta)-.33+.027*sin(v*3)
            z+=rg.uniform(-.013,.013) if i*j*(i-n)*(j-m)==0 else 0.
            row.append(V((x,y,z)))
        coords.append(row)
    layers=[]
    for side in [-1,1]:
        rows=[g.row([p+Z*(side*thick/2) for p in row]) for row in coords]
        layers.append(rows)
        for i in range(n):
            for j in range(m):
                q=[rows[i][j],rows[i+1][j],rows[i+1][j+1],rows[i][j+1]]
                uv=[(.037+.91*a/n,.019+.92*b/m) for a,b in [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]]
                slot=(16 if side>0 else 17) if ix==11 else ((ix+cat)%4 if side>0 else 3)
                g.face(q,slot,uv,s=ix in (0,1,11))
    def loop(r):
        return [r[i][0] for i in range(n)]+[r[n][j] for j in range(m)]+[r[i][m] for i in range(n,0,-1)]+[r[0][j] for j in range(m,0,-1)]
    g.link(loop(layers[0]),loop(layers[1]),0)
def cell(g,rg,cat):
    nn=[4,3,2][cat]
    h=.185
    for i in range(nn+1):
        for j in range(nn+1):
            x=i/nn;y=j/nn
            def p(k,l):return V(((k-l)/nn,(k+l)/nn,.18*((k-l)/nn)**2))
            if i+j>=nn+1:continue
            if j<nn:g.beam(p(i,j),p(i,j+1),.021,.189,4,hint=X)
            if i<nn:g.beam(p(i,j),p(i+1,j),.023,.188,4,hint=Y)
    g.beam((-1.,1,.18),(1.,1,.18),.023,.189,3,hint=Y)
def flange(g,rg,cat):
    g.pipe([(-.5,-.18,0),(-.15,-.18,.03),(.44,-.18,-.1)],.044,3,8)
    pts=[(-.48,-.18,.0),(-.49,.2,0),(-.28,.31,0),(.12,.23,0),(.44,-.18,.0)]
    g.prism(pts,Z*.025,0)
    g.beam((-.5,-.18,-.014),(.44,-.18,-.014),.025,.20,7,hint=Y)
    for k in range(6-cat):
        g.wheel((-.41+k*.115,-.118,.04),.022,.034,Z,6,3)
def loom(g,rg,cat):
    n=[3,2,1][cat]
    for i in range(n):
        a=i*.092
        pts=[(-.53+rg.uniform(-.06,.06),.17+a,.19),(-.36,-.008+a,.016),(-.15,a,0),(.29,a,0),(.42+rg.uniform(.01,.06),a-.074,rg.uniform(-.03,.037))]
        g.pipe(soften(pts,.09,2),.035,4 if i%2 else 3,7)
        if i==0:g.wheel((-.103,a,0),.041,.061,X,8,0)
    g.box((.19,(n-1)*.046,0),(.084,n*.092+.017,.110),0,(X,Y,Z),.023)
def truss(g,rg,cat):
    pts=[V((-.5,.018,.087)),V((-.43,.01,.038)),V((-.235,.0,0)),V((.28,-.019,.0)),V((.50,-.193,-.07))]
    g.pipe(pts,[.026,.027,.048,.048,.043],0,10)
    g.wheel((-.445,.01,.05),.053,.11,Y,9,3)
    g.wheel((-.445,.01,.05),.023,.14,Y,8,1)
    if cat==0:
        g.beam(pts[1],(.358,.27,.087),.056,.088,0)
        g.beam((.358,.27,.087),(.361,.28,.113),.093,.089,3)
def chine(g,rg,cat):
    start=[(-.5,-.16,.07),(-.5,.12,.07),(-.5,.18,.027),(-.5,.18,-.25),(-.5,-.15,-.25)]
    g.prism(start,X*.83,3 if cat%2 else 0)
    g.beam((-.5,.123,.071),(.33,.123,.071),.028,.025,1,hint=Y)
    for k in range(4):
        g.beam((-.415+.207*k,.18,-.237),(-.415+.207*k,.18,.034),.008,.009,2,hint=X)
    g.beam((.324,.135,.07),(.49,-.17,-.07),.043,.039,1,hint=Y)
def arc_piece(g,rg,cat):
    angle=[58,102,169][cat];rr=1./(2*sin(radians(angle*.5)))
    g.arc(OR,-angle*.5,angle*.5,rr,-.072,.072,.035,0,14)
    for z in [-.068,.068]:g.arc(OR,-angle*.5,angle*.5,rr+.018,z-.015,z+.015,.135,3,14)
    for aa in np.linspace(-angle*.456,angle*.456,8-cat):
        g.wheel(rad(aa)*rr,.024,.044,rad(aa),6,2)
def junction(g,rg,cat):
    g.box((0,0,0),(.36,.519,.235),2,(X,Y,Z),.052,2)
    g.box((0,0,.123),(.281,.422,.046),4,(X,Y,Z),.047,1)
    for y in [-.147,0.,.147]:
        g.pipe([(-.44,rg.uniform(-.05,.042)+y,rg.uniform(-.15,.116)),(-.24,y,0.),(.31,y,0.),(.52+rg.uniform(-.06,.045),y-.11,rg.uniform(-.04,.075))],.043,3,7)
    for y in [-.16,.16]:
        for x in [-.104,.104]:g.wheel((x,y,.148),.023,.029,Z,6,1)
def fragment(ix,cat):
    rg=random.Random(7616+ix*74+cat*319)
    g=G('Shell' if ix in (0,1,2,10) else 'Raptor' if ix==11 else 'Structure')
    if ix in (0,1,2,10,11):foil(g,rg,ix,cat)
    else:{3:flange,4:cell,5:loom,6:truss,7:chine,8:arc_piece,9:junction}[ix](g,rg,cat)
    if cat and ix in [3,4,5,6,7,8,9]:
        # Break the regular manufactured sections differently at each size.
        # Apply a smooth bend to all parts of a piece to keep their joins intact.
        for p in g.v:
            p.z+=(.15*cat)*p.x*p.x+(.064*(-1)**cat)*p.y
            p.y+=(.16 if cat==1 else -.19)*max(p.x-.08,0)
    return g
def normalize(g,extent,pos):
    # Set the local pivot to the midpoint of the actual extent of the fragment.
    vs=np.array(g.v)
    c=(np.min(vs,axis=0)+np.max(vs,axis=0))*.5
    vs=(vs-c)*extent/max(np.ptp(vs,axis=0))
    g.v=[V(v)+pos for v in vs]
    vals,dirs=np.linalg.eigh(np.cov(vs.T))
    dirs=dirs[:,::-1]
    if np.linalg.det(dirs)<0:dirs[:,2]*=-1
    pts=vs@dirs
    cp=(np.min(pts,axis=0)+np.max(pts,axis=0))/2
    g2=prox();g2.box(V(dirs@cp)+pos,tuple(np.ptp(pts,axis=0)),0,tuple(map(V,dirs.T)))
    return g2
def library():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.name='B23 | Reusable breakup pieces';sc.unit_settings.system='METRIC'
    sc.unit_settings.scale_length=1.
    def coll(n,p=None):
        c=bpy.data.collections.new(n);(p or sc.collection).children.link(c)
        return c
    master=coll('B23_Fragments')
    col=coll('B23_FragmentCollision');col.hide_render=True;col.hide_viewport=True
    actor=bpy.data.objects.new('B23_FragmentLibrary',None);master.objects.link(actor);actor['role']='root'
    actor['origin_m']=[0.,0.,0.]
    visuals=[];proxies=[];data=[]
    for j,(size,slug,dims) in enumerate(CATEGORIES):
        g0=coll('B23_Frag_'+size,master)
        stride=[4.88,2.01,.651][j]
        y0=[6.31,-1.162,-4.95][j]
        for ix,extent in enumerate(dims):
            g=fragment(ix,j)
            p=V((stride*((ix%6)-2.5),y0-stride*(ix//6),0.))
            pp=normalize(g,extent,p)
            n=f'B23_Frag_{slug}{ix+1:02d}_{FAMILIES[ix]}'
            ref=['V3-BARREL','V3-BARREL','V3-BARREL','V3-AFT','V3-FIN','V3-AFT','V3-TRUSS','V3-CHINE','V3-TRUSS','V3-AFT','V3-BARREL','V3-RAPTOR'][ix]
            ob=g.output(n,g0,actor,p,'fragment',ref+', VFX')
            ob['size_class']=size;ob['stock_index']=ix+12*j;ob['proxy']='COL_'+n
            cp=pp.output('COL_'+n,col,ob,p,'fragmentProxy',ref+', VFX',n)
            cp.display_type='WIRE';cp.hide_render=True
            data.append(dict(name=n,size=size,largest_dimension_m=extent,triangles=ob['tris'],pivot_m=list(p),pivot_stud=to_stud(p),material=ob.data.materials[0].name,proxy=cp.name))
            visuals.append(ob);proxies.append(cp)
    # A separate display of linked instances demonstrates the reuse budget.
    # Hidden in both render and viewport. Excluded from the exported stock FBXs.
    scatter=coll('B23_Example_288')
    scatter.hide_render=True;scatter.hide_viewport=True
    rng=random.Random(16002123)
    samples=[]
    for i in range(288):
        size=0 if i<24 else 1 if i<96 else 2
        stock=visuals[size*12+i%12]
        ob=stock.copy();ob.data=stock.data;ob.name=f'B23_Sample_{i+1:03d}';ob.parent=None
        theta=tau*i*.61803398875
        dist=rng.uniform(2.0,8.6) if size==0 else rng.uniform(2.4,14.5)
        y=dist*.57*sin(theta)
        loc=V((dist*cos(theta),y,rng.uniform(-5.25,5.25)+.4*(dist-5)))
        ob.location=loc;ob.rotation_euler=tuple(rng.uniform(-pi,pi) for k in range(3))
        scale=rng.uniform(.63,1.05);ob.scale=(scale,scale,scale)
        ob['role']='example';ob['origin_m']=list(loc);ob['template']=stock.name
        if 'proxy' in ob:del ob['proxy']
        scatter.objects.link(ob)
        samples.append(dict(template=stock.name,offset_m=list(loc),euler_xyz=list(ob.rotation_euler),scale=scale))
    bpy.context.view_layer.update()
    assert len(visuals)==len(proxies)==36 and len(scatter.objects)==288
    assert len({o.data for o in scatter.objects})==36
    assert all(o.parent==actor and len(o.users_collection)==1 and len(o.data.materials)==1 and (o.matrix_world.translation-V(o['origin_m'])).length<1e-5 for o in visuals)
    assert all(p.parent in visuals and p.parent['proxy']==p.name for p in proxies)
    stats=audit(visuals);stats['proxy_triangles']=audit(proxies)['triangles']
    stats['templates']=36;stats['linked_examples']=288;stats['proxy_count']=36
    stats['max_tris']=max(o['tris'] for o in visuals)
    stats['class_counts']={'Large':12,'Medium':12,'Small':12}
    for ob in visuals:
        assert len([n for n in ob.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE' and n.image])==4
    (W/'fragments.json').write_text(json.dumps({'library':data,'linked_examples':samples,'checks':stats},indent=2))
    return sc,stats

