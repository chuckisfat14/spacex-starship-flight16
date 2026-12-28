from industrial import *
PADREF='OSM 1352374225 / VLA / P2 / RGV26'
SITE='VLA / P2 / RGV26'
def bridgehit(s,b,dist):
 for sign in (-1,1):
  s.boxhit('TrenchWall',b,(90,2.08,12.002),(0,sign*9.304,-5.99),dist)
  s.boxhit('LaunchBridge',b,(20.692,4.706,2.846),(0,sign*8.0,1.414),dist)
  s.boxhit('BridgeSide',b,(4.71,11.371,2.848),(sign*7.987,0,1.409),dist)
  s.boxhit('DeckRim',b,(20.79,.443,.228),(0,sign*10.19,2.842),dist)
 s.boxhit('Bunker',b,(18.192,10.318,6.385),(0,15.529,3.129),dist)
 s.boxhit('TrenchFloor',b,(89.988,16.503,1.051),(0,0,-12.416),dist)
 s.hit('Mount',b.p(0,0,3.39),(12.55,12.55,7.04),b.ang,dist,2)
 # Collision follows the sloping leading surfaces in two halves.
 curve=[(0,-1.21),(.66,-1.46),(1.54,-2.78),(3.25,-6.46),(5.61,-9.67),(7.28,-10.73),(10.81,-11.58),(14.06,-11.839)]
 for side in (-1,1):
  for a,z1,x,z2 in [(*p,*q) for p,q in zip(curve,curve[1:])]:
   slopehit(s,b,'Deflector',(a*side,0,z1),(x*side,0,z2),16.08,.25,dist)
 s.hit('TowerBase',(0,0,2.31),(15.24,15.24,4.679),0,dist)
def slopehit(s,b,name,start,end,w,h,dist):
 p=b.p(*start);q=b.p(*end)
 x=(q-p).normalized()
 y=Z.cross(x).normalized();u=x.cross(y).normalized()
 s.hit(name,(p+q)*.5-u*h*.5,((p-q).length,w,h),dist=dist,matrix=(x,y,u))
def inset(b,face,z0,z1,slot):
 b.stacked([b.p(*v,z0) for v in face],[b.p(*v,z1) for v in face],slot)
