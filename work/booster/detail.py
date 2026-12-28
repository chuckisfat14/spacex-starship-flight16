"""Observed markings, port faces and secondary steel trim. No hidden internals."""
from sections import *
SOURCE='F16-CATCH, F16-LIFT, V3-BARREL'
def stripe(g,a0,a1,r,lo,hi,n,slot,repeat=1,depth=.018):
    assert not n%repeat
    d=n//repeat
    prev=None
    for i in range(n+1):
        direction=rad(a0+(a1-a0)*i/n)
        row=g.row([direction*r+Z*lo,direction*r+Z*hi,direction*(r-depth)+Z*hi,direction*(r-depth)+Z*lo])
        if prev is None:g.cap(row,0)
        else:
            u=((i-1)%d)/d
            for k in range(4):
                j=(k+1)%4
                g.face([prev[k],row[k],row[j],prev[j]],slot if k==0 else 0,[(u,0),(u+1/d,0),(u+1/d,1),(u,1)],k==0)
        prev=row
    g.cap(prev,0,True)
def marking(ctx):
    g=G()
    label_angle=140.5
    # Registered on the brighter lower belt. Trim atlas cell 14 contains only
    # the observed serial lettering, with no fabricated engine numbers.
    stripe(g,label_angle-9.55,label_angle+9.55,4.509,6.954,8.198,ctx.L(18,10,6),14)
    ob=ctx.detail(g,'B23_Stencil',zone_for(3),'F16-CATCH',V(az(label_angle,R,7.58)),'08_Surface')
    ob['inscription']='B23'
def ribs(ctx):
    g=G();z=50.91
    stripe(g,184.2,535.8,4.526,z-.354,z+.354,ctx.L(576,216,72),13,24)
    if ctx.lod<2:
        for k in [-1,1]:
            g.arc(OR,184.2,535.8,4.542,z+k*.352-.018,z+k*.352+.018,.048,0,ctx.L(256,132,72))
    if ctx.lod==0:
        # Consistent with the small, closely spaced vertical highlights in flight views.
        for j in range(240):
            a=184.2+(j+.5)*351.6/240
            g.box(rad(a)*4.528+Z*z,(.027,.016,.666),0,(tan(a),rad(a),Z),.006)
    ctx.detail(g,'B23_Upper_RibBelt',zone_for(26),SOURCE,(0,0,z),'08_Surface')
    if ctx.lod<2:
        g=G()
        for a in [142,165.5]:
            w=rad(a);p=w*4.487+Z*49.66
            g.wheel(p,.158,.058,w,ctx.L(32,16,8),3)
            g.wheel(p+w*.031,.122,.012,w,ctx.L(32,16,8),6)
            if ctx.lod==0:
                g.ring(p+w*.03,.161,.027,.027,0,w,40)
                g.ring(p+w*.044,.124,.011,.02,2,w,32)
        ctx.detail(g,'B23_Upper_PortFaces',zone_for(26),'F16-CATCH',(0,0,49.66),'08_Surface')
def strip(ctx):
    if ctx.lod!=0:return
    for tag,a,b in SECTIONS:
        z0=max(58.0,Z0+(a-1)*PITCH);z1=min(ZT-.044,Z0+b*PITCH)
        if z1<=z0:continue
        g=G()
        g.arc(OR,317.04,318.96,4.512,z0,z1,.023,0,4)
        count=max(1,round((z1-z0)/.17))
        for i in range(count):
            j=1 if i%2 else -1
            p=rad(318+.515*j)*4.514+Z*(z0+(z1-z0)*i/count)
            q=rad(318-.515*j)*4.514+Z*(z0+(z1-z0)*(i+1)/count)
            g.beam(p,q,.016,.011,3,hint=tan(318))
            g.wheel(p,.012,.013,rad(318),6,2)
        ctx.detail(g,'B23_Strip_'+tag,zone_for(a),'V3-FIN',V(az(318,R,(z0+z1)*.5)),'08_Surface')
def detail(ctx):
    marking(ctx);ribs(ctx);strip(ctx)

