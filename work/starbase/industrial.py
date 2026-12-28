"""Public exterior kit for vessels and maintenance structures."""
from architect import *
def guard(b,p,q,h=1.067,space=2.65,slot=14,thin=.04):
 p=V(p);q=V(q);count=max(1,ceil((p-q).length/space))
 for j in range(count+1):
  u=p.lerp(q,j/count)
  b.shaft(u,u+Z*h,thin,thin,slot)
 for z in (h,h*.525):b.shaft(p+Z*z,q+Z*z,thin,thin,slot)
def miniwall(b,size,h,slot):
 d,w=size
 for side in (-1,1):
  b.rect(0,d*.5*side,h*.5,w,.144,h,slot)
def vessel(s,i,g,t,dist,site):
 c,w,d,a=basis(g)
 b=Local(c,a);size=dim(t)
 ref='OSM tanks / '+site
 def collar(a0,r,z,n=16,col=16,w=.11):
  v=b.p(0,0,z)+a0
  b.wheel(v,r,w,b.x,n,col)
 if w/d>2.24:
  r=d*.486
  length=w-1.27*r
  z=r+max(.493,.337*r)
  n=s.choose(18 if w>16 else 12,10,6)
  if s.mid:
   profile=[(.09*r,-.5*w),(.59*r,-.5*w+.113*r),(.91*r,-.5*w+.404*r),(r,-.5*length),(r,.5*length),(.91*r,.5*w-.404*r),(.59*r,.5*w-.113*r),(.09*r,.5*w)]
   if not s.high:profile=[profile[k] for k in (0,2,3,4,5,7)]
   b.lathe(b.p(0,0,z),profile,n,17,False,b.x)
   for u in (-1,1):
    p=u*length*.338
    b.rect(p,0,(z-.3*r)*.5,max(.494,d*.278),d*.89,z-.3*r,0)
    if s.high and w>7:
     collar(b.x*p,r+.039,z,n,14,d*.131)
     collar(b.x*(u*(length*.497)),r+.031,z,n,16,.156)
     b.tube((u*.492*w,0,z),(u*(.5*w+.487),0,z),max(.07,.107*r),14,8)
     b.wheel(b.p(u*(.5*w+.321),0,z),.15*r,.121,b.x,9,55)
   if s.high and w>13.5:
    b.disc(.23*length,0,z+r+.118,r*.166,.29,14,8)
    b.disc(.23*length,0,z+r+.284,r*.201,.117,16,10)
    if dist in ('Farm','Massey') and w>27:
     for sign in (-1,1):
      ex=sign*(w*.5+.44)
      b.line([(ex,0,z),(ex+sign*.48,0,z),(ex+sign*.71,0,z-.19),(ex+sign*.81,0,z-.41),(ex+sign*.81,0,.76),(ex+sign*1.04,0,.52),(ex+sign*1.72,0,.52)],.154,16,8)
      for h1 in (1.1,z-.84):
       b.disc(ex+sign*.81,0,h1,.231,.096,55,8)
      b.rect(ex+sign*1.54,0,.19,.736,1.36,.411,0)
      xp=sign*.337*length
      for side in (-1,1):b.rect(xp,side*(r*.91),.565,r*.64,.314,1.15,14)
     for xp in (-.229*length,.087*length):
      b.wheel(b.p(xp,0,z),r+.026,.084,b.x,n,55)
     b.line([(-.36*length,0,z+r+.13),(-.36*length,0,z+r+.48),(-.35*length,0,z+r+.675),(.22*length,0,z+r+.675),(.23*length,0,z+r+.47),(.23*length,0,z+r+.07)],.075,55,7)
  else:b.wheel(b.p(0,0,r+.306),r,w,b.x,n,17)
  s.boxhit('Tank',b,(w*.994,d*.945,d+.326),(0,0,(d+.326)/2),dist)
  tag='Horizontal'
 else:
  r=0.495*min(w,d);h=size or (1.74*d if d>3 else max(2.07,d*1.432))
  n=s.choose(22 if r>2 else 12,12 if r>2 else 8,7)
  if s.mid:
   b.disc(0,0,.173,r*1.081,.406,0,n)
   b.disc(0,0,h*.462+.231,r,h*.92,17,n)
   b.band(0,0,h*.953+.217,r,.42*r,h*.081,16,n)
   if s.high:
    b.disc(0,0,h+.247,min(r*.241,.491),.224,55,8)
    for a0 in (.214,.743):b.hoop(0,0,h*a0,r+.039,.061,.091,14,n)
    if r>2.53:
     for x in (-.351,.351):b.rect(x,-r-.174,h*.5,.061,.071,h,14)
     for z in np.arange(.62,h-.2,.43):b.rect(0,-r-.165,z,.76,.078,.052,14)
  else:b.disc(0,0,h*.5,r,h,17,n)
  s.boxhit('Tank',b,(d*.922,d*.922,h),(0,0,h/2),dist)
  tag='Vertical'
 s.batch(b,tag,ref,dist=dist,step=66)
