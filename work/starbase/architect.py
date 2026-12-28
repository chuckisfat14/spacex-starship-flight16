"""Road-facing architecture, landscape, vehicles and proxies shared by the districts."""
from scene import *
from shapely.ops import nearest_points
from shapely import affinity
STREET=sh.union_all([LineString(p) for i,(p,t) in seq.items() if t.get('highway') in ('residential','service','secondary','tertiary','unclassified','footway')])
def wallset(g,eps=.10):
 c=xy(sh.orient_polygons(g.simplify(eps)))
 result=[]
 for p,q in zip(c,np.roll(c,-1,axis=0)):
  d=np.linalg.norm(q-p)
  if d<.14:continue
  result.append(((p+q)/2,d,degrees(atan2(q[1]-p[1],q[0]-p[0]))))
 return result
def front(g):
 walls=wallset(g)
 def score(t):
  c,w,a=t
  normal=np.array([sin(radians(a)),-cos(radians(a))])
  road=np.array(nearest_points(Point(c),STREET)[1].coords[0])-c
  return (np.linalg.norm(road)-min(w,18)*.14)+(23 if np.dot(normal,road)<0 else 0)+(35 if w<3 else 0)
 return min(walls,key=score)
def pane(b,x,z,w,h,frame=15,glass=27,metal=14,high=True,y=0):
 if high:
  b.rect(x,y-.047,z,w,.115,h,frame)
  b.rect(x,y-.111,z,w-.13,.034,h-.13,glass)
  b.rect(x,y-.108,z-h/2-.02,w+.15,.235,.094,metal)
 else:b.rect(x,y-.04,z,w,.095,h,glass)
def housepart(s,i,g,ref,wall,roof,h,angle=0,modern=False):
 c,w,d,a=basis(g);b=Local(c,a)
 # Full footprint drives the stem walls. Offset overhangs remain editable independently of materials.
 if s.high:
  b.extrude(g.buffer(.055,join_style=2),A-.13,.52,0)
  b.extrude(g,A+.39,h-.39,wall)
  b.extrude(g.buffer(.23,join_style=2),A+h-.05,.183,34,15,simplify=.135)
 elif s.mid:
  b.extrude(g.simplify(.32),A-.13,h+.13,wall,simplify=.16)
  b.rect(0,0,h+.01,w+.28,d+.28,.22,roof)
 else:
  b.rect(0,0,h/2,w,d,h,wall)
 if not modern:
  rise=min(d*.17,2.37)
  b.roof(w+.45,d+.45,h+.124 if s.high else h+.055,0,0,rise,max(2.4,w-d*.59),roof)
  if s.high:
   b.rect(0,0,h+.11+rise,max(2.4,w-d*.59)+.14,.24,.11,roof)
   # Dark solar standing seams, mapped directly to inclined roof planes.
   if roof==41 and i%4:
    stretch=sqrt((d*.5+.225-.04)**2+rise**2)
    slope=atan2(rise,d*.5+.225-.04)
    vx,vy=b.x,b.y*cos(slope)+Z*sin(slope)
    vz=vx.cross(vy)
    for k in [-1,1]:
     center=b.p(k*min(w*.106,2.0),-d*.182,h+.124+rise*(1-(d*.182-.04)/(d*.5+.225-.04)))
     b.box(center,(min(w*.19,3.64),stretch*.48,.082),41,(vx,vy,vz))
 else:
  b.rect(0,0,h+.195,w+.18,d+.2,.17,roof)
  if s.high:b.rect(0,0,h+.34,w*.87,d*.76,.095,41 if i%2 else 11)
 if s.mid:
  c0,span0,ang0=front(g)
  for c1,span,ang in wallset(g):
   if span<2.2:continue
   door=np.linalg.norm(c1-c0)<.04
   if not s.high and not door:continue
   v=Local(c1,ang)
   n=min(4,max(1,int((span+.7)/3.8)))
   for j in range(n):
    k=span*((j+.5)/n-.5)
    if j==n//2 and door:
     v.rect(k,-.067,1.43,1.42,.185,2.23,15)
     v.rect(k,-.175,1.42,1.23,.051,2.08,37 if i%4 else 18)
     if s.high:
      v.rect(k,-.208,1.75,.85,.047,.82,27)
      v.rect(k+.41,-.249,1.37,.043,.09,.28,16)
      v.rect(k,-.89,h-.141,2.25,1.94,.162,14)
      for x in (-1,1):v.rect(k+x,-1.55,h*.5-.055,.11,.121,h-.09,33)
      for nstep in range(2):
       v.rect(k,-1.13+.215*nstep,.085+.17*nstep,2.11,2.27-.43*nstep,.17,1)
    else:
     width=min(span/n-.69,1.97 if modern else 1.62)
     if width>.44:pane(v,k,1.79,width,1.48 if modern else 1.31,15,27 if i%3 else 38,34,s.high)
   if s.high and span>6:
    v.rect(-span/2+.12,-.064,h/2,.11,.11,h,34)
   b.absorb(v)
 s.boxhit('Residence',b,(w*.98,d*.95,h),(0,0,h/2))
 return b
