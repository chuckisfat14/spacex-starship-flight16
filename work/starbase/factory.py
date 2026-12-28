from architect import *
from branding import word,emblem,sx,flag
REF='OSM 20322867 / TOUR / RGV26'
OFFICE='OSM 1252887571 / TOUR / HQ'
def parapets(s,shape,h):
 for c,l,a in wallset(shape,eps=.28):
  if l<1.85:continue
  b=Local(c,a)
  b.rect(0,-.04,h-.24,l,.348,.536,15)
  if s.mid:
   b.rect(0,-.115,h+.039,l,.44,.123,55)
   b.rect(0,-.103,.39,l,.276,.73,1)
   if s.high:
    n=max(1,round(l/13))
    for j in range(n):
     x=((j+.5)/n-.5)*l
     b.rect(x,-.1,h*.5,.171,.172,h,14)
     b.rect(x,-.23,h-.92,.364,.49,.36,14)
  s.batch(b,'Factory_Parapets',REF,dist='Works')
def office(s):
 g=poly(1252887571);c,w,d,a=basis(g);b=Local(c,a)
 h=dim(ttags(1252887571))
 b.extrude(g,A-.127,h+.127,11,26,simplify=.148)
 b.extrude(g.buffer(.212,join_style=2),A+h-.269,.301,8,15,simplify=.148)
 s.out(b,'Starbase_Offices',OFFICE,dist='Works')
 # A pair of conservative volumes leave the angular glass frontage clear.
 for j,(fc,l,ang) in enumerate(wallset(g)):
  if -52<ang<-37:continue
  v=Local(fc,ang)
  v.rect(0,-.144,.274,l,.327,.58,1)
  if l>9:s.boxhit('GlassWall',v,(l,.992,h),(0,.4,h*.5),dist='Works')
  for k in range(4):
   v.rect(0,-.205,k*4.062+.422,l,.475,.493,54)
   if s.mid:v.rect(0,-.251,k*4.062+.128,l,.582,.135,16)
   if s.high:v.rect(0,-.337,k*4.062+2.88,l,.197,.069,48)
  if s.mid:
   count=round(l/2.26)
   for k in range(count):
    x=(-.5+k/count)*l
    v.rect(x,-.153,h*.499,.105,.38,h,15)
    if s.high and k%5==0:v.rect(x,-.23,h*.503,.132,.54,h,55)
  s.out(v,'Office_CurtainWall',OFFICE,dist='Works',role='Facade')
  if 48<ang<64:
   q=Local(fc,ang)
   word(q,'SPACEX',0,-.485,10.7,32.4,3.164,.157,17)
   s.out(q,'Roadside_Logotype',OFFICE,dist='Works')
  if 108<ang<125:
   q=Local(fc,ang)
   emblem(q,sx(),0,-.517,6.95,13.91,7.83,.27,17)
   if s.mid:
    # Angular opening under a continuous arch. Separate fins and door reveals.
    q.rect(0,-.486,2.689,11.29,.878,5.18,54)
    for j in range(6):
     x=(j-2.5)*1.568
     q.rect(x,-.962,1.857,1.466,.127,3.63,38)
     if s.high:q.rect(x+.557,-1.08,1.35,.058,.13,1.15,16)
    q.rect(0,-.912,3.772,9.58,.367,.172,16)
    p=[]
    for j in range(23):
     t=j/22
     p.append((5.91*cos(t*pi),3.77+1.56*sin(pi*t)))
    for u,v in zip(p,p[1:]):
     q.prism([q.p(x,-.52,z) for x,z in [u,v,(v[0],v[1]+.244),(u[0],u[1]+.244)]],-q.y*5.15,14)
    for side in (-1,1):
     q.rect(side*5.91,-3.04,1.997,.28,5.14,3.97,15)
     q.rect(side*5.918,-5.613,2.15,.51,.36,4.31,16)
    q.rect(0,-4.84,.105,15.83,9.88,.224,1)
    if s.high:
     for j in range(11):
      q.disc((j-5)*1.431,-8.923,.669,.109,1.08,14,10)
      q.disc((j-5)*1.431,-8.923,1.061,.112,.086,17,10)
     flag(s,q,-16.12,-10.4,21.8)
   s.out(q,'X_Entrance_Arch',OFFICE,dist='Works')
  if s.mid and 42<ang<125:
   for k in range(6):
    v=Local(fc,ang)
    p=(k-2.5)*l/6
    if abs(p)<7.17:continue
    if ang>100:
     py=-5.54
     if Point(v.p(p,py)[:2]).distance(STREET)<1.87:py=-2.94
    else:py=-3.1
    v.rect(p,py,.233,2.35,2.02,.48,1)
    v.rect(p,py,.49,2.02,1.86,.09,44)
    plht=8.6+sin(k*2.5)*1.5
    palm(s,v,p,py,plht,1.57,True)
    s.batch(v,'Entrance_Palms',OFFICE,dist='Works')
 if s.high:
  for j in range(5):
   v=Local((-2653,-922),-44)
   v.rect((j-2)*10,0,h+.496,7.71,3.43,.938,30)
   v.rect((j-2)*10,0,h+1.043,7.74,3.5,.164,16)
   for k in [-1,0,1]:v.disc((j-2)*10+2.5*k,0,h+1.151,1.05,.178,31,12)
   s.batch(v,'Office_Roof',OFFICE,dist='Works')
