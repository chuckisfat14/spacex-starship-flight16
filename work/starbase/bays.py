from industrial import *
from branding import word,emblem,sx
from garden import inventory,stands
from shapely import box
B='OSM bays / TOUR / RGV26'
GB='OSM 1413320503 / RGV26 / GIGA / DOORS'
S='RGV26 / GARDEN / MAP'
def facade(s,fc,l,ang,h,doors,idx,giga):
 ref=GB if giga else B;tag='Gigabay' if giga else 'MegaBay'+str(idx)
 b=Local(fc,ang)
 # Door clearances use Champion Door's description of its fabric doors. A pair of tracks from the site map fixes the two centers.
 wd=18.288 if giga else 17.72
 hd=88.6968 if giga else 78.28
 breaks=sorted([-l*.5,*[v for d in doors for v in (d-wd*.5,d+wd*.5)],l*.5])
 for j,(a,x) in enumerate(zip(breaks[::2],breaks[1::2])):
  b.rect((a+x)/2,-.104,h*.5,x-a,.32,h,10)
  if s.mid:
   count=max(1,int(round((x-a)/6.4)))
   for k in range(count):
    xx=a+(x-a)*(k+.5)/count
    b.rect(xx,-.288,h*.5,.291,.224,h,15)
    if s.high:
     for v in range(1,8):
      b.rect(xx+.123,-.42,h*(v/8),.514,.123,1.376,14)
   for z in [1.4,11.08,h*.34,h*.62,h*.854,h-.443]:
    b.rect((a+x)/2,-.238,z,x-a,.42,.35,15)
   # Ventilation bands in the roof service level.
   if x-a>5:
    b.rect((a+x)/2,-.275,h-6.51,x-a-.942,.417,3.72,30)
    if s.high:
     for z in [h-8.34,h-4.596]:b.rect((a+x)/2,-.42,z,x-a,.371,.251,15)
     for xx in np.linspace(a+.48,x-.48,1+ceil((x-a)/5.74)):
      b.rect(xx,-.474,h-6.42,.153,.299,3.845,55)
   if x-a>8 and s.high:
    for u in [-1,1]:
     px=(a+x)/2+u*(x-a)*.28
     b.rect(px,-.282,1.543,2.02,.244,3.05,28)
     b.rect(px,-.569,3.25,2.261,.839,.149,14)
     b.rect(px,-.719,3.183,.811,.47,.113,51)
 if doors:
  for px in doors:
   b.rect(px,-.103,(h+hd)/2,wd,.356,h-hd,10)
   b.rect(px,-.092,hd/2,wd-.047,.261,hd,29 if giga else 28)
   b.rect(px,-.261,.22,wd+.042,.374,.452,15)
   for sign in [-1,1]:
    b.rect(px+sign*(wd/2+.382),-.39,hd/2,.728,1.04,hd+1.32,14)
    b.rect(px+sign*(wd/2+.132),-.889,hd/2,.187,.137,hd+.17,55)
   if s.mid:
    b.rect(px,-.741,hd+1.417,wd+1.764,1.69,2.477,9)
    b.rect(px,-.982,hd+.264,wd+1.987,1.559,.373,15)
    for m in range(1,30):
     b.rect(px,-.262,m*hd/30,wd-.186,.136,.166,14 if giga else 15)
    if s.high:
     for u in [-1,1]:
      x=px+u*(wd/2+1.73)
      for off in [-1,1]:b.disc(x+off*.42,-2.711,.831,.154,1.792,57,8)
      for z in np.linspace(3,hd-.6,17):
       b.rect(x-u*1.278,-.753,z,.886,.684,.31,55)
     b.rect(px,-1.272,hd+3.012,wd+4.8,2.728,.283,31)
     guard(b,(px-wd/2-2.3,-2.49,hd+3.13),(px+wd/2+2.3,-2.49,hd+3.13),slot=14,thin=.077)
  if not giga and l>32:
   emblem(b,sx(),0,-.795,h-18.6,15.217,7.41,.26,17)
 b.rect(0,-.372,.359,l,.947,.718,0)
 b.rect(0,-.287,h-.273,l,.794,.493,55)
 if s.high:
  for u in [-1,1]:
   b.rect(u*(l*.5-.362),-.284,h*.49,.723,.88,h*.986,14)
   b.disc(u*(l*.5-.94),.171,h+.084,.224,.606,61,8)
  for k in range(ceil(l/10)):
   px=(-.5+(k+.5)/ceil(l/10))*l
   b.rect(px,-.704,11.574,.894,.827,.469,14)
   b.rect(px,-.927,11.281,.722,.414,.14,51)
 s.out(b,tag+'_Gates' if doors else tag+'_Cladding',ref,dist='Bays',role='Facade')