def apron(s,center=PAD,theta=-33,dist='PadTwo',pad1=False):
 b=Local(center,theta,0)
 # Two simple collision decks with a continuous cut-out across the flame trench.
 for sign in [-1,1]:
  v0,v1=(-27,-10.35) if sign<0 else (10.35,41)
  depth=v1-v0;y=(v1+v0)*.5
  b.rect(0,y,(GROUND-.36)*.5,90,depth,-GROUND+.18,0)
  b.rect(0,y,-.079,90,depth,.148,7)
  s.boxhit('PadSlab',b,(90,depth,-GROUND),(0,y,GROUND*.5),dist)
  if s.mid:
   rows=3 if sign<0 else 5
   for j in range(15):
    for k in range(rows):
     xx=(j-7)*6;yy=v0+(k+.5)*depth/rows
     b.rect(xx,yy,-.074,5.974,depth/rows-.026,.15,1 if (j*3+k*5)%11==0 else 0)
   for ux in (-1,1):
    b.rect(ux*29,sign*11.327,.014,31.28,.146,.036,12)
    b.rect(ux*29,sign*11.679,.016,31.25,.094,.033,23)
    if s.high:
     for k in range(27):b.rect(ux*(13.72+k*1.166),sign*10.795,.017,.257,.798,.038,12,axisangle(ux*sign))
     for y0 in ((-24.21,-18.63) if sign<0 else (26.81,35.18)):
      b.rect(ux*29,y0,.018,31.63,.113,.041,23)
      for k in range(6):b.rect(ux*(16.29+k*4.868),y0+sign*.875,.021,2.21,.101,.046,23)
   if s.high and sign<0:
    for x in (-9.45,9.45):b.rect(x,-20.52,.017,.103,11.84,.036,12)
    for x in np.arange(-8.96,9.21,.811):b.rect(x,-25.337,.016,.212,1.86,.034,23,-22.5)
  else:b.rect(0,y,-.05,90,depth,.101,0)
 if not pad1:bridgehit(s,b,dist)
 s.out(b,'PouredApron',PADREF if not pad1 else 'OSM 1549519359 / P1',dist=dist,role='Civil')
 # Sloped outer civil fill and lined sides. Keep both flame outlets unobstructed.
 b=Local(center,theta,0)
 def slope(a0,a1,b0,b1):
  aa=[a0,a1,b1,b0]
  b.prism([b.p(x,y,z) for (x,y),z in zip(aa,[0,0,GROUND+.046,GROUND+.046])],-Z*(.271),3)
  top=(V(a0)+V(a1))*.5;low=(V(b0)+V(b1))*.5
  parallel=(V(a1)-V(a0)).normalized()
  # rectangular approximation across the central portion only
  rho=(low-top).dot(parallel)
  low=low-parallel*rho
  slopehit(s,b,'Bank',(*top,0),(*low,GROUND+.041),(V(a1)-V(a0)).length,.28,dist)
 for sign in [-1,1]:
  v0,v1=(41,53) if sign>0 else (-27,-39)
  slope((-45,v0),(45,v0),(-57,v1),(57,v1))
  if s.high:
   for j in range(-6,7):
    x=j*6.7
    b.shaft((x,v0,-.02),(x*1.26,v1,GROUND+.044),.216,.241,0)
 for sign in [-1,1]:
  u0=45*sign;u1=57*sign
  slope((u0,-27),(u0,-10.351),(u1,-39),(u1,-10.351))
  if sign<0 or pad1:slope((u0,10.351),(u0,41),(u1,10.351),(u1,53))
  else:
   slope((u0,10.351),(u0,23),(u1,10.351),(u1,23))
   slope((u0,37),(u0,41),(u1,37),(u1,53))
  for side in [-1,1]:
   b.prism([b.p(u0,side*10.351,.03),b.p(u1,side*10.351,GROUND+.1),b.p(u0,side*10.351,GROUND+.091)],b.y*side*.49,0)
 s.out(b,'Shoulders',PADREF if not pad1 else 'OSM 1549519359 / P1',dist=dist,role='Civil')
def axisangle(v):return 31.5*v
def ramp(s):
 b=Local(PAD,-33,0)
 span=65.0;ht=GROUND+.119
 b.profile([(45,GROUND-.36),(110,GROUND-.36),(110,ht),(45,0)],23.,37.,0)
 slopehit(s,b,'TransportRamp',(45,30,0),(110,30,ht),14.03,.46,'PadTwo')
 for side in [-1,1]:
  y=30+side*7
  b.shaft((45,y,.122),(110,y,ht+.122),.347,.423,1,b.y)
  for off in (.72,1.086):
   b.shaft((45,y-off*side,.018),(110,y-off*side,ht+.018),.13,.024,23 if off<1 else 12,b.y)
  if s.mid:
   b.prism([b.p(45,y,-.017),b.p(110,y,ht-.017),b.p(110,y+side*1.1,ht-.017),b.p(45,y+side*12,ht-.017)],-Z*.37,3)
   for k in range(12):
    x=47.3+k*5.32
    z=ht*(x-45)/span
    b.rect(x,y,z+.684,.118,.102,1.33,14)
    b.rect(x,y,z+1.22,.14,.146,.376,23)
    b.rect(x,y,z+1.278,.151,.158,.139,12)
 if s.mid:
  for j in range(15):
   x=46.71+j*4.23
   b.shaft((x,30,(x-45)*ht/span+.014),(x+1.73,30,(x+1.73-45)*ht/span+.014),.111,.024,23,b.y)
  for k in range(10):
   a=45.01+k*6.495;z=(a-45)*ht/span
   b.rect(a,30,z-.006,.047,13.46,.042,7)
 # Lower connection to the mapped perimeter drive.
 p=b.p(110,30,ht)
 curve=LineString([p[:2],(118,-61),(122,-53),(121,-37),(115,-17)])
 fill=curve.buffer(6.963,cap_style=2,quad_segs=3)
 b.extrude(fill,GROUND-.118,.212,3)
 s.out(b,'ApronAccess',PADREF+' / ACCESS',dist='PadTwo',role='Civil')