def countdown(s):
 fc=pts['14041219606'];b=Local(fc,55.6)
 b.rect(0,0,.162,9.45,1.42,.382,0)
 for side in (-1,1):
  b.rect(side*2.644,0,1.249,.253,.36,2.38,15)
  b.rect(side*2.644,0,.418,.575,.676,.198,14)
 b.rect(0,0,3.276,8.94,.559,2.89,54,bevel=.101)
 b.rect(0,-.27,3.276,8.63,.093,2.56,63)
 if s.high:
  for y in [-.265,.265]:
   for z in [1.846,4.706]:b.rect(0,y,z,8.926,.108,.116,15)
  for x in np.arange(-4.25,4.3,.91):b.rect(x,.326,3.28,.071,.118,2.79,15)
 s.boxhit('Clock',b,(8.9,.622,4.69),(0,0,2.346),dist='Works')
 s.out(b,'Countdown_Clock','OSM 14041219606 / CLOCK',dist='Works')
 (REVIEW/'clock.json').write_text(json.dumps(dict(c=xyz(b.p(0,-.367,3.276)),angle=b.ang,w=8.4,h=2.264)))
def linevents(s,i,fc,l,a,h,loading=False):
 n=max(1,int(round(l/16.58)))
 b=Local(fc,a)
 for j in range(n):
  x=((j+.5)/n-.5)*l;ww=l/n
  if loading:
   b.rect(x,-.092,6.56,min(ww*.861,13.8),.268,12.37,15)
   b.rect(x,-.267,6.647,min(ww*.84,13.4),.112,11.91,28)
   if s.mid:
    b.rect(x,-.409,12.82,ww*.893,.772,.816,14)
    if s.high:
     for u in [-1,1]:
      col=x+min(ww*.411,6.53)*u
      b.rect(col,-.37,6.363,.164,.221,12.63,55)
      b.disc(col,-1.12,.807,.107,1.61,12,8)
      b.rect(col,-.461,.96,.244,.38,1.928,12)
  else:
   b.rect(x,-.186,6.279,ww-.51,.226,9.57,24 if j%3 else 26)
   if s.mid:
    b.rect(x,-.292,1.32,ww-.47,.344,.37,14)
    b.rect(x,-.236,11.217,ww-.47,.532,.381,14)
    if s.high:
     for z in [4.65,7.802]:b.rect(x,-.327,z,ww-.49,.132,.085,15)
     for k in range(-3,4):
      b.rect(x+k*ww/7,-.319,6.26,.092,.144,9.66,15)
     b.rect(x,-.284,13.267,ww*.934,.277,1.23,10)
  if s.mid:
   b.rect(x-ww/2+.209,-.263,h*.5,.422,.38,h,10)
   if s.high:
    b.rect(x-ww/2+.211,-.604,14.69,.915,1.02,.274,14)
    b.rect(x-ww/2+.211,-.836,14.53,.658,.64,.1,51)
 s.out(b,'AssemblyDoors' if loading else 'Nose_Frontage',REF,dist='Works')
