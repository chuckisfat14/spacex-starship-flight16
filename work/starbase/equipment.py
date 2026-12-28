"""Group exterior stock and mobile equipment on open portions of mapped industrial parcels."""
from industrial import *
from streetlife import truck,buggy,streetlamp,planter
from streets import width,selection
O='OSM industry / RGV26 / BUILD'
BUILD='OSM 17099726 / GARDEN / BUILD / OLM'
LAUNCH='OSM launch / P1 / P2 / WORKS'
MAS='OSM 563895529 / MAS / MAS26'
def square(b,w,d):
 return Polygon([b.p(w*x,d*y)[:2] for x,y in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]])
def shade(s,b):
 b.rect(0,0,.261,12.28,3.08,.466,14)
 b.rect(0,0,1.601,11.97,2.81,2.51,8)
 if s.high:
  for sign in (-1,1):
   y=1.402*sign
   b.rect(2.936,y,1.62,3.31,.117,1.884,30)
   b.rect(-3.4,y,1.62,3.84,.118,1.845,28)
   b.rect(-.641,y,1.516,1.057,.119,2.18,14)
   for j in range(-3,4):b.rect(2.962+j*.447,y*1.084,1.558,.082,.165,2.104,15)
   b.rect(sign*6.029,0,1.604,.133,2.263,2.29,30)
 b.rect(0,0,2.962,12.14,2.933,.233,14)
 for x in [-3.43,3.43]:
  b.disc(x,0,3.264,.911,.487,55,10)
  b.disc(x,0,3.489,.831,.128,31,10)
 s.boxhit('AirCase',b,(12.2,3.01,3.4),(0,0,1.737))
def stock(s,b,variant):
 shipping=variant in (0,1)
 if shipping:
  length=12.2 if variant else 6.04
  ht=2.827 if variant else 2.464
  b.rect(0,0,ht*.5,length,2.437,ht,9 if variant else 8)
  for u in (-1,1):
   if s.high:
    for v in [-1,1]:
     b.rect(u*(length*.5),v*1.177,ht*.5,.147,.144,ht+.106,14)
     b.rect(u*(length*.5),v*.57,ht*.484,.088,1.102,ht-.27,28)
     for r in [-1,1]:b.rect(u*(length*.5+.08),v*.57+r*.39,ht*.503,.069,.071,ht-.26,16)
    for k in range(ceil(length/.513)):
     x=(k+.5)*length/ceil(length/.513)-length*.5
     b.rect(x,1.216*u,ht*.52,.064,.102,ht*.89,8 if variant else 9)
   for k in [.083,ht-.083]:b.rect(0,1.221*u,k,length,.113,.15,15)
  s.boxhit('CargoBox',b,(length+.1,2.516,ht),(0,0,ht*.5))
 else:
  # Parallel cribbing and two visible classes of pipe, slab or truss stock.
  for x in [-4.48,0,4.48]:
   b.rect(x,0,.197,.58,3.811,.393,37)
   if s.high:
    for y in (-1.716,1.716):b.rect(x,y,.934,.242,.237,1.899,12)
  if variant==2:
   for j in range(6 if s.high else 4):
    z=.827 if j<4 else 1.552;y=(j-1.5)*.799 if j<4 else (j-4.5)*.799
    if s.high:
     b.lathe(b.p(0,y,z),[(.407,-5.84),(.407,5.84),(.358,5.84),(.358,-5.84)],10,55,True,b.x)
    else:b.tube((-5.84,y,z),(5.84,y,z),.392,55,6)
  elif variant==3:
   for k in range(5 if s.high else 2):
    b.rect(0,0,.449+k*.201,11.03,3.166,.142,14 if k%2 else 15)
    for sign in [-1,1]:b.rect(4.06*sign,0,.551+k*.201,.23,3.046,.061,37)
  else:
   for j in [-1,1]:
    if s.high:lattice(b,(-5.183,.821*j,.384),(5.183,.821*j,.384),1.289,1.346,14,False)
    else:b.rect(0,.821*j,.95,10.377,1.318,1.195,14)
  s.boxhit('Stock',b,(11.71,3.668,1.739),(0,0,.862))
