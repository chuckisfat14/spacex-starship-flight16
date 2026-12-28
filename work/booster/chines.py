"""Four unequal fins along the lower barrel and the single upper raceway."""
from sections import *
SOURCE='F16-CATCH, F16-LIFT, V3-CHINE'
BASE=5.45
def chine(ctx,suffix,a,high_z):
    w=rad(a);t=tan(a);long=suffix.startswith('Tall');isHigh=ctx.lod==0
    z0=BASE;z1=high_z
    outer=5.85;inner=4.439
    top=1.45 if long else 1.12
    width=.752 if long else 1.08;hw=width*.5
    w0=(.998 if long else 1.31)*.5
    def xz(y,r,z):return w*r+t*y+Z*z
    centre=xz(0,4.96,(z1+z0)/2)
    shell=G();proxy=prox()
    # A folded return at both edges, with diagonal lead-in and tail.
    edge=.063
    outline=[(-w0,inner),(-w0,4.59),(-hw,outer-.089),(-hw+edge,outer),
             (hw-edge,outer),(hw,outer-.089),(w0,4.59),(w0,inner)]
    if ctx.lod==2:outline=[(-w0,inner),(-hw,outer),(hw,outer),(w0,inner)]
    def low(r):return z0+(r-inner)/(outer-inner)*.964
    def high(r):return z1-(r-inner)/(outer-inner)*top
    cuts=[low(outer)]
    n=20 if long else 16
    cuts.extend(low(outer)+(high(outer)-low(outer))*k/n for k in range(1,n))
    if ctx.lod==2:cuts=[]
    else:cuts=cuts[1:]
    def curve(g,z=None,top=False,profile=outline):
        return g.row([xz(y,r,z if z!=None else (high(r) if top else low(r))) for y,r in profile])
    prev=curve(shell)
    shell.cap(prev,3 if long else 7,True)
    for z in cuts+[None]:
        cur=curve(shell,z,True)
        for i in range(len(cur)):
            j=(i+1)%len(cur)
            if len(outline)==8:
                slot=3 if long else 0
                if i in (0,6):slot=2
                if i in (2,4):slot=1 if long else 0
                if long and i==3:slot=2
            else:slot=2 if long else 0
            shell.face([prev[i],prev[j],cur[j],cur[i]],slot,[(0.,0.),(1.,0.),(1.,1.),(0.,1.)])
        prev=cur
    shell.cap(prev,0)
    simple=[(-w0,inner),(-hw,outer),(hw,outer),(w0,inner)]
    lower=curve(proxy,profile=simple);upper=curve(proxy,None,True,simple)
    proxy.link(lower,upper);proxy.cap(lower,reverse=True);proxy.cap(upper)
    ob=ctx.primary(shell,'B23_Chine_'+suffix,'05_Chines',centre,SOURCE,proxy)
    ob['azimuth_deg']=a;ob['tip_z']=z1
    if ctx.lod<2:
        edges=G()
        for side in [-1,1]:
            # Narrow stainless return on the edges below the chamfer.
            edges.beam(xz(side*(hw-.068),outer+.003,low(outer)),xz(side*(hw-.068),outer+.003,high(outer)),.026,.024,1 if long else 0,hint=t)
            edges.beam(xz(side*w0,4.545,low(4.545)),xz(side*w0,4.545,high(4.545)),.052,.044,3 if long else 0,hint=t)
            edges.beam(xz(side*w0,4.52,high(4.52)),xz(side*(hw-.06),outer,high(outer)),.053,.033,0,hint=t)
            edges.beam(xz(side*w0,4.52,low(4.52)),xz(side*(hw-.06),outer,low(outer)),.046,.028,3,hint=t)
        for z in cuts:
            edges.beam(xz(-hw+.065,outer+.004,z),xz(hw-.065,outer+.004,z),.013,.012,4 if long else 3,hint=w)
            for side in [-1,1]:
                edges.beam(xz((w0+.002)*side,4.587,z),xz((hw+.002)*side,outer-.089,z),.013,.011,2 if long else 3,hint=Z)
                if isHigh:
                    edges.beam(xz((hw+.003)*side,outer-.09,z),xz((hw-.060)*side,outer+.002,z),.013,.011,2 if long else 3,hint=Z)
        if isHigh:
            # Rolled lip at leading and trailing bevels.
            for z in (low(outer),high(outer)):
                edges.box(xz(0,outer+.008,z),(width-.113,.019,.034),1,(t,w,Z))
        ctx.detail(edges,'B23_Chine_'+suffix+'_FoldedEdges',ob,SOURCE)
    if isHigh:
        spots=G()
        for side in [-1,1]:
            for z in np.linspace(low(outer)+.05,high(outer)-.05,n*7):
                spots.wheel(xz(side*(hw-.099),outer+.0005,z),.009,.006,w,6,1 if long else 3)
        ctx.detail(spots,'B23_Chine_'+suffix+'_Fasteners',ob,SOURCE)
