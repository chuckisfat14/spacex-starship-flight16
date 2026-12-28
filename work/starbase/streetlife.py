"""Publicly visible residential exteriors, gathering areas and vehicle variety."""
from architect import *
from verge import lobe,streetlamp
from branding import word
COMM='OSM buildings / COMMUNITY / HOMES'
VREF='OSM parking / HOMES / BUILD'
def planter(s,b,x,y,w=1.46,slot=15):
 if not s.mid:return
 b.rect(x,y,.352,w,.61,.669,slot)
 if s.high:
  b.rect(x,y,.673,w+.06,.679,.069,14)
  b.rect(x,y,.726,w-.02,.585,.05,37)
  n=round(w/.41)
  for i in range(n):
   r=random.Random(i+int(b.c.x*10+b.c.y)+int(x*10))
   v=b.p(x+w*((i+.5)/n-.5),y+r.uniform(-.077,.078),.89)
   lobe(b,v,.399,.336,r.uniform(.56,.95),r,(47,5,47,44),7)
 else:b.rect(x,y,.876,w-.1,.57,.411,44)
def chair(b,x,y,z,s):
 if not s.high:return
 b.rect(x,y,z+.637,.712,.187,.758,37)
 b.rect(x,y-.233,z+.463,.711,.67,.163,46)
 for side in [-1,1]:
  b.rect(x+.328*side,y-.226,z+.312,.07,.601,.541,37)
  b.rect(x+.327*side,y-.227,z+.696,.087,.604,.089,37)
def cabin(s,b,i,w,d):
 if not s.high:return
 x=w*.197;y=-d*.5
 if w>7.81:
  b.rect(x,y-.481,.176,2.82,1.041,.364,1)
  chair(b,x-.609,y-.101,.364,s)
  if i%2:chair(b,x+.381,y-.101,.364,s)
  b.band(x+1.13,y-.497,.611,.148,.238,.498,60,7)
  v=b.p(x+1.135,y-.497,1.033)
  lobe(b,v,.267,.278,.721,random.Random(int(i)),(5,47,5,44),7)
  if i%4==0:
   b.rect(x-.751,y-.441,2.732,2.955,1.042,.104,15)
   b.rect(x+.653,y-.877,1.457,.071,.063,2.544,15)
def buggy(s,b,x,y,r=0):
 if not s.mid:return
 u=Local(b.p(x,y),b.ang+r)
 u.rect(0,0,.386,2.781,1.285,.258,15)
 u.rect(.974,0,.612,.885,1.289,.357,17)
 u.rect(-.81,0,.614,1.164,1.283,.368,17)
 u.rect(-.42,0,.844,.56,1.191,.148,15)
 u.rect(-.69,0,1.095,.128,1.173,.401,15)
 u.rect(0,0,1.964,2.094,1.414,.132,17)
 for k in [-1,1]:
  for sign in [-1,1]:
   u.rect(.847*k,.593*sign,1.336,.067,.052,1.213,14)
   u.wheel(u.p(.924*k,.565*sign,.251),.252,.213,u.y,7,15)
   if s.high:
    u.wheel(u.p(.924*k,.672*sign,.251),.126,.036,u.y,7,14)
    u.rect(1.418*k,.421*sign,.592,.056,.287,.155,51 if k>0 else 61)
 if s.high:
  u.rect(.841,0,1.421,.036,1.122,.732,38)
  u.rect(-1.106,0,.841,.466,1.22,.229,15)
  u.rect(-1.109,0,.976,.386,1.058,.046,14)
 s.boxhit('UtilityCart',u,(2.851,1.408,1.855),(0,0,.983))
 b.absorb(u)
def truck(s,b,paint=17,angle=False,rig=False):
 if not s.mid:return
 w=2.081 if not rig else 2.3
 # A separate cab, windscreen rake, bed rails, lights and short wheelbase service body.
 b.rect(0,0,.705,5.73,w,.686,paint,bevel=.138 if s.high else 0)
 if angle:
  b.profile([(-2.816,1.005),(2.825,1.005),(2.801,1.193),(.685,1.889),(-2.813,1.335)],-w*.487,w*.487,16)
  b.profile([(-1.884,1.303),(2.112,1.303),(.698,1.846)],-w*.499,w*.499,54)
 else:
  b.stacked([b.p(x,y,1.018) for x,y in [(-.787,-.967),(1.912,-.967),(1.912,.967),(-.787,.967)]],[b.p(x,y,1.86) for x,y in [(-.681,-.878),(1.165,-.878),(1.165,.878),(-.681,.878)]],54)
  b.rect(.241,0,1.876,1.927,1.863,.111,paint)
  b.rect(2.338,0,1.129,1.053,w*.936,.181,paint)
  b.rect(-1.852,0,1.077,1.983,w*.951,.119,15)
  for sign in (-1,1):
   b.rect(-1.878,sign*w*.457,1.15,1.981,.162,.238,paint)
   if s.high:
    b.rect(.246,sign*.942,1.409,.144,.092,.836,paint)
    b.rect(1.251,sign*1.041,1.378,.242,.177,.132,15)
  if rig:
   b.rect(-1.838,0,1.552,2.027,2.473,1.432,10)
   for j in (-1,1):b.rect(-1.838,j*1.235,1.553,1.88,.05,1.26,28)
   b.rect(.641,0,1.979,.224,1.248,.136,56)
 b.rect(2.885,0,.742,.119,w*.948,.447,15)
 for x in [-1.933,1.933]:
  for k in [-1,1]:
   b.wheel(b.p(x,k*w*.458,.406),.408,.278,b.y,9 if s.high else 6,15)
   if s.high:
    b.wheel(b.p(x,k*(w*.458+.145),.404),.215,.042,b.y,8,14)
    b.rect(2.901*np.sign(x),k*.766,.893,.127,.416,.197,51 if x>0 else 61)
 if s.high:b.rect(-2.849,0,.443,.257,1.989,.213,14)
 s.boxhit('ServicePickup',b,(5.83,2.166,1.76),(0,0,.961))
