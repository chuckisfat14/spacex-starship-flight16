"""Flight 16 fins · clipped strip grids, recessed teeth underneath and two lifting bars."""
from sections import *
SOURCE='F16-CATCH, F16-STACK, V3-FIN'
W0=2*FIN_HW
LEN=FIN_OUT-FIN_IN
ROOT=.300
CROSS=FIN_HW-ROOT
P=W0/8
TIP=.424
OUTLINE=[(0,-ROOT),(CROSS,-FIN_HW),(LEN-TIP,-FIN_HW),(LEN,-FIN_HW+TIP),
         (LEN,FIN_HW-TIP),(LEN-TIP,FIN_HW),(CROSS,FIN_HW),(0,ROOT)]
CENTRE=[(0,-ROOT),(CROSS,0),(0,ROOT)]
def line_range(m,c,outline,trim=.0):
    # Intersect with the closed CCW outline halfplanes.
    lo,hi=-1e6,1e6
    for (x1,y1),(x2,y2) in zip(outline,outline[1:]+outline[:1]):
        dx=x2-x1;dy=y2-y1
        b=dx*(c-y1)+dy*x1-trim*hypot(dx,dy)
        a=dx*m-dy
        if abs(a)<1e-6:
            if b<0:return None
        elif a>0:lo=max(lo,-b/a)
        else:hi=min(hi,-b/a)
    return (lo,hi) if hi-lo>.002 else None
def panel(g,ctx,pos,start,end,slot,t=.025,part='internal',slope=0,tilt=False,z_shift=0.):
    # Each metal sheet is a closed strip. Dips are sampled along each individual
    # wall, leaving the underside scalloped without moving vertices on the top.
    x0,y0=start;x1,y1=end
    le=hypot(x1-x0,y1-y0);dx=(x1-x0)/le;dy=(y1-y0)/le
    high=ctx.lod==0
    samples=[(0,0)]
    if high:
        if part=='internal':
            period=P/sqrt(2)
            s0=((x0-CROSS)*sqrt(2))%period
            cuts=[0]+[period*i-s0 for i in range(1,int((le+s0)/period)+1) if .04<period*i-s0<le-.04]+[le]
        else:
            period=P/sqrt(2) if part=='angle' else P
            count=max(1,round(le/period))
            cuts=[le*i/count for i in range(count+1)]
        for a,b in zip(cuts,cuts[1:]):
            if b-a<.070:
                samples.append((b,0));continue
            k=2 if part=='cross' else 6
            for j in range(1,k+1):
                u=j/k
                h=(1.-abs(2*u-1)) if part=='cross' else sqrt(max(0,1-(2*u-1)**2))
                samples.append((a+(b-a)*u,h*min(.197,(b-a)*.65)))
    else:samples.append((le,0))
    prev=None
    for step,dip in samples:
        x=x0+dx*step;y=y0+dy*step
        def p(side,dep):
            y_tilt=(-dep*.083 if tilt and part=='internal' else 0)
            return pos(x-dy*t*side*.5,y+dx*t*side*.5+y_tilt,dep+z_shift)
        row=g.row([p(-1,-.26+dip),p(1,-.26+dip),p(1,.26),p(-1,.26)])
        if prev is None:g.cap(row,slot,True)
        else:g.link(prev,row,slot,False,old/le,step/le,4)
        old=step;prev=row
    g.cap(row,slot)