def raceway(ctx):
    bottom=35.78;top=68.36;w=Y;t=-X
    p=Y*4.578+Z*(.5*(bottom+top))
    shell=G();proxy=prox()
    # The fairing has a narrow flat front, shallow beveled shoulders and inset rails.
    def profiles(g):
        xy=[(-.347,4.473),(-.345,4.586),(-.279,4.682),(.279,4.682),(.345,4.586),(.347,4.473)]
        g.prism([t*x+w*y+Z*bottom for x,y in xy],Z*(top-bottom),3)
    profiles(shell);profiles(proxy)
    for side in [-1,1]:
        shell.box(p+.105*Y+side*.26*t,(.05,.031,top-bottom),0,(t,w,Z))
    if ctx.lod<2:
        for k in range(18):
            z=bottom+(top-bottom)*(k+.5)/18
            shell.box(w*4.683+Z*z,(.471,.012,(top-bottom)/18-.018),0,(t,w,Z))
            if ctx.lod==0:
                for side in [-1,1]:
                    for j in (-.435,.435):
                        shell.wheel(w*4.693+t*side*.195+Z*(z+j),.014,.02,w,6,2)
    ob=ctx.primary(shell,'B23_Raceway','05_Chines',p,SOURCE,proxy)
    ob['azimuth_deg']=180.
    # Shallow tube on the lower barrel, segmented at each detachable section.
    for n,a,b in [('Skirt',1,2)]+SECTIONS:
        lo=max(BASE+.61,Z0+(a-1)*PITCH)
        hi=min(bottom+.03,Z0+b*PITCH)
        if hi-lo<.01:continue
        g=G();c=Y*4.587+Z*((lo+hi)*.5)
        g.rod(Y*4.587+Z*lo,Y*4.587+Z*hi,.104,3,ctx.L(22,10,6))
        if n=='Skirt':
            for side in [-1,1]:
                g.pipe(soften([Y*4.587+Z*(lo+.125),Y*4.587+Z*(lo-.029),
                        Y*4.58+Z*(BASE+.217)+X*(side*.344),
                        Y*4.58+Z*(BASE-.035)+X*(side*.344)],.11,ctx.L(5,2,1)),.074,3,ctx.L(16,8,6))
        if ctx.lod<2:
            for z in np.arange(lo+.128,hi,.93):
                g.wheel(Y*4.587+Z*z,.114,.048,Z,ctx.L(16,8,6),0)
                if ctx.lod==0:g.box(Y*4.514+Z*z,(.256,.083,.05),3)
        if n!='Skirt':ctx.detail(g,'B23_Pipe_'+n,zone_for(a),SOURCE,c,'05_Chines')
        else:ctx.detail(g,'B23_Pipe_Y','B23_Chine_Tall_R',SOURCE,c,'05_Chines')
def chines(ctx):
    for n,a,z in CHINES:chine(ctx,n,a,z)
    raceway(ctx)
def attach_fork(ctx):
    fork=ctx.obj('B23_Pipe_Y')
    skirt=ctx.obj('B23_Skirt')
    fork.parent=skirt;fork.location=V(fork['origin_m'])-V(skirt['origin_m']);fork['owner']=skirt['owner']