def lift(s,b,idx):
 # Folded boom and basket. Keep these workday props below the flight arm envelope.
 k=56 if idx%5 else 12
 b.rect(0,0,.733,3.549,2.037,.847,15,bevel=.16)
 b.rect(-.326,0,1.461,2.843,1.797,.862,k,bevel=.16)
 b.rect(-1.77,0,1.712,.497,1.815,.646,15)
 for side in (-1,1):
  for sign in [-1,1]:
   b.wheel(b.p(sign*1.051,side*1.033,.513),.529,.362,b.y,10 if s.high else 6,15)
   if s.high:b.wheel(b.p(sign*1.051,side*1.218,.513),.294,.079,b.y,8,k)
 if s.high:
  b.rect(-1.072,0,2.172,.741,1.417,1.334,k)
  b.wheel(b.p(-1.023,0,2.428),.279,1.519,b.y,9,14)
 b.shaft((-1.011,0,2.401),(2.337,0,1.937),.523,.573,k)
 b.shaft((2.29,0,1.961),(4.041,0,1.227),.331,.312,14)
 b.rect(4.451,0,1.075,1.127,1.898,.124,31)
 if s.high:
  for x in [3.976,4.945]:
   for y in [-.867,.867]:b.rect(x,y,1.581,.059,.055,1.053,k)
   b.rect(x,0,2.048,.064,1.812,.073,k)
  for y in [-.867,.867]:b.rect(4.441,y,2.048,1.019,.074,.074,k)
 else:b.rect(4.447,0,1.525,1.092,1.835,.863,k)
 s.boxhit('BoomLift',b,(7.028,2.451,2.636),(1.458,0,1.325))
def tanker(s,b):
 # Parked tanker trailer similar to the tanker visible in the Massey's flyover.
 b.rect(-.38,0,1.164,13.811,2.461,.317,14)
 b.rect(5.711,0,1.75,2.708,2.494,1.71,17)
 b.rect(5.865,0,2.788,2.299,2.477,.858,38)
 b.rect(5.716,0,3.304,2.712,2.501,.266,17)
 b.rect(7.086,0,1.98,.094,1.865,.917,15)
 b.lathe(b.p(-1.677,0,2.318),[(.107,-5.877),(.972,-5.656),(1.197,-5.427),(1.197,5.435),(.978,5.652),(.113,5.869)],13,55,False,b.x)
 for x in [-6.201,-5.16,3.39,6.168]:
  for y in (-1.08,1.08):
   b.wheel(b.p(x,y,.547),.544,.353,b.y,8,15)
   if s.high:b.wheel(b.p(x,y*1.166,.543),.331,.091,b.y,8,55)
 if s.high:
  for j in (-1,0,1):b.wheel(b.p(-1.65+j*3.792,0,2.31),1.242,.211,b.x,14,14)
  b.rect(-1.639,0,3.681,9.945,.623,.133,31)
  guard(b,(-6.479,.28,3.71),(3.289,.28,3.71),.852,2.348,14,.04)
  for sign in [-1,1]:
   b.rect(7.111,sign*.961,1.278,.109,.426,.187,51)
   b.rect(-7.261,sign*.962,1.311,.078,.428,.192,61)
 s.boxhit('Tanker',b,(14.54,2.575,3.482),(-.183,0,1.746))
def cone(s,b,x,y):
 if s.high:
  b.rect(x,y,.051,.422,.422,.094,15)
  b.band(x,y,.234,.175,.116,.31,56,6)
  b.band(x,y,.462,.116,.08,.146,23,6)
  b.band(x,y,.601,.079,.043,.144,56,6)
 else:b.band(x,y,.348,.177,.043,.737,56,5)
def cart(s,c,a,dist,source,name='Pickup',kind=0):
 b=Local(c,a)
 if name=='Pickup':truck(s,b,17 if kind%4 else 14,rig=kind%4==3)
 elif name=='Tanker':tanker(s,b)
 elif name=='Lift':lift(s,b,kind)
 elif name=='Utility':buggy(s,b,0,0)
 elif name=='Skid':shade(s,b)
 elif name=='Lamp':streetlamp(s,b,0,0,9.765,True)
 else:stock(s,b,kind)
 s.batch(b,name,source,dist=dist,step=122)
def exclusion(s):
 obstacles=[]
 for i,g,t in areaquery('building'):obstacles.append(g.buffer(1.386))
 for i,g,t in areaquery('amenity'):
  if t['amenity'] in ('parking','shelter'):obstacles.append(g.buffer(.764))
 for i,p,t,g,q in selection(s):
  w=width(i,p,t);obstacles.append(g.buffer(w*.5+.381))
 for i in (1549520048,1549520049,1486752424,1352374225,1549519359):obstacles.append(poly(i).buffer(1.6))
 # This set is common between all LODs. Protect the spawn views and large civil works.
 for x,y,r in [(0,-33.5,88),(365,-102,85),(414,-162,16),(-3197,-1248,12),(-3119,-1103,11),(-9151,-5050,12),(-3124,-1550,13),(-3095,-1566,8),(-2779,-1239,16)]:
  obstacles.append(Point(x,y).buffer(r))
 for i in [984432804,1174313744,1413320503]:
  obstacles.append(poly(i).buffer(6.22))
 return obstacles
