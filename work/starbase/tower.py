"""Inactive rebuild of the original tower. Fixed scenery, separate from the live flight apparatus."""
from apron import *
P1='OSM 968227813 / TOUCH / P1'
TR='OSM 1549519359 / P1'
P1C=(333.29,-101.934)
L1=(365.375,-101.933)
def oldtower(s):
 h=dim(ttags(968227813));axis1=55.36
 b=Local(P1C,axis1,0)
 b.rect(0,0,2.765,14.132,13.784,5.55,0,bevel=.316)
 b.rect(0,0,5.353,14.83,14.625,.777,14)
 s.boxhit('OldFooting',b,(13.89,13.5,5.77),(0,0,2.878),dist='PadOne')
 for x in (-5.682,5.682):
  for y in (-5.633,5.633):
   b.rect(x,y,71.931,1.29,1.43,134.15,55)
   s.boxhit('TowerLeg',b,(1.33,1.455,134.18),(x,y,71.931),dist='PadOne')
   if s.mid:
    for m in np.linspace(7.17,136.662,12):
     b.rect(x,y,m,1.419,1.563,.225,14)
     if s.high:
      for j in [-1,1]:b.rect(x+.381*j,y+.742*np.sign(y),m,.17,.13,1.107,16)
 # Rear service spine, lift cage and landings visibly behind the open faces.
 b.rect(-3.812,1.18,65.64,2.535,3.265,121.67,15)
 for j in range(4):
  b.disc(-2+j*1.23,3.92,70.184,.417,128.042,16 if j%2 else 14,8)
 s.out(b,'Tower1_Spine',P1,dist='PadOne')
 levels=np.linspace(5.75,137.12,22)
 for idx in range(4):
  v=Local(P1C,axis1+idx*90,0)
  for j,(z0,z1) in enumerate(zip(levels,levels[1:])):
   v.rect(0,-5.646,z0,11.136,.607,.594,14)
   for sign in [-1,1]:
    v.shaft((sign*5.416,-5.646,z1),(0,-5.646,z0),.51,.57,55,v.y)
    if s.high:
     v.rect(sign*5.178,-5.646,z1-.135,.679,.68,.981,14)
     v.rect(sign*.425,-5.647,z0+.219,.68,.692,.867,14)
   if s.mid and j%2==0:
    v.rect(0,-4.521,z0,9.86,1.45,.174,31)
    if s.high:
     guard(v,(-4.774,-4.01,z0+.1),(4.774,-4.01,z0+.1),1.031,2.11,55,.042)
     v.rect(0,-5.413,z0+.17,9.361,.107,.092,14)
   if s.high and idx==1:
    x0=-4.258 if j%2 else 4.258
    v.shaft((x0,-3.216,z0),(-x0,-3.216,z1),1.206,.238,31,v.y)
    v.shaft((x0,-2.603,z0+.941),(-x0,-2.603,z1+.941),.073,.073,14)
  v.rect(0,-5.646,137.14,11.87,.63,.793,14)
  s.out(v,'Tower1_Lattice',P1,dist='PadOne')
 b=Local(P1C,axis1,0)
 for z in [137.54,142.68]:b.rect(0,0,z,15.04,15.044,.648,15)
 for j in [-1,1]:
  b.rect(j*7.039,0,140.105,.614,14.146,4.58,14)
  b.rect(0,j*6.941,140.105,13.987,.525,4.634,10)
  if s.mid:
   b.rect(0,j*7.224,140.131,13.976,.156,3.857,30)
   if s.high:
    for k in range(-6,7):b.rect(k*1.068,j*7.39,140.16,.117,.257,4.448,55)
    for y in (-6.932,6.932):guard(b,(-7.13,y,143.01),(7.13,y,143.01),1.05,2.15,14,.061)
 for i in range(0,4):
  b.rect((i-1.5)*3.32,0,143.055,.183,14.45,.14,55)
 s.out(b,'Tower1_ProtectedRoof',P1,origin=(P1C[0],P1C[1],137.122),dist='PadOne')