def bay(s,i,idx):
 g=poly(i);c,w,d,a=basis(g);h=dim(ttags(i));giga=i==1413320503
 tag='Gigabay' if giga else 'MegaBay'+str(idx)
 b=Local(c,a)
 # Black inner liner and independent cladding. No invented floor layout.
 b.extrude(g.buffer(-.08,join_style=2),A-.133,h+.043,8,54,simplify=.255)
 b.extrude(g.buffer(.251,join_style=2),A+h-.276,.356,11,14,simplify=.282)
 s.boxhit(tag,b,(w-.25,d-.25,h),(0,0,h*.5),dist='Bays')
 s.out(b,tag,GB if giga else B,dist='Bays')
 count=0
 for fc,l,ang in wallset(g,eps=.42):
  alignment=[pts4(j)[-1] if ang>0 else pts4(j)[0] for j in (1597590058,1597590059)] if giga else [pts4(1286528729)[1] if idx==1 else pts4(1286528730)[0]]
  coords=[]
  for v in alignment:
   u=vec(v-fc);x=u.dot(axis(ang));depth=u.dot(axis(ang+90))
   if abs(depth)<1.38 and abs(x)<l/2-9.3:coords.append(x)
  if giga and ang<0:coords=[]
  count+=len(coords)
  facade(s,fc,l,ang,h,sorted(coords),idx,giga)
 assert count==(2 if giga else 1),(tag,count)
 if s.mid:
  r=Local(c,a)
  for j in range(ceil(w/7.74)):
   x=(j/ceil(w/7.74)-.5)*w
   r.rect(x,0,h+.146,.176,d-.18,.238,9)
  for j in range(ceil(w/24)):
   x=((j+.5)/ceil(w/24)-.5)*w
   for v in [-1,1]:
    y=d*.343*v
    r.rect(x,y,h+.752,7.21,3.61,1.44,30)
    r.rect(x,y,h+1.422,7.51,3.852,.231,55)
    if s.high:
     for x1 in [-1,1]:r.disc(x+x1*1.813,y,h+1.641,1.178,.221,31,12)
  if s.high:
   for sign in (-1,1):
    guard(r,(-w*.5+.66,sign*d*.491,h+.12),(w*.5-.66,sign*d*.491,h+.12),1.22,3.1,14,.058)
    guard(r,(sign*w*.492,-d*.5+.66,h+.12),(sign*w*.492,d*.5-.66,h+.12),1.22,3.1,14,.058)
  s.out(r,tag+'_Roof',GB if giga else B,dist='Bays',role='Detail')
def mars(s):
 i=20589023;g=poly(i);c,w,d,a=basis(g)
 b=Local(c,a)
 for j in range(7):
  z=.155+j*3.21
  b.rect(0,0,z,w,d,.411,0)
  if j<6:
   if s.mid:
    for x in np.linspace(-w/2+.527,w/2-.527,14):
     for y in [-d/2+.411,d/2-.411]:
      b.rect(x,y,z+1.55,.675,.764,3.218,1)
    for u in (-1,1):
     b.rect(0,u*d*.499,z+.561,w,.234,.721,14)
     b.rect(u*(w/2-.109),0,z+.561,.233,d,.721,14)
     for y in np.linspace(-d*.312,d*.312,4):
      b.rect(u*(w/2-.352),y,z+1.55,.711,.61,3.18,1)
   b.rect(0,0,z+1.55,w*.975,d*.929,3.112,54)
 s.boxhit('SanchezGarage',b,(w,d,19.39),(0,0,9.7),dist='Sanchez')
 s.out(b,'Six_Decks','OSM 20589023 / MARS',dist='Sanchez')
 v=Local(c,a)
 v.rect(0,-d/2-.318,9.86,w-.49,.42,18.98,52)
 if s.mid:
  # A new relief in the documented warm palette, flat to the mural wall.
  rng=random.Random(89023)
  def decor(geo,z,slot):
   b=Draw();b.extrude(geo,d/2+.526+z,.039,slot)
   b.v=[v.p(p.x,-p.z,p.y) for p in b.v]
   v.absorb(b)
  for k,slot in [(0,22),(1,19),(2,37),(3,35)]:
   line=[(t,7.8-1.56*k+rng.uniform(-.72,.77)+1.04*sin(t*.17+k)) for t in np.linspace(-w*.495,w*.495,27)]
   poly2=Polygon([(-w*.495,.47),(w*.495,.47)]+line[::-1])
   decor(poly2,.06*k,slot)
  for j,(x,y,height) in enumerate([(-25,5.28,10.72),(-17.42,4.02,14.42),(-8.7,5.67,9.55)]):
   hull=[(-.123,0),(-.123,.115),(-.085,.266),(-.08,.776),(-.131,.754),(-.047,.927),(0,1),(.047,.927),(.131,.754),(.08,.776),(.085,.266),(.123,.115),(.123,0)]
   decor(Polygon([(x+u*height,y+h*height) for u,h in hull]),.285,17)
  dome=Point(15.5,4.312).buffer(9.316,quad_segs=9).intersection(box(5.9,4.312,25.4,15.27))
  decor(dome,.28,38)
  for n in range(10):
   x=8.51+n*1.56
   decor(box(x,4.31,x+1.43,5.69+rng.uniform(0,1.67)),.34,44 if n%3 else 50)
 s.out(v,'Mars_Relief','OSM 1503689990 / MARS',dist='Sanchez')