def home_plot(s):
 if not s.mid:return
 exclude=[g.buffer(.53) for i,g,t in areaquery('building') if -3040<centre(g)[0]<-2050 and -882<centre(g)[1]<-184]
 exclude+=[g for i,g,t in areaquery('leisure')]
 exclude+=[g for i,g,t in areaquery('amenity') if t.get('amenity')=='parking']
 exclude+=[LineString(p).buffer(1.056 if t.get('highway')=='footway' else 3.346) for i,(p,t) in seq.items() if t.get('highway')]
 gardens=sh.STRtree(exclude)
 count=0
 for i,g,t in areaquery('building'):
  c,w,d,ang=basis(g)
  if not (-2810<c[0]<-2117 and -775<c[1]<-290 and w>8):continue
  rr=random.Random(i+9216)
  if rr.random()<.48:continue
  a=Local(c,ang)
  for trial in range(5):
   p=a.p((w*.5+rr.uniform(.71,4.32))*rr.choice([-1,1]),rr.uniform(-.47,.47)*d)
   if len(gardens.query(Point(p[:2]).buffer(.462),predicate='intersects')):continue
   b=Local(p,ang)
   palm(s,b,0,0,rr.uniform(4.88,8.18),rr.uniform(.83,1.21),count%9==0)
   if s.high:
    b.disc(0,0,.083,.656,.194,43,10)
    b.hoop(0,0,.137,.684,.091,.207,37,10)
    for j in range(4):
     v=b.p(.459*cos(j*1.571),.448*sin(j*1.571),.352)
     lobe(b,v,.226,.315,.546,rr,(44,47,5,44),5)
   s.batch(b,'YardTrees',COMM)
   count+=1;break
 print('PALMS',count,flush=True)
def public(s):
 if not s.mid:return
 # The community entrance planters are an interpretation of the press views. 
 for sign in (-1,1):
  g=Local((-2216.28,-530.46),55.3)
  b=Local(g.p(sign*6.042,0),55.3)
  planter(s,b,0,0,4.39)
  word(b,'STARBASE',0,-.341,.266,3.398,.246,.049,23)
  if s.high:palm(s,b,0,0,4.369,.911)
  s.out(b,'CommunityPlanter',COMM,dist='Civic',role='Detail')
 # Black timber planters, shaded seating and small utility carts refer to shared spaces only.
 for i in [561982687,561982689,561986945,1265948702,1225334079]:
  g=poly(i);fc,l,a=front(g)
  b=Local(fc,a);xlim=min(l*.356,14.528)
  if i==561982687:
   for sign in (-1,1):
    for k in range(5):
     x=sign*(3.71+k*3.55)
     pane(b,x,2.261,3.295,3.303,15,27,14,s.high)
     if s.high:
      b.rect(x,-.244,2.113,.073,.077,3.058,14)
      b.rect(x,-.242,2.954,3.21,.091,.09,14)
    planter(s,b,sign*xlim,-1.036,3.882)
    if s.high:
     for j in (-1,1):
      x=sign*11.035+j*.644
      b.disc(x,-.78,.548,.111,1.087,16,8)
      b.disc(x,-.78,1.071,.12,.058,13,8)
   buggy(s,b,16.09,-4.439,4)
  if i==561986945:
   for fc2,w2,a2 in wallset(g):
    if w2<15:continue
    u=Local(fc2,a2)
    for k in range(1,int(w2//3.5)):
     x=3.58*k-w2/2
     pane(u,x,1.913,1.891,1.646,15,27,14,s.high)
    if w2>28:
     for k in range(8):planter(s,u,k*3.651-12.789,-.859,3.435,37)
    b.absorb(u)
   streetlamp(s,b,4.903,-2.567,4.78)
   buggy(s,b,-4.871,-3.268,0)
  if i==561982689:
   for sign in (-1,1):
    patio(s,b,sign*5.35,-6.235,3.1)
    planter(s,b,sign*5.35,-8.23,3.311)
    if s.high:
     for k in (-1,1):chair(b,k*.464+sign*5.35,-5.16,.1,s)
  for sign in (-1,1):planter(s,b,sign*min(xlim,7.18),-3.425,1.629)
  s.out(b,'CivicFrontage',COMM,dist='Civic',role='Detail')