def scaffold(s):
 b=Local(P1C,9.975,0);h=46.6
 for j in [-1,1]:
  b.rect(5.98,j*5.68,h-6.261,.428,1.46,17.236,15)
  for z in [h,h-12.011]:
   lattice(b,(6.14,j*6.355,z),(-2.864,j*6.355,z),1.427,.785,15,rails=s.high)
  b.shaft((6.14,j*6.355,h),(-2.864,j*6.355,h-12.01),.43,.35,15)
 b.rect(8.43,0,h,3.15,12.28,1.47,15)
 b.rect(8.43,0,h-12.316,2.78,12.384,1.784,15)
 b.rect(9.74,0,h-5.82,.973,11.32,14.27,15)
 for z in [h+1.44,h-10.487]:
  b.wheel(b.p(9.797,0,z),1.079,1.788,b.y,12,14)
 s.out(b,'Tower1_Carriage',P1,origin=b.p(8.45,0,h),dist='PadOne')
 for side in (-1,1):
  p=b.p(9.84,side*3.67,h)
  u=Local(p,9.975+side*28.78,h)
  lattice(u,(0,0,-3.637),(29.469,0,-3.637),2.314,4.55,15,s.high)
  for j in (-1,1):
   u.shaft((0,j*.681,-12.28),(10.23,j*.961,-3.68),.527,.668,15)
   u.shaft((0,j*.681,-12.28),(0,j*.682,.114),.536,.574,15)
   u.rect(14.79,j*1.034,1.094,29.82,.252,.357,14)
  if s.mid:
   u.disc(0,0,-5.427,.748,14.406,15,12)
   u.rect(17.837,0,1.205,22.734,1.832,.423,14)
   u.rect(17.837,0,1.493,22.734,1.332,.173,9)
  if side==1:
   # One arm is under scaffold in late November. Its refurbishment cage is represented, not rigged.
   for k in [-1,1]:
    for idx in range(15 if s.high else 8):
     x=(idx/float(14 if s.high else 7))*29.2
     u.rect(x,k*1.95,-.941,.104,.097,8.72,55)
     if s.high and idx<14:u.shaft((x,k*1.94,-5.058),(x+29.2/14,k*1.94,2.67),.074,.074,14)
    for t in [-5.33,-3.3,-1.19,1.033,3.19]:
     u.rect(14.525,k*1.948,t,29.93,.1,.079,55)
     if s.high:u.rect(14.526,k*1.53,t-.902,29.75,.769,.123,31)
  s.out(u,'Tower1_Arm'+('Scaffold' if side>0 else 'Truss'),P1,dist='PadOne',role='Fixed equipment')
def trench(s):
 b=Local(L1,51.52,0);d='PadOne'
 # Exposed walls and central supports. The launch table was absent in the latest dated view.
 for side in (-1,1):
  out=40.35 if side>0 else 26.87
  xlen=84.1
  b.rect(0,side*(out+9.2)/2,GROUND*.5,xlen,out-9.2,-GROUND,3)
  s.boxhit('TrenchBank',b,(xlen,out-9.2,-GROUND),(0,side*(out+9.2)/2,GROUND*.5),dist=d)
  b.rect(0,side*8.37,GROUND/2,84.41,1.712,-GROUND+.398,0)
  s.boxhit('TrenchEdge',b,(84.395,1.714,-GROUND+.39),(0,side*8.37,GROUND*.5),dist=d)
  face=[(-42.05,side*out,0),(42.05,side*out,0),(54.28,side*(out+11.844),GROUND+.064),(-54.28,side*(out+11.844),GROUND+.064)]
  b.prism([b.p(*p) for p in face],-Z*.41,43)
  slopehit(s,b,'WorkSlope',(0,side*out,0),(0,side*(out+11.844),GROUND+.064),84,.34,d)
  for sign in [-1,1]:
   # Release the two plume openings but close the earthwork behind both banks.
   x0=42.05*sign;x1=54.28*sign;v=9.201
   edge=[(x0,v*side,0),(x0,out*side,0),(x1,(out+11.844)*side,GROUND+.064),(x1,v*side,GROUND+.064)]
   b.prism([b.p(*q) for q in edge],-Z*.41,43)
   b.prism([b.p(x0,v*side,.04),b.p(x1,v*side,GROUND+.064),b.p(x0,v*side,GROUND+.064)],b.y*side*.58,0)
   slopehit(s,b,'EndBank',(x0,(v+out)*.5*side,0),(x1,(v+out)*.5*side,GROUND+.064),out-v,.388,d)
   if s.high:
    for j in range(ceil((out-v)/5.87)):
     f=(j+.5)/ceil((out-v)/5.87)
     b.shaft((x0,(v+f*(out-v))*side,.028),(x1,(v+f*(out+11.844-v))*side,GROUND+.103),.126,.242,1)
    b.shaft((x0,v*side,.196),(x1,v*side,GROUND+.262),.462,.64,0)
   p=(10.55*sign,side*8.217,1.72)
   b.rect(*p,3.497,3.121,5.061,0)
   b.rect(p[0],p[1],4.36,3.621,3.199,.417,14)
   s.boxhit('TableSupport',b,(3.677,3.213,4.59),(p[0],p[1],2.295),dist=d)
   if s.high:
    for k in range(-3,4):
     for m in (-1,1):b.disc(p[0]+k*.433,p[1]+m*1.347,4.663,.089,.222,14,6)
  if s.mid:
   for k in range(23):
    x=(k-11)*3.613
    b.rect(x,side*7.501,-6.03,3.517,.259,11.893,14)
    b.rect(x,side*7.362,-.784,3.516,.254,.79,55)
    if s.high:
     for z0 in (-9.5,-6.,-2.5):b.rect(x,side*7.342,z0,3.327,.139,.236,55)
   for m in [-1,1]:
    f=[(13*m,side*12.22,.041),(40.17*m,side*12.22,.041)]
    if s.high:guard(b,*f,slot=57)
    for k in range(9):
     x=m*(14.66+k*3.026)
     b.rect(x,side*12.696,.363,2.775,.588,.759,1)
     if s.high:b.rect(x,side*12.69,.78,1.117,.538,.119,56)
 b.rect(0,0,GROUND+.511,84.389,15.278,.671,0)
 s.boxhit('Basin',b,(84.389,15.278,.671),(0,0,GROUND+.511),dist=d)
 for side in [-1,1]:
  for k in range(9):
   b.rect(side*(1.7+k*4.644),0,GROUND+.921,4.483,14.85,.205,55 if k<6 else 14)
 if s.mid:
  for side in [-1,1]:
   for j in range(4):
    b.rect(14.449+j*1.425,side*18.23,.514,1.318,8.483,.985,14)
    b.rect(14.449+j*1.425,side*18.23,1.024,.871,8.672,.101,19)
 s.out(b,'NewTrench',TR,dist=d,role='Civil')
