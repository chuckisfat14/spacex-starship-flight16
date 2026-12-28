"""Additional site-scale exterior treatment for the launch campus and the historic display."""
from equipment import *
from verge import clump
HOP='OSM 732730820 + 968227804 + 968227806 + 968227808 / HOPPER'
def support(s,b):
 if not s.mid:return
 b.disc(10.61,0,.253,1.057,.319,0,10)
 b.disc(10.61,0,.411,.897,.171,55,12)
 b.disc(10.61,0,.527,.712,.159,14,10)
 start=V((10.61,0,.295));end=V((4.119,0,11.64))
 a=end-start
 for t in (.068,.367,.615,.893):
  b.tube(start+a*(t-.012),start+a*(t+.012),.594,14 if t<.25 else 55,12 if s.high else 7)
 if s.high:
  # Shallow external sleeves and edge strips emphasize the changing specular break of each leg.
  for j in range(5):
   p=start+a*(.09+j*.154)
   b.tube(p,p+a*.147,.558 if j%2 else .537,20 if j%2 else 16,14)
  for j in [-1,1]:
   b.rect(4.508,j*.438,10.496,.319,.126,2.952,14)
   b.shaft((4.388,j*.449,11.873),(5.559,j*.449,9.993),.138,.093,55)
   b.tube((4.456,j*.284,10.84),(9.89,j*.284,1.68),.076,55,7)
   b.wheel(b.p(7.951,.362*j,4.498),.343,.378,b.y,10,14)
   b.wheel(b.p(7.951,.561*j,4.498),.191,.169,b.y,8,16)
  for t in (.134,.644):b.tube((10.61-3.59*t,0,.212+4*t),(10.61-3.59*t-.172,0,.212+4*t+.192),.469,14,8)
def display(s):
 if not s.mid:return
 c=(70.07,169.101)
 b=Local(c,-4.8)
 for j in range(3):
  b.hoop(0,0,4.405-j*.17,4.34-j*.082,.128,.125,14 if j!=1 else 55,32 if s.high else 18)
 if s.high:
  for j in range(12):
   u=Local(c,-4.8+j*30)
   u.rect(4.498,0,9.908,.046,.071,9.925,55)
   if j%3!=1:
    for k in range(6):
     u.rect(4.503,.123,5.312+k*1.66,.032,.096,.227,14)
   b.absorb(u)
  for z,rad in [(15.171,4.468),(16.227,4.022),(16.891,3.308),(17.551,2.1)]:
   b.hoop(0,0,z,rad,.101,.105,55,32)
  for i in range(8):
   u=Local(c,45*i-8)
   u.line([(4.425,0,15.278),(4.04,0,16.23),(3.301,0,16.922),(2.236,0,17.488),(.86,0,17.904)],.037,55,7)
   b.absorb(u)
  # Small trim and equipment supports on the public display.
  for j in (0,.48,1.94,3.427,4.88,6.749):
   b.rect(4.754,.113,j+7.711,.504,.392,.086,14)
  b.disc(0,0,17.91,.541,.174,14,9)
  for k in (-1,1):b.disc(1.86*k,0,17.621,.181,.193,55,9)
 s.batch(b,'HistoricShell',HOP,dist='Approach')
 for p,a,k in [((58.748,161.529),-3.151,1),((67.898,182.109),-3.654,2)]:
  cart(s,p,a,'Approach',HOP,'Pickup',k)
 b=Local((66.7,158.376),-5.11)
 for k in [-3,-1,1,3,5]:
  cone(s,b,k*1.467,.038)
 for x in [-5.38,1.673,8.094]:
  b.rect(x,.411,.075,3.24,.244,.214,1)
  b.rect(x,.411,.199,.48,.217,.069,12)
 if s.high:
  for x in [-3.93,-2.679]:
   b.rect(x,.691,.684,1.112,1.12,1.341,14)
   b.rect(x,.107,.642,.828,.11,1.012,30)
   b.rect(x,.686,1.382,1.174,1.215,.127,16)
 s.batch(b,'MuseumEdge',HOP,dist='Approach')
 # Two short roadside concrete sections from the mapped broken wall west of the display.
 for a,b in zip(pts4(1272438443)[:-1],pts4(1272438443)[1:]):
  u,v=vec(a),vec(b)
  g=Local((u+v)*.5,degrees(atan2((v-u).y,(v-u).x)))
  g.rect(0,0,.439,(v-u).length,.502,.913,0)
  g.rect(0,0,.923,(v-u).length,.593,.211,1)
  s.batch(g,'WestWall','OSM 1272438443 / HOPPER',dist='Approach')
 # Fill the intermediate verge between the state road, the scrub patch and the parking surface.
 rng=random.Random(76543)
 paved=poly(1162392511).buffer(.54)
 for i in range(417 if s.high else 186):
  p=(rng.uniform(53.851,91.758),rng.uniform(137.087,179.719))
  if paved.contains(Point(p)) or (p[0]<84.5 and p[1]>156.812):continue
  if p[0]<58.25 and p[1]<139.71:continue
  t=1 if i%8==2 else (2 if i%4==0 and p[0]>83 else 0)
  clump(s,p,i+63043,rng.uniform(.33,.891) if t<2 else rng.uniform(.81,1.76),t)
