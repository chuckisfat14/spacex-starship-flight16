from tower import *
MAS='OSM 563895529 / MAS / MAS26 / RGV26'
def press(s):
 b=Local(centre(poly(1225344783)),5)
 n=s.choose(32,18,10)
 b.disc(0,0,.414,8.08,.93,0,n)
 b.hoop(0,0,1.651,6.841,.584,1.75,15,n)
 b.disc(0,0,2.45,5.32,.453,14,n)
 b.disc(0,0,20.97,6.441,1.531,55,n)
 b.hoop(0,0,20.71,7.236,.977,1.118,14,n)
 b.disc(0,0,21.774,4.817,.911,15,n)
 for j in range(12):
  a=tau*j/12;x=6.142*cos(a);y=6.142*sin(a)
  b.disc(x,y,10.977,.284 if j%3 else .441,20.057,55,9 if s.high else 6)
  if s.mid:
   for z in [2.379,18.12,20.05]:
    b.disc(x,y,z,.519,.473,15,10)
   b.rect(x,y,21.547,2.354,.62,.514,15,j*30)
 if s.high:
  for j in range(36):
   x,y=7.038*cos(tau*j/36),7.038*sin(tau*j/36)
   b.disc(x,y,21.89,.054,1.17,55,6)
  for z in [21.979,22.422]:b.hoop(0,0,z,7.122,.109,.074,14,36)
 from westlife import collars
 collars(s,b)
 s.boxhit('CompressionRig',b,(14.28,14.28,22.48),(0,0,11.24),dist='Massey',shape=2)
 s.out(b,'CompressionRig',MAS,dist='Massey')
def ringstand(s,i,tag,h,diam,cage=False):
 c=centre(poly(i));b=Local(c,0)
 r=diam/2;n=s.choose(28,16,10)
 b.disc(0,0,.291,r+1.13,.66,0,n)
 b.hoop(0,0,h-.57,r,.694,1.154,14,n)
 b.hoop(0,0,h-.02,r-.512,.399,.294,16,n)
 b.hoop(0,0,1.56,r+.05,.45,1.492,55,n)
 pitch=8 if r>6 else 6
 for k in range(pitch):
  a=tau*k/pitch
  x,y=(r-.33)*cos(a),(r-.33)*sin(a)
  b.rect(x,y,h*.5,.51,.613,h,15,degrees(a))
  if s.mid:
   x1,y1=(r-.33)*cos(a+tau/pitch),(r-.33)*sin(a+tau/pitch)
   b.shaft((x,y,.74),(x1,y1,h-1.133),.073 if cage else .298,.089 if cage else .294,55)
   if cage or s.high:b.shaft((x1,y1,.74),(x,y,h-1.133),.099 if cage else .295,.106 if cage else .316,14)
   for j in (-1,1):b.disc(x+.27*j,y,h+.17,.143,.477,55,7)
 if cage:
  for z in range(3,int(h),3):b.hoop(0,0,z,r-.145,.178,.28,14,n)
 s.boxhit('Frame',b,(diam,diam,h),(0,0,h*.5),dist='Massey',shape=2)
 s.out(b,tag,MAS,dist='Massey')
def fire(s):
 c=centre(poly(1263666921));b=Local(c,89.57)
 b.rect(0,0,.448,62.7,17.28,1.041,0)
 for side in [-1,1]:
  b.rect(0,8.06*side,3.079,62.487,1.097,6.185,0)
  s.boxhit('TestWall',b,(62.488,1.12,6.186),(0,side*8.063,3.08),dist='Massey')
  if s.mid:
   for k in range(18):
    x=(k-8.5)*3.436
    b.rect(x,side*7.441,3.409,3.36,.186,5.496,14)
    b.rect(x,side*8.102,6.371,3.36,1.16,.445,15)
   for j in range(8):
    xx=side*(.311+j*1.948)
    b.shaft((xx,0,4.022-j*.387),(xx+side*2.043,0,3.622-j*.387),.387,14.773,14)
  for u in [-1,1]:
   b.rect(u*6.116,side*7.53,6.083,2.016,1.681,2.996,0)
 for z,r in [(7.537,7.196),(8.754,6.667),(9.33,6.466)]:b.hoop(0,0,z,r,r*.284,1.198,15 if z<8 else 55,24)
 if s.mid:
  for j in range(16):
   x=5.445*cos(tau*j/16);y=5.445*sin(tau*j/16)
   b.rect(x,y,10.14,.811,.742,1.072,14,22.5*j)
 # A fixed lattice service gantry visible over the test apron.
 g=Local(b.p(0,12.38),-1.251)
 ht=34.85
 for x in (-2.152,2.152):
  for y in (-2.421,2.421):g.rect(x,y,ht/2,.453,.521,ht,14)
 for j in range(7):
  z=j*(ht/7)
  for side in (-1,1):
   g.shaft((-2.152,side*2.421,z),(2.152,side*2.421,z+ht/7),.35,.295,14)
   g.shaft((side*2.152,-2.421,z),(side*2.152,2.421,z+ht/7),.311,.286,14)
  g.rect(0,0,z+.02,5.187,5.506,.319,15)
  if s.high:
   for side in [-1,1]:guard(g,(side*2.538,-2.36,z+.174),(side*2.538,2.361,z+.174),1.041,1.75,14,.059)
   for x in (-1.22,.11,.86):g.disc(x,-2.867,z+ht/14,.169,ht/7,16,9)
 g.rect(0,0,ht-.228,5.815,6.052,.511,10)
 lattice(g,(0,0,8.227),(8.466,0,8.227),2.353,1.614,14,s.high)
 s.boxhit('Gantry',g,(4.624,4.886,ht),(0,0,ht/2),dist='Massey')
 s.boxhit('TestStand',b,(13.48,13.48,10.627),(0,0,5.313),dist='Massey',shape=2)
 s.out(g,'ServiceGantry',MAS,dist='Massey')
 s.out(b,'StaticFireTrench',MAS,dist='Massey')