def sign(s):
 i=1201582197;c,w,d,a=basis(poly(i))
 for i in [1201582197,1201581916]:
  c,w,d,a=basis(poly(i));b=Local(c,a)
  b.rect(0,0,4.725,w,d,.46,10)
  b.rect(0,0,4.967,w-.44,d-.2,.09,13)
  for k in range(ceil(w/8.46)+1):
   x=(k/ceil(w/8.46)-.5)*w
   b.rect(x,0,2.21,.221,.231,4.66,14)
   if s.high:
    b.rect(x,0,4.413,.262,d-.2,.249,15)
    for side in (-1,1):b.shaft((x,0,2.201),(x,side*d*.406,4.478),.176,.176,14)
   s.boxhit('CanopyPost',b,(.316,.315,4.68),(x,0,2.34),dist='Sanchez')
  s.boxhit('Canopy',b,(w,d,.47),(0,0,4.762),dist='Sanchez')
  s.out(b,'RoadShelter','OSM '+str(i)+' / SIGN',dist='Sanchez')
 v=Local(pts['10810676341'],45.93)
 v.rect(0,-1.488,2.679,56.8,.758,5.368,54)
 v.rect(0,-1.565,.228,57.41,1.566,.459,1)
 v.rect(0,-1.501,5.362,57.1,.976,.126,15)
 word(v,'STARBASE',0,-1.923,.996,49.6,3.592,.279,17)
 if s.mid:
  for k in range(-8,9):
   v.rect(k*3.316,-2.617,.298,.65,.425,.547,14)
   v.rect(k*3.316,-2.59,.595,.58,.337,.081,51)
 s.boxhit('Sign',v,(56.83,.998,5.391),(0,-1.531,2.72),dist='Sanchez')
 s.out(v,'STARBASE','OSM 10810676341 / SIGN',dist='Sanchez',role='Landmark')
def workyard(s):
 # Preserve remaining mapped shed exteriors around production without interior services.
 covered=[984432804,1174313744,1413320503,1174316205,1201582197,1201581916,1249367958,1270592420,1487066435,20589023,20322867,1252887571]
 for i,g,t in areaquery('building'):
  if i in covered:continue
  x,y=centre(g)
  if -3005<x<-2780 and -1040<y<-845:continue
  if not (-3530<x<-2870 and -1780<y<-1022):continue
  industrial_item(s,i,g,t,'Sanchez',S)
 # Mapped municipal recreation adjacent to the industrial yard.
 if s.mid:
  c=centre(poly(1497819337));b=Local(c,48)
  patio(s,b,-4.66,0,3.46);patio(s,b,3.47,0,3.8)
  s.out(b,'OutdoorTables','OSM 1497819337 / MAP',dist='Sanchez')
def build(s):
 bay(s,984432804,1);bay(s,1174313744,2);bay(s,1413320503,3)
 mars(s);sign(s);inventory(s);stands(s);workyard(s)
 from works import build as dress
 dress(s)