def service(s):
 if not s.mid:return
 reserve=[
  LineString(x).buffer(3.14) for x in [((212,-6.27),(314,-29.79)),((324,-26.2),(388,-41)),((212,52.1),(320,27.86)),((47,22.91),(103,9.62)),((147.5,12.3),(293.7,-21.3))]]
 blocked=sh.STRtree(reserve)
 def clear(x,y):
  return x<123 or y<-56 or x>486 or (x<159 and y<11) or (x<278 and y>69) or len(blocked.query(Point(x,y).buffer(6.6),predicate='intersects'))
 yard(s,2003,'Farm',[12733792],[
  ('Skid',9,[0],clear),('Stock',9,[0,1,2],clear),('Tanker',3,[1],clear),('Lift',6,[0,1],clear),
  ('Pickup',21,[1,2,0,2,3],clear),('Lamp',11,[1],clear)],-12.93,LAUNCH)
 def approach(x,y):
  return x>110 or y<34 or y>113 or x<-77 or (5<x<55 and y>61)
 yard(s,2004,'Approach',[12733792],[
  ('Stock',4,[0,1,3],approach),('Lift',4,[0,1],approach),('Pickup',8,[1,2,0],approach),('Lamp',4,[0],approach)],-7.81,LAUNCH)
 # Interior shielding wall along the tank grouping. Follow only the public map surface here.
 if s.mid:
  u,v=vec(pts4(1240890715)[0]),vec(pts4(1240890715)[-1])
  g=Local((u+v)*.5,degrees(atan2((v-u).y,(v-u).x)))
  h=5.5;w=(v-u).length;count=ceil(w/5.197)
  for j in range(count):
   x=w*((j+.5)/count-.5)
   g.rect(x,0,h*.49,w/count-.032,.579,h,1 if j%7 else 0)
   if s.high:
    for sign in [-1,1]:
     g.rect(x-.061,sign*.367,.568,w/count-.098,.231,1.091,0)
     g.rect(x+w/(count*2),sign*.421,h*.5,.21,.29,h,9)
  g.rect(0,0,5.522,w+.086,.792,.293,0)
  s.boxhit('TankScreen',g,(w,.619,5.61),(0,0,2.775),dist='Farm')
  s.batch(g,'TankScreen','OSM 1240890715 / WORKS',dist='Farm')
def build(s):
 display(s);service(s)
def rebuild(s):
 if not s.mid:return
 # Keep all low roadside staging over the surveyed area of construction.
 def acceptable(x,y):
  return x<104 or x>483 or y>-70 or y<-229 or ((x-410)**2+(y+164)**2)<28**2
 yard(s,2005,'PadOne',[1486712971],[
  ('Stock',24,[0,1,2,3,3,4],acceptable),('Skid',5,[1],acceptable),('Lift',8,[1,2,3],acceptable),
  ('Pickup',17,[1,2,0,3],acceptable),('Lamp',8,[1],acceptable)],-1.36,LAUNCH)
 # Small mobile devices and shuttering on the raised trench, far enough from the edges.
 b=Local((365.375,-101.933),51.52,0)
 for j in range(5):
  x=-29.347+3.114*j
  cone(s,b,x,-17.16);cone(s,b,x,13.87)
  if s.high:
   b.rect(x,-18.847,.336,2.892,.736,.695,1)
   b.rect(x,-18.847,.762,2.551,.336,.211,56)
 for u in [-1,1]:
  x=32.226*u
  for j in range(3):
   y=-19.399+j*1.528
   b.rect(x,y,.4,4.114,1.038,.792,14)
   if s.high:
    for k in range(4):b.rect(x-1.59+k*1.026,y,.899,.136,1.081,.217,55)
   b.rect(x,y,.991,4.113,.882,.117,19)
 s.batch(b,'Shuttering',LAUNCH,dist='PadOne')
 # Dark metal facing of the mapped line of containers along the state road.
 q=LineString(pts4(837653769)).simplify(.463)
 for a,c in zip(list(q.coords)[:-1],list(q.coords)[1:]):
  u=vec(a);v=vec(c);w=(v-u).length
  b=Local((u+v)*.5,degrees(atan2((v-u).y,(v-u).x)))
  m=round(w/5.952)
  for j in range(max(1,m)):
   x=w*((j+.5)/max(1,m)-.5)
   b.rect(x,.103,1.575,w/max(1,m)-.04,.154,3.189,13)
   if s.high:
    for k in (-1,1):
     b.rect(x+k*w/max(1,m)*.474,.205,1.583,.064,.065,3.113,14)
     b.rect(x,.184,1.584+k*1.487,w/max(1,m)-.033,.066,.072,14)
  s.batch(b,'RoadScreen','OSM 837653769 / WORKS',dist='Approach')
