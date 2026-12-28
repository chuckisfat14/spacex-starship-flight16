"""The open service yards and partly scaffolded future launch mount at Sanchez."""
from equipment import *
MOUNTREF='OSM 1549520048 / OLM / BUILD'
BAYREF='OSM 1549520049 / GIGA / BUILD'
def mountbench(s):
 c,w,d,a=basis(poly(1549520048))
 b=Local(c,a)
 # Empty metallic launch table on cribbing, as stored at Sanchez, isolated from the flight hardware.
 b.rect(0,0,.103,w,d,.226,0)
 for sign in [-1,1]:
  y=sign*7.057
  b.rect(0,y,1.439,16.925,2.273,2.495,14)
  b.rect(0,y,2.879,18.084,2.883,.58,15)
  if s.mid:
   for k in range(-4,5):
    b.rect(k*1.987,y+sign*1.173,1.502,.351,.381,2.096,55)
    if s.high:
     b.shaft((k*1.987-.91,y+sign*1.198,.587),(k*1.987+.81,y+sign*1.198,2.482),.137,.148,55)
 b.hoop(0,0,3.788,7.953,2.953,1.61,15,s.choose(48,24,16))
 b.hoop(0,0,4.604,7.632,2.879,.32,55,s.choose(48,24,16))
 if s.mid:
  for j in range(16):
   t=22.5*j
   u=Local(c,a+t)
   u.rect(6.104,0,5.156,2.254,1.017,.867,14)
   if s.high:
    for q in (-1,1):
     u.rect(6.616,q*.426,5.446,.341,.165,1.983,15)
     u.rect(6.177,q*.411,5.937,1.164,.138,.153,55)
    u.wheel(u.p(6.32,0,5.91),.276,1.039,u.y,8,14)
   b.absorb(u)
  for n in range(4):
   u=Local(c,a+90*n)
   for k in range(-4,5):
    x=k*2.208
    for y in (-8.925,-7.96):
     u.rect(x,y,3.624,.097,.094,7.114,55)
    if s.high and k<4:u.shaft((x,-8.887,.217),(x+2.207,-8.887,6.942),.061,.076,14)
   for z in [1.398,3.611,5.84]:
    u.rect(0,-8.463,z,17.861,1.01,.17,31)
    u.rect(0,-8.897,z+.923,17.879,.084,.082,57)
    if s.high:u.rect(0,-8.914,z+.467,17.891,.059,.059,55)
   b.absorb(u)
 s.boxhit('AssemblyBench',b,(18,18,6.969),(0,0,3.497),'Sanchez')
 s.out(b,'Pad1_MountInAssembly',MOUNTREF,dist='Sanchez',role='Fixed equipment')
def entries(s):
 if not s.mid:return
 for i in (1597590058,1597590059,1286528729,1286528730):
  a,b=pts4(i)[[0,1]]
  if i==1286528730:a,b=b,a
  d=b-a;heading=degrees(atan2(d[1],d[0]))+(90 if i in (1597590058,1597590059) else -90)
  g=Local(b,heading)
  length=27.825 if i in (1597590058,1597590059) else 8.387
  # orient outward in the same direction as the mapped approach lane
  stripe(s,g,15.207,length,0,-length*.5)
  for sign in (-1,1):
   x=sign*8.615
   for j in range(4 if length>10 else 2):cone(s,g,x,-2.133-j*2.798)
   if s.high:
    g.rect(x+1.32*sign,-1.879,1.238,.437,.41,2.59,14)
    for z in (.61,1.62):g.rect(x+1.32*sign,-1.878,z,.491,.482,.267,57)
    if length>15:g.rect(x,-19.108,.023,.8,11.234,.078,1)
  s.batch(g,'TransferLanes',BAYREF,dist='Bays')
 # Stacked transport saddles along the margin of the actual workstand rows.
 g=poly(1549520049);c,w,d,a=basis(g)
 for sign in (-1,1):
  u=Local(c,a)
  for k in range(-4,5):
   x=k*11.712;y=sign*(d/2-1.076)
   p=u.p(x,y)
   if not g.buffer(.242).contains(Point(p[:2])):continue
   v=Local(p,a)
   v.rect(0,0,.169,10.211,.148,.29,1)
   if s.high:
    for j in range(-3,4):v.rect(j*1.113,0,.309,.244,.211,.112,57)
   s.batch(v,'StagingPerimeter',BAYREF,dist='Bays')
