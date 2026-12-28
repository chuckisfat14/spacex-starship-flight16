"""Visible Raptor 3 exterior for Flight 16, with separate local gimbal pivots."""
from geom import *
from interfaces import name
ENGSRC='F16-ENG, V3-ARRAY, V3-AFT, V3-RAPTOR'
EXTERIOR=[(.650,0),(.647,.048),(.641,.1),(.624,.20),(.604,.30),(.579,.40),
          (.552,.50),(.521,.60),(.487,.7),(.451,.8),(.411,.90),(.370,1.0),(.351,1.054),
          (.344,1.124),(.343,1.175)]
def shell(g,p,ctx,axis):
    # Rolled lip, curved profile, inner lining and a recessed shadowed throat.
    hi=ctx.lod==0
    ext=ctx.L(EXTERIOR,[EXTERIOR[i] for i in [0,3,6,9,11,14]],[EXTERIOR[i] for i in [0,6,11,14]])
    jacket=ctx.L([(.293,1.265),(.206,1.39),(.163,1.464),(.157,1.52),(.117,1.52),(.116,1.346),(.176,1.266),(.269,1.16)],
                 [(.182,1.412),(.117,1.46),(.116,1.346),(.269,1.16)],
                 [(.148,1.438),(.118,1.408)])
    inner=ctx.L([(.320,1.075),(.348,.998),(.390,.90),(.432,.798),(.469,.699),(.502,.60),(.534,.5),(.56,.40),
                 (.585,.30),(.605,.2),(.623,.1),(.632,.019),(.634,0)],
                [(.347,1.0),(.49,.639),(.585,.30),(.632,0)],
                [(.352,.99),(.63,0)])
    profile=ext+jacket+inner
    maps=[]
    for i,(r,z) in enumerate(profile):
        j=(i+1)%len(profile);z1=profile[j][1]
        if i<len(ext)-1:
            maps.append((16,True,z/1.178,z1/1.178,1))
        elif i<len(ext)+len(jacket)-1:
            maps.append((2,True,0,1,1))
        elif j!=0:
            maps.append((17,True,min(z/1.44,1),min(z1/1.44,1),1))
        else:maps.append((0,False,.2,.25,1))
    g.lathe(p,profile,ctx.L(64,28,12),2,True,hint=axis,mapping=maps)
    g.wheel(p+Z*1.425,.135,.023,Z,ctx.L(28,12,8),6)
    if hi:
        g.ring(p+.024*Z,.651,.010,.016,3,Z,64)
        g.ring(p+1.083*Z,.354,.013,.021,3,Z,48)
def manifold(g,p,ctx):
    high=ctx.lod==0
    n=ctx.L(36,18,10)
    if high:
        g.torus(p+Z*1.199,.356,.055,3,Z,52,10)
        g.torus(p+Z*1.462,.219,.055,0,Z,36,9)
        for h,r in [(1.13,.355),(1.269,.302),(1.622,.218),(1.718,.218)]:
            g.ring(p+h*Z,r+.009,.036,.036,3,Z,36)
            g.ring(p+h*Z,r+.013,.010,.012,0,Z,36)
    elif ctx.lod==1:
        g.wheel(p+Z*1.199,.409,.104,Z,24,3)
        g.wheel(p+Z*1.462,.271,.094,Z,18,0)
        for z in (1.629,1.713):g.wheel(p+Z*z,.224,.034,Z,16,3)
    else:g.wheel(p+Z*1.191,.404,.101,Z,12,3)
    profile=ctx.L(
      [(.157,1.46),(.169,1.529),(.198,1.567),(.207,1.603),(.207,1.748),(.231,1.789),
       (.273,1.837),(.291,1.858),(.296,1.927),(.287,1.977),(.239,1.993),(.239,2.029),
       (.207,2.048),(.195,2.112),(.167,2.233),(.175,2.313),(.219,2.399),(.241,2.427),
       (.239,2.482),(.204,2.534),(.204,2.572),(.185,2.60)],
      [(.16,1.44),(.203,1.60),(.2,1.72),(.284,1.86),(.29,1.98),(.19,2.09),(.174,2.31),(.23,2.43),(.24,2.597)],
      [(.16,1.419),(.28,1.902),(.24,2.595)])
    mapping=[(3 if 1.823<=z<=2.055 or z>=2.403 else 2,True,0.,1.,1) for r,z in profile[:-1]]
    g.lathe(p,profile,n,3,False,mapping=mapping)
    if ctx.lod<2:
        g.wheel(p+Z*2.021,.257,.039,Z,n,0)
        g.wheel(p+Z*2.576,.254,.051,Z,n,3)
    if high:
        g.ring(p+Z*1.93,.302,.026,.019,7,Z,n)
        g.ring(p+Z*2.409,.246,.022,.024,0,Z,n)
        g.ring(p+Z*2.577,.257,.02,.015,0,Z,n)
        for k in range(16):
            u=rad(22.5*k)
            g.wheel(p+u*.231+Z*2.051,.0155,.027,Z,6,1)
        for k in range(13):
            u=rad(360*k/13)
            g.wheel(p+u*.240+Z*2.469,.037,.029,u,10,0)
            g.wheel(p+u*.255+Z*2.469,.025,.007,u,8,4)
