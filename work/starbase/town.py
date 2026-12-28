from architect import *
from village import residential
from streetlife import public,truck,streetlamp
from shapely import box
REF='OSM civic / COMMUNITY / HOMES'
WEST='OSM west / RIO'
amenities={561982687:('Starmart',9.7,10),561982689:('Astropub',4.3,35),561986945:('CityHall',4.25,32),829388222:('Patio',4.3,16),1193021634:('SportsHall',5.8,8),1193021635:('Payload',16.8,9),1225334079:('ActivityCenter',8.3,10),1265948702:('Medical',4.28,32),20322866:('Hikaru',4.8,35),1494068343:('WestConstruction',4.51,8),1510171071:('RioCenter',7.08,32)}
def civic(i,g,t):
 x,y=centre(g)
 if residential(i,g,t):return False
 if -2922<x<-2050 and -841<y<-200:return True
 if x<-3610 and y>-4600:return True
 return False
def sitebuilding(s,i,g,t):
 n,h,style=amenities.get(i,('Annex',None,9 if i%3==1 else 8))
 x,y=centre(g)
 ref=(WEST if x<-3610 else REF)+' / '+str(i)
 if i==561986945:ref='OSM 561986945 / HALL'
 if i==1498624693:return garage(s,i,g)
 if t.get('building')=='apartments':return apartments(s,i,g)
 if i==829388222:
  c,w,d,a=basis(g);b=Local(c,a)
  b.extrude(g,A+h-.33,.33,16,14)
  b.extrude(g.buffer(.4),A-.08,.17,0,simplify=.32)
  for p in xy(g.simplify(.8)):
   b.wheel(vec(p,A+h*.5),.173,h,Z,8,15)
  if s.high:
   for a in (-3.8,0,3.8):
    for d in (-1.9,1.8):
     b.rect(a,d,.79,2.04,.84,.101,37)
     b.disc(a,d,.4,.135,.76,15,8)
     for sign in [-1,1]:
      b.rect(a,d+sign*.72,.452,1.77,.3,.092,37)
      for u in [-1,1]:b.rect(a+.65*u,d+sign*.72,.218,.075,.078,.45,15)
  s.boxhit('PatioCanopy',b,(w*.78,d*.75 if d>3 else 8.5,.35),(0,0,h-.17))
  n='FinCanopy'
 elif i==1494068343:
  # Registry shows an unfinished footprint. Keep a slab and exposed building frame.
  c,w,d,a=basis(g);b=Local(c,a)
  b.extrude(g,A-.145,.36,1,0)
  for p,q in zip(xy(g),np.roll(xy(g),-1,axis=0)):
   if np.linalg.norm(p-q)<.2:continue
   ncol=ceil(np.linalg.norm(p-q)/8)
   b.beam(vec(p,A+h),vec(q,A+h),.21,.21,14)
   for j in range(ncol):b.box(vec(p+(q-p)*j/ncol,A+h/2),(.224,.224,h),14)
 else:
  b=lowrise(s,i,g,style,h,entrance=(g.area>72),hero=i in amenities)
  if n in ('Starmart','Medical','ActivityCenter','Astropub','CityHall','Hikaru','RioCenter') and s.mid:
   fc,l,a=front(g);v=Local(fc,a)
   ww=min(l*.935,17.9)
   if ww>3:
    v.rect(0,-1.494,3.27,ww,3.08,.181,15)
    for k in (-1,1):
     v.rect(k*(ww*.5-.23),-2.875,1.571,.152,.152,3.21,15)
     v.rect(k*(ww*.5-.23),-2.875,.24,.32,.32,.49,1)
    v.rect(0,-1.64,.095,ww+.41,3.75,.18,1)
    if s.high:
     for k in range(max(1,int(ww//1.4))):
      v.rect(-ww*.5+.38+k*1.4,-1.489,3.13,.079,2.933,.161,16)
     for k in (-1,1):
      v.rect(k*ww*.396,-2.92,.333,.86,.55,.606,35)
      v.disc(k*ww*.396,-2.92,.777,.384,.371,47,8)
    b.absorb(v)
  if n=='Payload' and s.mid:
   fc,span,a=front(g)
   v=Local(fc,a)
   for sign in (-1,1):
    x=sign*span*.242
    v.rect(x,-.152,5.35,min(6.54,span*.307),.297,10.7,15)
    v.rect(x,-.31,5.38,min(6.08,span*.29),.145,10.28,28)
   b.absorb(v)
 if i in amenities:s.out(b,n,ref)
 else:s.batch(b,n,WEST if x<-3600 else REF)
def apartments(s,i,g):
 c,w,d,a=basis(g);b=Local(c,a)
 floors=3 if d>9 else 2
 h=3.17*floors
 style=32 if i%2 else 34
 if i==1498624694:floors=4;h=13.5
 if s.mid or i==1498624694:
  b.extrude(g,A-.08,h+.08,style,simplify=.18)
  b.extrude(g.buffer(.18,join_style=2),A+h-.148,.34,11,14,simplify=.26)
 else:b.rect(0,0,h*.5,w,d,h,style)
 if s.mid:
  edges=wallset(g,eps=.3)
  for fc,span,ang in edges:
   if span<2.66:continue
   v=Local(fc,ang)
   fspan=h/floors
   count=max(1,int(round(span/4)))
   for f in range(floors):
    z=(f+.54)*fspan
    if s.high:
     v.rect(0,-.117,(f+1)*fspan-.19,span+.023,.324,.213,15)
     for j in range(count):
      x=span*((j+.5)/count-.5)
      v.rect(x,-.091,z,min(span/count-.55,2.32),.204,1.75,27)
      if j%4==0 and f>0 and span>9:
       v.rect(x,-.474,z-1.2,2.51,1.05,.14,1)
       v.rect(x,-.93,z-.19,2.52,.097,.094,15)
       for r in (-1,1):v.rect(x+1.21*r,-.93,z-.735,.097,.097,1.01,15)
    else:v.rect(0,-.071,z,span*.922,.162,1.62,24)
   if span>11:v.rect(0,-.111,1.26,2.41,.252,2.53,13)
   b.absorb(v)
   if i==1498624694 and span>11:s.boxhit('Perimeter',v,(span,.84,h),(0,.425,h*.5))
 else:
  if i==1498624694:pass
 if i!=1498624694:s.boxhit('Apartment',b,(w*.95,d*.95,h),(0,0,h*.5))
 if b.ntri>18600:raise ValueError(('apartment excessive',i,b.ntri))
 s.out(b,'CourtyardApartments' if i==1498624694 else 'RioApartments',('OSM 1498624694 / HOMES' if i==1498624694 else WEST))
def garage(s,i,g):
 c,w,d,a=basis(g);b=Local(c,a)
 for level in range(4):
  h=3.19*level
  b.rect(0,0,h+.087,w,d,.421,0)
  if level<3:
   if s.mid:
    for x in np.linspace(-w*.5+.45,w*.5-.45,15):
     for y in np.linspace(-d*.5+.46,d*.5-.46,7):
      if s.high or abs(y)>d*.39 or abs(x)>w*.41:b.rect(x,y,h+1.63,.523,.52,3.19,1)
   else:b.rect(0,0,h+1.63,w-.92,d-.96,3.19,15)
   if s.high:
    for p in (-1,1):
     b.rect(0,p*(d*.5-.1),h+.479,w-.618,.226,.714,9)
     b.rect(p*(w*.5-.1),0,h+.541,.238,d-.61,.76,9)
  elif s.high:
   for x in range(2,14):
    for y in [-1,1]:b.rect((x-7.5)*7.84,y*(d*.5-.25),h+1.833,.215,.215,3.73,14)
 s.boxhit('ParkingDeck',b,(w,d,9.748),(0,0,4.867))
 s.out(b,'ParkingStructure','OSM 1498624693 / HOMES')
def leisure(s,i,g,t):
 code=t['leisure'];c,w,d,a=basis(g)
 b=Local(c,a)
 if code=='swimming_pool':
  b.extrude(g.buffer(1.97),A-.104,.191,1,simplify=.18)
  b.extrude(g.buffer(.245),A+.069,.06,17,simplify=.14)
  b.extrude(g,A+.115,.024,49,simplify=.16)
  if s.high:
   for j in [-1,1]:
    b.line([(-w*.31+j*.343,d*.5+.53,.088),(-w*.31+j*.343,d*.5+.53,.81),(-w*.31+j*.343,d*.5-.465,.81),(-w*.31+j*.343,d*.5-.465,-.01)],.041,16,7)
 elif code=='pitch':
  sport=t.get('sport','')
  grass=50 if sport=='soccer' else 59 if sport=='tennis' else 46
  b.extrude(g,A-.168,.207,grass)
  for side in [-1,1]:
   b.rect(0,(d/2-1.19)*side,.05,w-2.4,.09,.028,23)
   b.rect((w/2-1.19)*side,0,.05,.09,d-2.4,.028,23)
  if sport=='soccer':
   b.rect(0,0,.05,.091,d-2.36,.028,23)
   b.hoop(0,0,.05,3.07,.094,.028,23,22)
   for side in [-1,1]:
    x=(w/2-1.19)*side
    b.line([(x,-2.1,0),(x,-2.1,2.23),(x,2.1,2.23),(x,2.1,0)],.056,23,7)
    b.rect(x-side*2.1,0,.05,.091,9.32,.028,23)
    for u in (-1,1):b.rect(x-side*1.051,u*4.61,.05,2.1,.091,.028,23)
  else:
   h=1.13 if sport=='tennis' else 2.37
   for side in [-1,1]:b.disc(0,side*(d/2-.87),h*.5+.065,.078,h+.09,23,8)
   for k in range(4 if s.high else 2):b.rect(0,0,h-k*.23,.028,d-1.69,.036,23 if not k else 15)
   if sport=='tennis':
    for k in (-1,1):
     b.rect(k*(w/2-8.56),0,.05,.092,d-4.27,.028,23)
     b.rect(0,k*(d/2-2.12),.05,w-2.4,.091,.028,23)
    b.rect(0,0,.05,w-17.1,.087,.028,23)
 elif code in ('park','playground'):
  b.extrude(g,A-.121,.145,50,simplify=.19)
  if s.mid:
   if code=='playground':
    for x in (-5.6,4.5):patio(s,b,x,0,3.4)
   elif i==1590602037:
    for y in [-7.33,0.,7.33]:
     b.rect(0,y,.18,2.24,.791,.264,37)
     for q in [-1,1]:b.rect(q*.72,y,.123,.13,.69,.227,15)
   for x,y in ((-.21,-.25),(.25,.32),(-.34,.16),(.36,-.07)):
    p=b.p(x*w,y*d)
    if Point(p[:2]).within(g) and Point(p[:2]).distance(STREET)>2.7:palm(s,b,x*w,y*d,6+x*4,1.12)
 else:return
 s.out(b,code+'_'+t.get('sport',''),('OSM '+str(i)+' / '+REF))
def parkcars(s):
 if not s.mid:return
 count=0
 bg=[g for i,g,t in areaquery('building') if i!=1201582197]
 tr=sh.STRtree(bg)
 drives=sh.union_all([LineString(p).buffer(1.74) for i,(p,t) in seq.items() if 'highway' in t])
 for i,g,t in areaquery('amenity'):
  if t.get('amenity')!='parking' or g.area<260 or i in (1498624693,20589023,23160488):continue
  c,w,d,a=basis(g)
  off=g.buffer(-.24)
  seats=0
  for m in range(max(1,int(d//15))):
   y0=(m-(max(1,int(d//15))-1)/2)*15
   for r in [-1,1]:
    y=y0+r*4.76 if d>=13 else 0
    if r>0 and d<13:continue
    for hidx in range(floor(w/2.88)):
     x=-.5*w+1.54+2.88*hidx
     local=Local(c,a)
     v=Local(local.p(x,y),a+90*r)
     test=Polygon([v.p(u,t)[:2] for u,t in [(-2.48,-1.16),(2.48,-1.16),(2.48,1.16),(-2.48,1.16)]])
     if not off.contains(test) or drives.intersects(test) or len(tr.query(test,predicate='intersects')):continue
     if i==1162392506 and -3142<v.c.x<-3104:continue
     if i==1162392511 and test.distance(Point((70.07,169.101)))<14.94:continue
     if s.high:v.rect(0,1.344,.019,4.95,.089,.031,23)
     rr=random.Random(i+hidx+100*m+1024*r)
     busy=(i in (1162392506,1225344774,1265944532,1496209014,1201581927,20503508,913320314,1557235262))
     if rr.random()<(.69 if busy else .47) and seats<(45 if busy else 25) and count<317:
      if hidx%4==1:truck(s,v,rr.choice([17,17,15,17]),angle=(i==1162392506))
      else:car(s,v,0,0,rr.choice([17,17,17,13,61,14,14,15,18,58]))
      seats+=1;count+=1
     s.batch(v,'BaysAndVehicles',REF)
 print('PARKING',count,flush=True)
def build(s):
 for i,g,t in areaquery('building'):
  if civic(i,g,t):sitebuilding(s,i,g,t)
 for i,g,t in areaquery('leisure'):leisure(s,i,g,t)
 parkcars(s)
 public(s)
 # Mapped construction lot retained in its recorded phase.
 g=poly(1254512849);c,w,d,a=basis(g);b=Local(c,a)
 b.extrude(g.buffer(-1),A-.122,.146,43)
 if s.mid:
  for sign in (-1,1):
   b.rect(sign*w*.351,-d*.063,.284,13.8,1.11,.52,0)
   for k in range(4):b.rect(sign*w*.351,k*1.37+1.22,.14,11.8,1.16,.284,46)
 s.out(b,'StarshipParkParcel','OSM 1254512849 / PARK')