def factory(s):
 i=20322867;g=poly(i);h=dim(ttags(i));c,w,d,a=basis(g)
 b=Local(c,a)
 b.extrude(g,A-.098,h+.071,8,10,simplify=.17)
 b.extrude(g.buffer(.062,join_style=2),A+h-.174,.196,17,14,simplify=.29)
 s.out(b,'Starfactory',REF,dist='Works')
 parapets(s,g,h)
 for fc,l,theta in wallset(g,eps=.33):
  if l>8:
   v=Local(fc,theta)
   s.boxhit('Perimeter',v,(l,1.07,h),(0,.375,h/2),dist='Works')
  if 44<theta<59 and l>29:linevents(s,i,fc,l,theta,h)
  if -48<theta<-41 and 140<l<152:linevents(s,i,fc,l,theta,h,True)
  if l>61 and (theta<-129 or theta>130) and not (-2740<fc[0]<-2600):
   v=Local(fc,theta)
   v.rect(0,-.147,10.327,l-.46,.322,3.04,25)
   if s.mid:
    n=max(1,round(l/7.23))
    for j in range(n):
     x=((j+.5)/n-.5)*l
     v.rect(x,-.282,8.05,.355,.354,16.08,14)
     if j%3==0:v.rect(x+1.31,-.077,2.41,1.86,.171,4.773,28)
   s.out(v,'Factory_Court',REF,dist='Works',role='Facade')
 # Roof panels, seams and ventilator groups constrained to factory outline.
 if s.mid:
  safe=g.buffer(-4.2)
  for k in range(-12,13):
   for m in range(-8,9):
    u=Local(c,46.49)
    x,y=k*13.43,m*17.64
    if not safe.contains(Point(u.p(x,y)[:2])):continue
    if (m+k)%7==0 and k%3==0:
     u.rect(x,y,h+.37,6.21,3.04,.741,30)
     u.rect(x,y,h+.79,6.29,3.09,.129,8)
     for j in [-1,1]:u.disc(x+j*1.43,y,h+.906,1.11,.174,31,10)
    elif s.high:
     u.rect(x,y,h+.124,3.333,1.376,.225,9)
     u.rect(x,y,h+.28,3.012,1.109,.132,25)
    if s.high:
     a1=u.p(x+5.672,y-8.82);a2=u.p(x+5.672,y+8.82)
     if safe.contains(LineString([a1[:2],a2[:2]])):u.rect(x+5.672,y,h+.079,.147,17.642,.097,14)
    piece=Draw();piece.absorb(u)
    s.batch(piece,'Ventilators',REF,dist='Works',step=119)
 if not s.lod:
  # Convex volumes cover the interior while retaining the surveyed edges.
  for angle in [46.52]:
   q=Local(c,angle)
   for xx in np.arange(-147,150,28):
    line=LineString([q.p(xx,-200)[:2],q.p(xx,200)[:2]])
    fill=g.buffer(-14.2).intersection(line)
    pieces=[fill] if fill.geom_type=='LineString' else list(fill.geoms)
    for p in pieces:
     if p.is_empty or p.length<1:continue
     center=p.interpolate(.5,normalized=True)
     s.hit('Starfactory',(center.x,center.y,A+h/2),(27.99,p.length,h),angle,'Works')
def build(s):
 factory(s);office(s);countdown(s)
 from equipment import production
 production(s)
 for i,g,t in areaquery('building'):
  x,y=centre(g)
  if -3005<x<-2780 and -1040<y<-845 and i!=20322867:
   b=lowrise(s,i,g,9,h=3.52 if g.area>29 else 1.8,entrance=g.area>42)
   s.batch(b,'ServiceBlocks','OSM production / RGV26',dist='Works')