def yard(s,code,dist,parcels,selection_list,angle,ref):
 if not s.mid:return
 rng=random.Random(code)
 region=sh.union_all([poly(i) for i in parcels]).buffer(-4.01)
 c,w,d,a=basis(region)
 blocked=sh.STRtree(exclusion(s))
 keep=[];count=Counter()
 for name,goal,variant,invalid in selection_list:
  rows=0
  margin={'Pickup':(6.74,3.31),'Tanker':(15.69,4.08),'Lift':(10.21,3.13),'Stock':(12.58,4.41),'Skid':(13.42,4.053),'Lamp':(1.9,1.91),'Utility':(3.64,2.17)}
  w,d=margin[name];xmin,ymin,xmax,ymax=region.bounds
  for _ in range(2500):
   if rows>=goal:break
   x=rng.uniform(xmin,xmax);y=rng.uniform(ymin,ymax)
   p=Point(x,y)
   if not region.contains(p) or len(blocked.query(p,predicate='intersects')):continue
   if invalid and invalid(x,y):continue
   # Orient staging to the major mapped parcel grid.
   a=angle+rng.choice([0,0,0,0,90,90,180,270])+rng.uniform(-1.6,1.6)
   g=Local((x,y),a)
   q=square(g,w,d)
   if not region.contains(q) or len(blocked.query(q,predicate='intersects')):continue
   if any(v.intersects(q) for v in keep):continue
   keep.append(q.buffer(.83))
   cart(s,(x,y),a,dist,ref,name,variant[rows%len(variant)])
   count[name]+=1;rows+=1
 print('YARD',dist,dict(count),flush=True)
def stripe(s,b,width,length,px,py):
 if not s.mid:return
 h=.031
 b.rect(px,py,.036,width,length,.045,3)
 for u in [-1,1]:
  x=px+u*(width*.5-.34)
  b.rect(x,py,.059,.131,length,.022,12)
  b.rect(x-.28*u,py,.062,.051,length,.022,23)
  if s.high:
   for i in range(max(1,int(length//2.71))):
    v=(i+.5)/max(1,int(length//2.71))
    b.rect(x-.621*u,py+length*(v-.5),.063,.086,.571,.027,57)
   for i in [-2,-1,0,1,2]:
    b.rect(px+width*.126*i,py-length*.423,.072,.831,.187,.024,23)
def production(s):
 if not s.mid:return
 ref='OSM 1252887571 / HQ / BUILD'
 for fc,l,a in wallset(poly(1252887571)):
  if not 48<a<125:continue
  b=Local(fc,a)
  sign=1
  for j in range(max(1,int(l//15))):
   x=((j+.5)/int(l//15)-.5)*l
   if 108<a<125 and abs(x)<14:continue
   planter(s,b,x,-4.457,4.55)
   if s.high:
    for q in [-1,1]:
     b.rect(x+q*3.052,-4.49,.374,.97,.972,.695,1)
     b.rect(x+q*3.052,-4.49,.79,1.025,.998,.146,37)
  if 108<a<125:
   for y in [-12.22,-19.522]:
    b.rect(0,y,.018,23.58,.087,.016,23)
   for k in range(-4,5):b.rect(k*2.864,-15.89,.021,.137,7.217,.028,23)
  s.batch(b,'Forecourt',ref,dist='Works')
 # Spaced line of parked service pickups in the paved office forecourt.
 for i,x in enumerate([-19.63,-16.82,15.815,18.722]):
  b=Local((-2595.64,-906.66),115.76)
  c=b.p(x,-16.33)
  cart(s,c,b.ang+90,'Works',ref,'Pickup',i)
 # Footway toward the countdown clock.
 b=Local(pts['14041219606'],55.6)
 for u in (-1,1):
  planter(s,b,7.86*u,0,4.324)
  for j in range(4):
   x=u*(4.94+j*1.65)
   b.disc(x,-1.63,.579,.117,1.171,14,8)
   b.disc(x,-1.63,1.15,.129,.083,23,8)
 b.rect(0,-1.56,.018,23.176,4.68,.052,1)
 s.batch(b,'ClockApron',ref,dist='Works')