def trailer(s,i,g,airstream):
 c,w,d,a=basis(g)
 b=Local(c,a);h=2.77 if airstream else 3.09
 if not s.mid:
  b.rect(0,0,h*.51,w,d,h*.97,16 if airstream else 35)
 elif airstream:
  # Longitudinal rings with a domed crown, straight mid-body and rolled end caps.
  fac=.47*d
  profile=[(-.395*d,.44),(.395*d,.44),(.475*d,.6),(.495*d,1.75),(.458*d,2.22),(.365*d,2.57),(.192*d,2.77),(-.192*d,2.77),(-.365*d,2.57),(-.458*d,2.22),(-.495*d,1.75),(-.475*d,.6)]
  if not s.high:profile=profile[::2]
  rows=[(-.5,.45),(-.48,.78),(-.41,1),(.41,1),(.48,.78),(.5,.45)] if s.high else [(-.5,.75),(-.414,1),(.414,1),(.5,.75)]
  for k,(u,r) in enumerate(rows):
   now=b.row([b.p(w*u,y*r,(z-1.49)*r+1.49) for y,z in profile])
   if not k:b.cap(now,16,True)
   else:b.link(last,now,16,True,nrep=len(now))
   last=now
  b.cap(last,16)
  b.rect(0,0,.45,w*.77,d*.76,.19,15)
  for sign in (-1,1):
   if s.high:
    for x in (-.11,.65):
     b.wheel(b.p(x,d*.417*sign,.345),.344,.247,b.y,10,15)
     b.wheel(b.p(x,d*.463*sign,.345),.177,.06,b.y,8,14)
    b.rect(0,d*.488*sign,1.12,w*.804,.036,.082,13)
   b.rect(-.15*w,d*.489*sign,1.78,.35*w,.056,.58,27)
   if s.high:b.rect(.289*w,d*.489*sign,1.77,.167*w,.06,.60,27)
  if s.high:
   b.rect(-.19*w,0,2.78,1.06,.62,.205,17,bevel=.13)
   b.rect(.199*w,-d*.485,1.46,.75,.066,1.84,55)
   b.rect(.2*w,-d*.503,1.85,.56,.043,.52,27)
   b.rect(.19*w,-d*.536,.31,1.04,.34,.091,31)
   b.rect(-w*.499,0,1.67,.042,d*.391,.402,27)
   b.rect(w*.499,0,1.624,.051,d*.397,.385,27)
   b.rect(w*.499,0,1.15,.079,d*.433,.10,15)
   for sign in (-1,1):
    b.rect(w*.505,d*.163*sign,1.157,.066,.14,.069,61)
   # Short aerial and roof receiver on selected shells.
   if i%4==0:
    b.disc(.128*w,0,2.821,.048,.195,15,6)
    b.rect(.128*w,0,2.94,.474,.461,.07,17)
   for sign in [-1,1]:
    b.shaft((-w*.423,sign*.58,.47),(-w*.544,0,.45),.08,.08,14)
 else:
  wall=35 if i%4 else 32
  b.rect(0,0,.28,w*.91,d*.89,.46,14)
  b.rect(0,0,h*.5+.22,w,d,h-.44,wall)
  b.rect(0,0,h+.023,w+.166,d+.18,.182,34)
  b.rect(-w*.275,-d*.5,1.63,1.02,.11,2.14,34)
  b.rect(-w*.037,-d*.5,1.77,w*.19,.15,1.17,27)
  for u in (-1,1):
   if s.high:
    b.rect(w*.498*u,0,1.75,.112,d*.60,1.34,27)
    b.rect(w*.494*u,-d*.489,1.74,.13,.13,h-.41,34)
    b.rect(w*.494*u,d*.489,1.74,.13,.13,h-.41,34)
  if s.high:
   b.rect(-w*.28,-d*.5-.39,.49,2.01,.89,.203,37)
   for k in range(2):b.rect(-w*.28,-d*.5-.96+.26*k,.10+.18*k,1.06,.37,.19,37)
   for side in (-1,1):
    b.rect(-w*.28+side*.87,-d*.5-.78,.97,.05,.05,.89,34)
    b.rect(-w*.28+side*.87,-d*.5-.39,1.39,.065,.84,.08,34)
   b.rect(-w*.28,-d*.5-.036,1.9,.69,.13,1.25,27)
   b.rect(-w*.28,-d*.5-.39,2.9,2.26,.98,.12,34)
   b.rect(.278*w,-d*.5,1.703,.89,.14,1.313,27)
 if not airstream:
  from streetlife import cabin
  cabin(s,b,i,w,d)
 s.boxhit('Trailer' if airstream else 'Cabin',b,(w*.99,d*.974,h),(0,0,h/2))
 return b