def stair(s,x,y,z,sign=1,steps=15,depth=.316,width=2,ht=2.961,dist='PadTwo',center=PAD,theta=-33,add_landings=False):
 b=Local(center,theta,0);rise=ht/steps
 if s.mid:
  for j in range(steps):
   yy=y+sign*(j+.5)*depth;h=z+(j+1)*rise
   b.rect(x,yy,h-.075,width+.043,depth+.002,.151,31)
   b.rect(x,yy-.453*sign*depth,h-.108,width+.073,.048,.211,14)
   if s.high:
    b.rect(x,yy-.427*sign*depth,h+.005,width-.071,.057,.018,57)
    for side in (-1,1):b.rect(x+side*(width*.5-.107),yy,h-.119,.064,.082,.162,55)
  for side in (-1,1):
   xx=x+side*width*.498
   b.shaft((xx,y,z-.085),(xx,y+sign*steps*depth,z+ht-.071),.235,.176,14,b.x)
   for h in (1.077,.603):b.tube((xx,y,z+h),(xx,y+sign*steps*depth,z+ht+h),.048,57 if h>1 else 14,8)
   for j in np.linspace(0,steps,1+ceil(steps/4.5)):
    b.rect(xx,y+j*depth*sign,z+rise*j+.47,.073,.072,1.224,14)
 else:
  b.shaft((x,y,z-.085),(x,y+sign*steps*depth,z+ht-.071),width,.18,14,b.x)
 # Single incline proxy avoids character jitter and gaps between individual treads.
 slopehit(s,b,'InspectionStair',(x,y,z+.09),(x,y+sign*steps*depth,z+ht+.09),width+.064,.226,dist)
 for side in (-1,1):
  xx=x+side*width*.498
  slopehit(s,b,'Rail',(xx,y,z+1.11),(xx,y+sign*steps*depth,z+ht+1.11),.084,1.04,dist)
 s.out(b,'InspectionStair','ACCESS / '+PADREF,origin=b.p(x,y,z),dist=dist,role='Player access')
def access(s):
 for x in [-7.64,7.64]:
  stair(s,x,-15.155,0,1,15,.322,2.08,2.961)
 # Four short flights and three level rest platforms along the outside bank.
 h=-(GROUND+.094)/4;depth=.294;lenflight=18*depth
 for k in range(4):
  y=-27.-(4-k)*lenflight-(3-k)*1.85
  z=GROUND+.096+k*h
  stair(s,36.10,y,z,1,18,depth,2.41,h)
  if k<3:
   p=Local(PAD,-33,0);yy=y+lenflight+.925
   p.rect(36.10,yy,z+h-.092,2.55,1.858,.184,31)
   s.boxhit('Rest',p,(2.548,1.864,.233),(36.10,yy,z+h-.111),dist='PadTwo')
   for side in (-1,1):
    x=36.10+side*1.199
    p.rect(x,yy,(z+h+GROUND)/2,.192,.204,z+h-GROUND,14)
    p.rect(x,yy,GROUND+.174,.625,.553,.341,0)
    p.rect(x,yy,z+h+1.072,.093,1.92,.092,57)
   s.out(p,'StairLanding','ACCESS / '+PADREF,origin=p.p(36.10,yy,z+h),dist='PadTwo',role='Player access')
def connections(s):
 if not s.mid:return
 b=Local(PAD,-33,0)
 # The first run meets the existing model's feed-tray endpoints within millimetres.
 for sign in (-1,1):
  for j in range(3):
   x=sign*(10.77+j*.67)
   b.line([(x,20.999,.716),(x,22.534,.716),(x*1.06,23.604,.754),(x*1.201,24.633,.753),(sign*16.77,24.633+j*.617,.756)],.286-j*.041,16 if not j else 17,10)
  b.rect(sign*16.881,25.1,.605,1.44,3.18,1.315,30)
  if s.high:
   for j in range(3):b.wheel(b.p(sign*16.143,24.633+j*.617,.756),.321-j*.041,.227,b.x,12,55)
 s.out(b,'FeedTrayContinuations',PADREF,dist='PadTwo',role='Detail')
 p=Local(PAD,-33,0)
 for side in (-1,1):
  if side<0:
   guard(p,(-44.1,-10.422,.028),(-12.36,-10.422,.028),slot=57)
   guard(p,(12.36,-10.422,.028),(44.1,-10.422,.028),slot=57)
  guard(p,(-44.31,40.75,.02),(44.04,40.75,.02),slot=14) if side>0 else None
  guard(p,(side*44.69,-26.41,.02),(side*44.69,-10.62,.02),slot=14)
 if s.high:
  guard(p,(-44.41,-26.71,.024),(34.87,-26.71,.024),slot=14)
  guard(p,(37.34,-26.71,.024),(44.5,-26.71,.024),slot=14)
 s.out(p,'ApronRails',PADREF+' / ACCESS',dist='PadTwo',role='Detail')