def extension(s):
 if not s.mid:return
 # Early construction grading. The site expansion is not treated as a completed second facility.
 c=centre(poly(1571867481))
 g=Local(c,-2.825)
 area=poly(1571867481).buffer(-19.1)
 for j in range(-3,4):
  for k in range(-2,3):
   x=j*41;y=k*52
   p=Point(g.p(x,y)[:2])
   if p.within(area) and p.distance(STREET)>12:
    g.rect(x,y,.092,26,17.611,.192,43)
    if (j+k)%2:
     for d in (-1,1):g.rect(x+d*7.5,y,.87,7.567,1.017,1.62,14)
 s.out(g,'Grading','OSM 1571867481 / MAS26',dist='Massey')
def edges(s):
 if not s.mid:return
 for i,(p,t) in seq.items():
  if not t.get('barrier') or t['barrier'] not in ('fence','wall'):continue
  if i in [1483529077,1223387300,808601605,943324297]:continue
  x,y=mid(p)
  if x<-3600 or x>550:continue
  if x<-900 and y<-1020:continue
  if LineString(p).length<30:continue
  if x>-150 and -95<y<54 and x<72:continue
  if t.get('barrier')=='wall' and x>140:continue
  rr=LineString(p).simplify(.16)
  for a,b in zip(list(rr.coords),list(rr.coords)[1:]):
   u=vec(a);v=vec(b);c=(u+v)*.5;dx=v-u;l=dx.length
   if l<1:continue
   t0=Local(c,degrees(atan2(dx.y,dx.x)))
   if t.get('barrier')=='wall':
    t0.rect(0,0,1.32,l,.228,2.728,0)
    t0.rect(0,0,2.718,l,.374,.23,1)
   else:
    t0.rect(0,0,.29,l,.141,.543,14)
    count=ceil(l/3.75)
    for k in range(count):
     x1=l*(k/count-.5)
     t0.rect(x1,0,1.154,.116,.117,2.312,14)
     if s.high:
      w=l/count
      t0.shaft((x1,0,.526),(x1+w,0,2.091),.036,.041,55)
      t0.shaft((x1+w,0,.526),(x1,0,2.091),.036,.041,55)
    for z in [1.15,2.16]:t0.rect(0,0,z,l,.078,.091,14)
   s.batch(t0,'Boundary','OSM visible edges / RGV26',step=198)
def build(s):
 press(s);fire(s);extension(s)
 ringstand(s,1225344784,'ShipStand',6.16,9.84)
 ringstand(s,1265944520,'BoosterStand',7.49,14.28)
 ringstand(s,1289301782,'NoseCage',13.886,11.37,True)
 for i,g,t in areaquery('building'):
  x,y=centre(g)
  if not (-9470<x<-8720 and -5380<y<-4740) or i in (1225344783,1225344784,1265944520,1289301782,1263666921):continue
  if i==1263666922:
   b=Local((x,y));b.disc(0,0,5.67,2.854,11.34,9,16);b.hoop(0,0,11.435,2.916,.094,.393,15,16)
   s.boxhit('Stack',b,(5.74,5.74,11.43),(0,0,5.71),dist='Massey',shape=2)
   s.out(b,'Enclosure',MAS,dist='Massey')
  else:industrial_item(s,i,g,t,'Massey',MAS)
 for a,b in [((-9168,-5185),(-9139,-5185)),((-9141,-5115),(-9100,-5115)),((-9236,-5269),(-9236,-5223))]:
  steelrack(s,a,b,'Massey',MAS,3,3.51)
 edges(s)
 from westlife import props
 props(s)