def palm(s,b,x,y,ht=6,scale=1,dense=False):
 if not s.mid:return
 n=s.choose(19 if dense else 9,6,4);rr=random.Random(round(b.c.x*4+x*3-y*2))
 c=b.p(x,y,0);p=c+Z*ht+b.x*ht*rr.uniform(-.076,.076)
 if s.high:b.lathe((p+c)*.5,[(.228,-ht*.51),(.158,-ht*.435),(.135,ht*.29),(.165,ht*.5)],8,37,False,p-c)
 else:b.rod(c,p,.164,37,5)
 if dense and s.high:
  for j in range(10):
   b.ring(c+(p-c)*(.096+j*.08),.181,.034,.074,37,Z,7)
 for j in range(n):
  a=360*j/n+rr.uniform(-8,8);v=axis(a);q=axis(a+90);l=rr.uniform(1.4,2.55)*scale
  h=rr.uniform(.25,1.53)*scale
  tip=p+v*l+Z*(h-1.45*scale)
  shoulder=p+l*.52*v+h*.39*Z
  if dense and s.high:
   from verge import wedge
   def sample(t):return p*(1-t)**2+(shoulder+Z*.6)*(2*t*(1-t))+tip*t*t
   for f in range(1,7):
    pivot=sample(.114*f+.075)
    for side in (-1,1):
     end=pivot+v*(.268+.041*f)*scale+side*q*(.49-.012*f)*scale-Z*rr.uniform(.066,.368)*scale
     wedge(b,pivot,v*(.112*scale),Z*(.034*scale),end,rr.choice((5,44,47,47)))
   for k in range(4):
    a0=k/4;a1=(k+1)/4
    p0=sample(a0);p1=sample(a1);w0=(.05+.24*sin(pi*a0))*scale;w1=(.05+.24*sin(pi*a1))*scale
    b.prism([p0-q*w0,p1-q*w1,p1+q*w1,p0+q*w0],Z*.04,47 if j%3 else 44)
   continue
  b.prism([p,shoulder-q*.30*scale,tip,shoulder+q*.30*scale],Z*.042,47 if j%3 else 44)