def hopper(s):
 from launchlife import support
 c=(70.07,169.101);g=Local(c,-4.8)
 n=s.choose(32,18,10)
 profile=[(4.347,4.31),(4.5,4.91),(4.5,14.881),(4.419,15.282),(4.026,16.19),(3.28,16.89),(2.23,17.461),(.86,17.887),(.153,17.9)]
 g.lathe(g.p(),profile,n,20,False)
 for angle in (180,60,-60):
  p=Local(c,g.ang+angle)
  p.disc(10.61,0,.153,.93,.341,14,10)
  p.tube((10.61,0,.212),(7.02,0,4.211),.423,55,10)
  p.tube((10.61,0,.295),(4.119,0,11.64),.523,20,10)
  for sign in (-1,1):p.tube((8.097,0,4.467),(4.02,sign*1.75,5.124),.259,16,8)
  p.tube((7.99,0,4.713),(4.334,0,4.306),.233,14,9)
  support(s,p)
  g.absorb(p)
  s.boxhit('StarhopperSupport',p,(4.1,1.62,2.736),(8.58,0,1.368),'Approach')
 if s.mid:
  for j in range(7):g.hoop(0,0,4.771+j*1.67,4.56,.094,.12,55,n)
  g.line([(4.44,.12,7.45),(4.92,.12,7.45),(4.92,.12,14.54),(4.32,.12,14.54)],.126,14,8)
  g.rect(4.665,-.16,13.51,.39,1.287,.802,13)
  for k in (-1,1):g.tube((1.86*k,0,17.303),(1.86*k,0,18.994),.061,14,7)
  g.disc(0,0,18.214,.091,1.665,14,8)
 s.boxhit('Starhopper',g,(9,9,13.58),(0,0,11.103),'Approach',2)
 s.out(g,'Starhopper','OSM 732730820 / HOPPER / MAP',dist='Approach',role='Landmark')
def farm(s):
 refs='OSM 1002874668 / '+SITE
 for i,g,t in areaquery('building'):
  x,y=centre(g)
  if i in (732730820,968227813,1207227015,1304017043,1352374225) or x<-157 or x>510 or y<-140:continue
  d='Farm' if x>139 else 'Approach'
  if t.get('layer')=='-1' and i!=1454334539:continue
  industrial_item(s,i,g,t,d,SITE)
 if s.mid:
  # Service rows along the public tank silhouettes.
  for a,b,h in [((212,-6.27),(314,-29.79),4),((324,-26.2),(388,-41),4),((212,52.1),(320,27.86),3),((47,22.91),(103,9.62),3)]:
   steelrack(s,a,b,'Farm',refs,h,4.14)
  for j,(c,w) in enumerate([((266.33,14.36),118),((366.78,-9.03),68),((75.4,32.03),50)]):
   r=Local(c,-12.81)
   for sign in [-1,1]:
    z=24.7 if j<2 else 17.02
    if s.high:
     for k in range(round(w/9)):
      x=((k+.5)/round(w/9)-.5)*w
      r.rect(x,z*sign,.168,3.3,.616,.411,1)
      r.rect(x,z*sign,.413,2.833,.241,.144,12)
   s.batch(r,'ApronStops',refs,dist='Farm')
 for i in (1486752424,):
  g=poly(i);b=Local(centre(g))
  b.extrude(g,A-.121,.188,1)
  b.extrude(g.buffer(-1.52),A+.061,.062,6)
  s.out(b,'Runoff','OSM 1486752424 / P2',dist='PadTwo')
def build(s):
 apron(s);access(s);ramp(s);connections(s);farm(s);hopper(s)
 from launchlife import build as dress
 dress(s)

