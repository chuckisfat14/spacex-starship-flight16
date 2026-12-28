from geom import *
def zone_for(course):
    for tag,a,b in SECTIONS:
        if a<=course<=b:return 'B23_Tank_'+tag
    return 'B23_Skirt'
def skin(g,a,b,lod):
    n=(192,112,64,32)[lod]
    # A rolled stainless course has a narrow matte weld bead and a returned lip.
    profile=[];info=[]
    for course in range(a,b+1):
        z=Z0+(course-1)*PITCH
        band=(course*7+course//3)%4
        crv=[(R-.004,0.),(R+.004,.006),(R+.003,.012),(R,.021),(R,PITCH-.021),(R+.003,PITCH-.012),(R+.004,PITCH-.006),(R-.004,PITCH)]
        if lod==1:crv=[(R-.002,0.),(R,.018),(R,PITCH-.018),(R-.002,PITCH)]
        if lod>=2:crv=[(R,0.),(R,PITCH)]
        for i,(r,k) in enumerate(crv[:-1]):
            profile.append((r,z+k));info.append((band,True,k/PITCH,crv[i+1][1]/PITCH,4))
    profile+=[(crv[-1][0],Z0+b*PITCH),(R-.031,Z0+b*PITCH),(R-.031,Z0+(a-1)*PITCH)]
    info+=[(1,False,0,.1,4),(2,True,1,0,4),(1,False,0,.1,4)]
    g.lathe(OR,profile,n,0,True,Z,hint=X,mapping=info)
def hull(ctx):
    for tag,a,b in SECTIONS:
        g=G('Shell');skin(g,a,b,ctx.lod)
        z0=Z0+(a-1)*PITCH;z1=Z0+b*PITCH
        center=(0,0,.5*(z0+z1))
        proxy=prox();proxy.wheel(center,R,z1-z0,Z,24)
        part=ctx.primary(g,'B23_Tank_'+tag,'02_Barrel',center,'F16-CATCH, F16-LIFT, V3-BARREL',proxy)
        part['course_first']=a;part['course_last']=b
        part['body_span_m']=[z0,z1]