def primary_grid(ctx,a,name):
    w=rad(a);t=tan(a);p0=w*FIN_IN+Z*ZFIN
    def pos(x,y,z):return p0+x*w+y*t+z*Z
    vis=G();proxy=prox();high=ctx.lod==0
    proxy.prism([pos(x,y,-.26) for x,y in OUTLINE],Z*.52,0)
    vis.prism([pos(x,y,-.27) for x,y in CENTRE],Z*.54,4)
    # Outer wall centerlines offset by half wall stock, including beveled corners.
    x=[(.012,-ROOT+.009),(CROSS+.009,-FIN_HW+.018),(LEN-TIP-.009,-FIN_HW+.018),
       (LEN-.018,-FIN_HW+TIP+.009),(LEN-.018,FIN_HW-TIP-.009),
       (LEN-TIP-.009,FIN_HW-.018),(CROSS+.009,FIN_HW-.018),(.012,ROOT-.009)]
    for i,(p,q) in enumerate(zip(x,x[1:])):
        panel(vis,ctx,pos,p,q,4,.036,'angle' if i in (0,2,4,6) else 'edge',z_shift=.0015*(i%2))
    panel(vis,ctx,pos,(CROSS,-FIN_HW+.016),(CROSS,FIN_HW-.016),2,.032,'cross',z_shift=.003)
    if high:
        for side in [-1,1]:
            vis.beam(pos(.0,side*.27,-.004),pos(CROSS,0,-.004),.055,.555,2,hint=w)
    vis.wheel(p0+.02*w,.272,.247,w,ctx.L(48,20,10),4)
    vis.wheel(p0+.083*w,.298,.035,w,ctx.L(48,20,10),3)
    if name!='Rudder':
        # Torso and steel bar hang below the fin root, not a separate pin on the barrel.
        z=ZPAD-ZFIN
        vis.box(pos(PADX-FIN_IN,0,z+.295),(.204,.211,.464),3,(w,t,Z),.031 if high else 0,2)
        vis.box(pos(PADX-FIN_IN,-.205,z+.053),(.178,.569,.106),0,(w,t,Z),.039 if high else 0,3)
        if high:
            vis.box(pos(PADX-FIN_IN,-.013,z+.13),(.192,.214,.057),1,(w,t,Z),.032,2)
            vis.box(pos(PADX-FIN_IN,0,-.27),(.231,.278,.114),4,(w,t,Z),.038,2)
            vis.wheel(pos(PADX-FIN_IN+.098,-.023,z+.19),.032,.016,w,8,1)
        proxy.box(pos(PADX-FIN_IN,-.205,z+.055),(.178,.569,.11),0,(w,t,Z))
        proxy.box(pos(PADX-FIN_IN,0,z+.30),(.204,.211,.43),0,(w,t,Z))
    ob=ctx.primary(vis,'B23_Fin_'+name,'04_Fins',p0,SOURCE,proxy)
    ob['shaft_axis']=list(w);ob['azimuth_deg']=a
    ob['lift_pin']=name!='Rudder'
    if name!='Rudder':ob['catch_point_m']=list(w*PADX+Z*ZPAD)
    # Clipped positive- and negative-slope sheets around the triangular root.
    g=G()
    for m in (1,-1):
        for j in range(-12,13):
            c=j*P-m*CROSS
            span=line_range(m,c,OUTLINE,.016)
            if span is None:continue
            x0,x1=span
            skip=line_range(m,c,CENTRE)
            if skip and skip[0]<=x0+.004:x0=skip[1]
            elif skip and skip[0]<x1:
                if skip[0]-x0>.055:panel(g,ctx,pos,(x0,x0*m+c),(skip[0],skip[0]*m+c),4,.018,'internal',m,name=='Rudder',-.0016 if m<0 else -.0008)
                x0=skip[1]
            if x1-x0>.055:panel(g,ctx,pos,(x0,x0*m+c),(x1,x1*m+c),4,.018,'internal',m,name=='Rudder',-.0016 if m<0 else -.0008)
    ctx.detail(g,'B23_Fin_'+name+'_Grid',ob,SOURCE)
    return ob
def fins(ctx):
    for suffix,a in FINS:
        ob=primary_grid(ctx,a,suffix)
        w=rad(a);t=tan(a)
        g=G();p=w*4.472+Z*ZFIN
        g.wheel(p+w*.040,.604,.16,w,ctx.L(72,32,16),3)
        g.wheel(p+w*.102,.47,.11,w,ctx.L(64,24,14),4)
        if ctx.lod<2:
            g.ring(p+w*.128,.508,.047,.117,2,w,ctx.L(72,32,16))
            g.ring(p+w*.159,.381,.046,.033,0,w,ctx.L(64,24,12))
        if not ctx.lod:
            for j in range(36):
                a0=j*pi/18;inplane=t*cos(a0)+Z*sin(a0)
                g.wheel(p+w*.121+inplane*.554,.038,.047,w,8,4)
                g.wheel(p+w*.149+inplane*.554,.021,.017,w,6,0)
            for j in range(15):
                a0=j*tau/15
                g.wheel(p+w*.163+(t*cos(a0)+Z*sin(a0))*.399,.021,.021,w,6,7)
        ctx.detail(g,'B23_Fin_'+suffix+'_Bearing',zone_for(34),SOURCE,p,'04_Fins')
        if ctx.lod==0:
            g=G();c=w*4.497+Z*(ZFIN+1.98)
            g.wheel(c,.212,.052,w,48,3)
            g.ring(c+.033*w,.204,.054,.036,0,w,48)
            g.wheel(c+.034*w,.135,.028,w,48,5)
            for j in range(12):
                a0=j*tau/12
                g.wheel(c+w*.055+(t*cos(a0)+Z*sin(a0))*.174,.014,.017,w,6,1)
            ctx.detail(g,'B23_Fin_'+suffix+'_Port',zone_for(35),SOURCE,c,'04_Fins')