def crane(s,center,angle,dist,ref,z,length=60):
 b=Local(center,angle,z)
 for side in [-1,1]:
  y=side*3.521
  b.rect(0,y,1.006,13.641,1.938,1.74,15,bevel=.712,steps=2)
  if s.mid:
   for j in range(11):
    x=(j-5)*1.109
    b.wheel(b.p(x,y,1.009),.478,2.03,b.y,10,14)
    if s.high:b.wheel(b.p(x,y+1.045*side,1.009),.221,.143,b.y,8,15)
 b.rect(0,0,1.968,8.333,6.92,1.616,15)
 b.disc(0,0,3.107,3.43,.982,14,16)
 b.rect(-3.09,0,4.588,12.147,6.121,2.157,12)
 b.rect(.86,-3.82,4.496,3.057,2.164,2.702,57)
 b.rect(1.04,-3.98,5.064,2.978,2.236,1.193,27)
 for k in range(5):b.rect(-8.619,0,4.127+k*.587,2.877,7.3,.544,14)
 a=V((2.473,0,5.669));u=V((.652,0,.758)).normalized();v=u.cross(Y)
 e=a+u*length
 for side in [-1,1]:
  for offset in [-1,1]:
   d=Y*side*1.484+v*offset*1.176
   b.shaft(a+d,e+d,.211,.219,12)
  b.shaft((-6.26,side*1.138,5.64),(-12.231,side*1.182,24.267),.492,.543,14)
  b.tube((-12.231,side*1.182,24.267),e+Y*side*1.461+v*1.164,.071,15,6)
  b.tube(e+Y*side*.281,e+Y*side*.281-Z*15,.064,15,6)
 n=round(length/2.61)
 for k in range(n):
  p=a+u*length*k/n;q=p+u*length/n
  for r in range(4 if s.high else 2):
   x1=Y if r<=1 else v;x2=v if r<=1 else Y
   d1=(1 if r%2 else -1)*(1.484 if r<2 else 1.176);d2=(1 if k%2 else -1)*(1.176 if r<2 else 1.484)
   b.shaft(p+x1*d1+x2*d2,q+x1*d1-x2*d2,.108,.118,12)
 b.box(b.p(*e),(3.919,3.998,2.12),12)
 b.box(b.p(*(e-Z*15)),(.746,1.125,1.581),15)
 s.boxhit('TrackedCrane',b,(14.612,8.763,5.61),(-1.63,0,2.805),dist)
 s.out(b,'CrawlerCrane',ref,dist=dist,role='Fixed equipment')
def unit(s):
 for i in [1535684466,1540158942]:
  g=poly(i)
  b=lowrise(s,i,g,8,6.86,hero=True)
  c,w,d,a=basis(g)
  if s.mid:
   for j in range(4):
    x=(j-1.5)*w*.178
    b.rect(x,0,7.872,w*.155,d*.476,2.118,30)
    b.disc(x,0,9.164,min(w*.061,2.28),.487,14,12)
    b.disc(x,0,9.437,min(w*.057,2.02),.092,31,12)
  s.out(b,'ProcessingHall','ASU / OSM '+str(i),dist='Dunes')
def build(s):
 oldtower(s);scaffold(s);trench(s);unit(s)
 crane(s,(411.87,-161.715),129.17,'PadOne',TR,A,63.54)
 from launchlife import rebuild
 rebuild(s)