def frontages(s):
 if not s.mid:return
 for i in (984432804,1174313744,1413320503):
  g=poly(i)
  for fc,l,a in wallset(g,eps=.42):
   b=Local(fc,a)
   if i==1413320503 and a>0 and a<90:continue
   # Exterior loading bays and lights attach to the cladding only.
   for u in (-1,1):
    x=(l/2-4.49)*u
    b.rect(x,-.986,1.467,2.733,.792,2.916,9)
    b.rect(x,-1.416,1.521,2.394,.19,2.514,30)
    b.rect(x,-1.158,2.971,2.869,1.451,.227,15)
    if s.high:
     for j in [-1,1]:
      px=x+1.432*j
      b.disc(px,-1.946,.541,.095,1.115,57,8)
      b.rect(px,-.962,1.365,.126,1.003,2.622,14)
     b.rect(x,-1.511,1.353,.137,.143,2.669,14)
     b.rect(x,-1.57,1.9,.572,.093,.25,57)
    if i==1174313744 and a<0:
     for q in [0,1,2]:
      b.rect(x+u*3.26,-1.094,1.16+q*.842,1.162,.933,.742,55 if q else 14)
   if s.high:
    for j in range(ceil(l/5.6)):
     x=-l*.5+(j+.5)*l/ceil(l/5.6)
     b.rect(x,-.554,.557,l/ceil(l/5.6)-.062,.158,.916,9)
   s.batch(b,'AccessCabinets',BAYREF,dist='Bays')
def parking(s):
 if not s.mid:return
 for i in (1201582197,1201581916):
  c,w,d,a=basis(poly(i))
  # Covered parking on the bay side of the iconic sign.
  b=Local(c,a)
  for j in range(round(w/8.46)):
   x=((j+.5)/round(w/8.46)-.5)*w
   p=b.p(x,2.613)
   if (p-vec(pts['10810676341'])).length<30:continue
   if j%3==1:continue
   v=Local(p,a+90)
   truck(s,v,17 if j%2==0 else 55,angle=j%4==3)
   s.batch(v,'ServiceFleet',BUILD,dist='Sanchez')
  if s.high:
   for j in np.arange(-w*.45,w*.48,12):
    b.rect(j,-d*.5+.492,4.388,2.924,.379,.077,51)
   s.batch(b,'CanopyLighting',BUILD,dist='Sanchez')
 v=Local(pts['10810676341'],45.93)
 for sign in (-1,1):
  # Painted parking boundaries clear the photo stop.
  v.rect(30.27*sign,-7.312,.003,.138,8.181,.026,23)
  for k in range(5):
   x=(30.82+k*1.646)*sign
   v.rect(x,-7.033,.009,.118,7.059,.026,23)
  for x in (29.6,39.351):
   v.disc(x*sign,-3.214,.582,.132,1.143,14,7)
   v.disc(x*sign,-3.214,1.112,.139,.127,23,7)
  if s.high:streetlamp(s,v,sign*31.856,-2.709,8.41)
 s.batch(v,'SignForecourt',BUILD,dist='Sanchez')
def build(s):
 mountbench(s);entries(s);frontages(s);parking(s)
 yard(s,2001,'Sanchez',[17099726],[
  ('Stock',17,[0,1,2,3,4],None),('Skid',4,[0],None),
  ('Lift',11,[0,1,2],None),('Pickup',22,[0,1,2,3],None),('Lamp',13,[0],None)],46.25,BUILD)
 yard(s,2002,'Works',[12405855],[
  ('Stock',8,[2,3,1],lambda x,y:x>-2870),('Lift',5,[0,1,2],lambda x,y:x>-2860),
  ('Pickup',13,[0,0,2,3],lambda x,y:x>-2720),('Lamp',6,[0],lambda x,y:x>-2670)],45.49,O)