def patio(s,b,cx,cy,span=3):
 if not s.mid:return
 for i in [-1,1]:
  for j in [-1,1]:b.rect(cx+i*span/2,cy+j*span/2,1.38,.095,.095,2.76,37)
  b.rect(cx+i*span/2,cy,2.75,.14,span+.38,.19,37)
 for j in range(-5,6):b.rect(cx,cy+span*j*.105,2.86,span+.48,.115,.11,37)
 b.rect(cx,cy,.85,span*.68,.81,.11,37)
 for j in [-1,1]:
  b.rect(cx+j*.54,cy,.39,.09,.61,.8,15)
  b.rect(cx,cy+j*.72,.43,span*.65,.32,.1,37)
def car(s,b,x,y,paint=17,utility=False):
 if not s.mid:return
 length=4.72 if not utility else 3.08
 w=1.86 if not utility else 1.55
 b.rect(x,y,.587,length,w,.684,paint,bevel=.14 if s.high else 0)
 b.stacked([b.p(x+i*length*.343,y+j*w*.472,.903) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],[b.p(x+i*length*.214-.14,y+j*w*.413,1.492) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],54)
 b.rect(x-.14,y,1.49,length*.429,w*.826,.09,paint)
 if s.high:
  for a in (-1,1):
   for u in (-1,1):
    b.wheel(b.p(x+length*.328*u,y+w*.441*a,.339),.347,.203,b.y,8,15)
    b.wheel(b.p(x+length*.328*u,y+w*.495*a,.339),.174,.039,b.y,8,14)
    b.rect(x+length*.499*u,y+w*.277*a,.71,.06,.41,.137,51 if u>0 else 61)
   b.rect(x-.16,y+w*.449*a,1.175,.10,.083,.639,paint)
 s.boxhit('Vehicle',b,(length,w,1.36),(x,y,.7))
def lowrise(s,i,g,style=8,h=None,entrance=True,clip=True,hero=False):
 c,w,d,a=basis(g);t=ttags(i)
 h=dim(t,h or min(max(3.25,min(w,d)*.46),7.5))
 b=Local(c,a)
 if s.mid and g.area/(w*d)<.985:b.extrude(g,A-.101,h+.101,style,simplify=.092)
 else:b.rect(0,0,h*.5-.05,w,d,h+.1,style)
 if s.mid:
  if g.area/(w*d)<.92:b.extrude(g.buffer(.085,join_style=2),A+h-.08,.21,11,14,simplify=.105)
  else:b.rect(0,0,h+.042,w+.157,d+.176,.185,11)
  if s.high and min(w,d)>6:
   b.rect(0,0,h+.412,min(w*.34,3.6),min(d*.35,1.74),.613,30)
   if w>12:b.rect(-w*.23,0,h+.241,1.3,1.27,.34,14)
  if entrance:
   fc,span,ang=front(g)
   v=Local(fc,ang)
   if span>3:
    v.rect(0,-.066,1.28,min(2.45,span*.44),.18,2.59,15)
    if s.high:
     v.rect(0,-.21,1.53,min(2.15,span*.33),.133,1.82,27)
     v.rect(0,-.25,1.26,.082,.15,2.59,14)
     v.rect(0,-.58,2.97,min(3.74,span*.93),1.39,.173,14)
     v.rect(0,-.85,.078,3.38,1.91,.14,0)
   if span>7:
    for side in (-1,1):
     pane(v,side*span*.314,1.8,min(2.27,span*.184),1.416,15,27,1,s.high)
   b.absorb(v)
  if hero:
   for fc,span,ang in wallset(g):
    if span<10:continue
    v=Local(fc,ang)
    if h>4.13:
     v.rect(0,-.1,h-.795,span-.34,.22,.787,25)
     v.rect(0,-.18,h-1.2,span-.24,.29,.074,15)
    if s.high:
     count=ceil(span/5)
     for j in range(count):
      v.rect(span*(j/count-.5)+.12,-.056,h*.5,.087,.153,h,14)
    b.absorb(v)
 if clip:s.boxhit('Building',b,(w*.99,d*.98,h),(0,0,h*.5))
 return b