def industrial_item(s,i,g,t,dist,site,style=None):
 c,w,d,a=basis(g)
 if t.get('man_made')=='storage_tank':return vessel(s,i,g,t,dist,site)
 if 'Vaporizer' in t.get('name',''):
  b=Local(c,a)
  b.rect(0,0,.15,w,d,.35,0)
  if s.mid:
   for k in range(7 if s.high else 3):
    n=s.choose(7,3,1)
    b.rect(w*((k+.5)/n-.5),0,2.379,w/(n*1.67),d*.873,4.61,16 if k%2 else 55)
   for z in (.47,4.286):b.rect(0,0,z,w,d,.196,14)
  else:b.rect(0,0,2.1,w,d,4.31,14)
  s.boxhit('Fins',b,(w,d,4.5),(0,0,2.25),dist)
  s.batch(b,'AluminumFins','OSM vaporizer / '+site,dist=dist)
  return
 if not s.mid and g.area<9:return
 h=dim(t)
 if not h:h=(3.18 if d>1.82 else 1.87) if g.area<49 else (4.29 if g.area<350 else 7.28)
 style=style if style is not None else ((9,8,11,8,33)[i%5] if g.area<340 else 8)
 b=lowrise(s,i,g,style,h=h,entrance=g.area>62,hero=g.area>340)
 if s.high and g.area<49 and d>1.5:
  b.rect(w*.494,0,h*.52,.13,d*.84,h*.85,30)
  b.rect(-w*.488,0,h*.52,.128,d*.923,h*.86,28)
  for a0 in [-1,1]:b.rect(-w*.52,d*a0*.193,h*.51,.061,.055,h*.85,14)
 if t.get('name') and g.area>160:s.out(b,meshname(t['name']),f'OSM {i} / '+site,dist=dist)
 else:s.batch(b,'YardStructures','OSM yard / '+site,dist=dist,step=89)
def lattice(b,p,q,w,depth,slot,rails=True):
 u=V(q)-V(p);n=max(1,ceil(u.length/(depth*1.173)))
 h=Z*depth;v=V((-u.y,u.x,0)).normalized()*w*.5
 p=V(p);q=V(q)
 for a in [-v,v]:
  for k in (0,h.z):
   b.shaft(p+a+Z*k,q+a+Z*k,.15,.17,slot)
  for j in range(n):
   m=p+u*(j/n)+a
   b.shaft(m,m+h,.14,.14,slot)
   b.shaft(m+(h if j%2 else OR),p+u*((j+1)/n)+a+(OR if j%2 else h),.105,.12,slot)
  if rails:guard(b,p+a+h,q+a+h,.914,3,14,.044)
  b.shaft(q+a,q+a+h,.141,.142,slot)
 b.shaft(p+h,q+h,w,.13,31,Z.cross(u))
def steelrack(s,start,end,dist,ref,levels=2,width=3.82,outer=False):
 if not s.mid:return
 p=vec(start,A);q=vec(end,A);u=q-p;span=u.length
 b=Local((p+q)*.5,degrees(atan2(u.y,u.x)))
 pitch=width/(levels+.9)
 h=2.73 if not outer else 4.49
 for j in range(levels):
  y=width*((j+.5)/levels-.5)
  b.tube((-span/2,y,h),(span/2,y,h),min(.46,pitch*.34),17 if j%2 else 16,9 if s.high else 6)
 for k in range(1+ceil(span/7.8)):
  x=(k/ceil(span/7.8)-.5)*span
  for sign in [-1,1]:
   b.rect(x,width*.501*sign,h/2,.21,.18,h+.322,14)
   b.rect(x,width*.501*sign,.303,.715,.677,.661,0)
  b.rect(x,0,h-.29,.31,width+.6,.326,14)
  if s.high:
   for j in range(levels):
    y=width*((j+.5)/levels-.5)
    b.wheel(b.p(x,y,h),min(.498,pitch*.34+.047),.16,b.x,10,55)
 s.batch(b,'Servicing',ref,dist=dist,step=102)