def exposed(g,p,ctx,w,t,gimbal):
    hi=ctx.lod==0
    def pt(x,r,h):return p+t*x+w*r+Z*h
    def tube(coords,r,mat,ease,n=10):
        q=[pt(x,y,z) for x,y,z in coords]
        g.pipe(soften(q,ease,5) if hi else q,r,mat,n if hi else 6)
    if hi:
        tube([(.175,.029,2.057),(.493,.035,2.068),(.595,.023,1.985),(.595,.006,1.542),
              (.462,.00,1.462),(.230,0,1.462)],.0445,0,.108,12)
        tube([(-.201,.018,1.84),(-.39,.028,1.838),(-.439,-.012,1.735),(-.437,-.003,1.340),
              (-.371,-.015,1.223),(-.334,.0,1.203)],.043,0,.102,12)
        # Union sleeves at each visible end of a loop.
        for side,x,h in [(-1,.292,1.84),(1,.298,1.46),(1,.346,2.06)]:
            g.wheel(pt(x*side,.015,h),.061,.081,t,14,3)
            g.wheel(pt((x+.022)*side,.015,h),.066,.017,t,14,1)
        for side in [-1,1]:
            x=side*.304;z=2.02 if side<0 else 2.08;r=.121 if side<0 else .137
            profile=[(r*.69,0),(r*.9,.02),(r,.069),(r,r*1.6),(r*.86,r*1.86),(r*.65,r*2.00)]
            g.lathe(pt(x,-.017,z),profile,18,3,False)
            g.wheel(pt(x,-.017,z+.075),r+.005,.018,Z,18,2)
            g.wheel(pt(x,-.017,z+2*r),r*.59,.021,Z,16,0)
            tube([(x,-.032,z+r*2),(x*.986,-.022,2.422),(x*.806,-.023,2.521),
                  (x*.643,-.02,2.537)],.019,0,.054,8)
    else:
        tube([(.199,.02,2.061),(.513,.022,2.059),(.59,.01,1.974),(.589,.01,1.538),
              (.504,.0,1.461),(.222,0,1.462)],.046,0,.108)
        tube([(-.204,0,1.833),(-.428,0,1.807),(-.427,0,1.379),(-.341,0,1.2)],.043,0,.102)
        if ctx.lod==1:
            g.wheel(pt(.307,0,2.218),.137,.27,Z,10,3)
            g.wheel(pt(-.307,0,2.143),.12,.25,Z,10,3)
    if gimbal:
        for side in [-1,1]:
            a=pt(side*.205,.19,1.979)
            b=pt(side*.344,.368,2.993)
            g.rod(a,b,.060,2,ctx.L(12,8,5))
            if hi:
                c=a.lerp(b,.28);d=a.lerp(b,.86)
                g.rod(c,d,.075,3,14)
                g.rod(a.lerp(b,.22),c,.065,0,14)
                g.wheel(b-.087*Z,.105,.153,t,14,3)
                g.wheel(a,.074,.091,t,14,3)
                g.wheel(a,.037,.104,t,8,0)
def raptors(ctx):
    for i,group,a,xyz in engines():
        p=V(xyz);w=rad(a);t=tan(a)
        g=G('Raptor')
        shell(g,p,ctx,t)
        manifold(g,p,ctx)
        exposed(g,p,ctx,w,t,i<=13)
        pg=prox();pg.lathe(p,[(.65,0.),(.610,.293),(.447,1.22),(.375,2.057),(.233,2.6)],10,0,False)
        ob=ctx.primary(g,name(i,group),'07_Raptor_'+group,p+Z*2.6,ENGSRC,pg)
        ob['engine_index']=i;ob['gimbal']=i<=13;ob['cluster']=group;ob['azimuth_deg']=a
        ob['nozzle_centre_m']=list(p);ob['nozzle_axis']=[0.,0.,-1.]
        exit=ctx.empty('B23_Exit_%02d'%i,p,ob.users_collection[0],ob)
        exit.empty_display_size=.085;exit['engine']=ob['owner']
        exit['direction']=[0.,0.,-1.]

