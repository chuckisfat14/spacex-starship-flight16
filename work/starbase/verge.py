"""Road shoulders, mapped street trees, public board silhouettes and marked crossing nodes."""
from scene import *
from shapely.ops import nearest_points
from branding import word,glyphs
from streets import width,selection
ROAD='OSM crossings / TX4 / COMMUNITY'
GREEN='OSM trees / HOMES / VERGE'
COAST='OSM scrub / TX4 / VERGE'
Q={0:1}
def lobe(g,c,rx,ry,h,rr,slots,n=6):
 a=rr.random()*tau
 if n>=6:
  # Irregular canopy with sloping shoulders and shaded undersides.
  lo=[];hi=[]
  for j in range(n):
   u=a+j*tau/n
   vx=cos(u)*rx;vy=sin(u)*ry
   lo.append(c+X*vx*rr.uniform(.72,1.13)+Y*vy*rr.uniform(.75,1.08)-Z*h*rr.uniform(.011,.233))
   hi.append(c+X*vx*rr.uniform(.41,.886)+Y*vy*rr.uniform(.42,.911)+Z*h*rr.uniform(.219,.421))
  a0=g.row(lo);a1=g.row(hi)
  top=g.add(c+Z*(h*.47)+X*rr.uniform(-.23,.23)*rx)
  bottom=g.add(c-Z*(h*.41)+Y*rr.uniform(-.31,.31)*ry)
  for j in range(n):
   k=(j+1)%n
   g.face([a0[j],a0[k],a1[k],a1[j]],slots[0],s=True)
   g.face((a1[j],a1[k],top),rr.choice(slots[:2]),s=True)
   g.face((a0[k],a0[j],bottom),slots[-1],s=True)
  return
 vertices=[V((c.x+cos(a+j*tau/n)*rx*rr.uniform(.72,1.19),c.y+sin(a+j*tau/n)*ry*rr.uniform(.74,1.15),c.z+rr.uniform(-.11,.11)*h)) for j in range(n)]
 ids=g.row(vertices)
 top=g.add(c+Z*(h*.63)+X*rr.uniform(-.4,.4)*rx)
 root=g.add(c-Z*(h*.54)+Y*rr.uniform(-.33,.33)*ry)
 for i,j in zip(ids,ids[1:]+ids[:1]):
  g.face((i,j,top),rr.choice(slots));g.face((j,i,root),slots[-1])
def broadleaf(s,p,idx,planted=True):
 rr=random.Random(int(idx))
 g=Local(p,rr.randint(-90,90),GROUND+.018)
 c=g.p()
 h=rr.uniform(4.1,7.43) if planted else rr.uniform(2.7,4.22)
 h*=1.15 if idx%7==0 else .93
 r=h*rr.uniform(.34,.464)
 crown=g.p(rr.uniform(-.43,.43),rr.uniform(-.37,.37),h*.72)
 a0=c.lerp(crown,.52)
 top=rr.choice([(5,5,47,44),(47,47,47,5),(44,5,44,44),(50,47,5,44)])
 if s.high:
  g.lathe((c+a0)*.5,[(.204,-(a0-c).length*.5-.078),(.147,-(a0-c).length*.3),(.106,(a0-c).length*.54)],7,37,False,a0-c)
  for j in range(5):
   angle=j*72+rr.uniform(-16,16)
   offset=axis(angle)*r*rr.uniform(.45,.69)
   loc=crown+offset+Z*rr.uniform(-h*.121,h*.052)
   g.rod(a0,loc,.083,37,5)
   lobe(g,loc,r*.611,r*.64,h*.409,rr,top,7)
   lobe(g,loc+offset*.332+Z*h*rr.uniform(.04,.127),r*.472,r*.38,h*.271,rr,top)
  lobe(g,crown+Z*h*.105,r*.77,r*.866,h*.47,rr,top,8)
  lobe(g,crown+Z*h*.188+g.x*r*.227,r*.48,r*.51,h*.247,rr,top,6)
 elif s.mid:
  g.rod(c,crown,.124,37,5)
  for j in range(3):lobe(g,crown+axis(j*120)*r*.407,r*.81,r*.861,h*.571,rr,top,6)
 else:return
 s.batch(g,'Broadleaf',GREEN,step=120)
def trees(s):
 if not s.mid:return
 count=0
 for i,p,t in nodes:
  if t.get('natural')!='tree' or not (-10900<p[0]<710 and -5250<p[1]<220):continue
  broadleaf(s,p,int(i))
  count+=1
 for i,p,t in ways:
  if t.get('natural')!='tree_row':continue
  l=LineString(p)
  for j,u in enumerate(np.arange(0,l.length,7.5)):
   q=l.interpolate(u)
   broadleaf(s,(q.x,q.y),int(i)+j)
   count+=1
 print('TREES',count,flush=True)
def wedge(g,p,x,y,tip,slot):
 # A slender four-faced tuft. A true closed solid avoids double-sided rendering.
 a,b,c,d=g.row([p-x-y,p+x-y,p+y,tip])
 g.face((a,c,b),slot);g.face((a,b,d),slot);g.face((c,a,d),slot);g.face((b,c,d),slot)
def clump(s,p,idx,h=1.,density=0):
 rr=random.Random(idx)
 g=Local(p,rr.randint(-180,180),GROUND-.039)
 c=g.p()
 if density==2:
  colors=rr.choice([(44,47,5,44),(5,47,47,44),(5,5,50,5),(45,47,47,5)])
  span=h*rr.uniform(1.11,1.58)
  for j in range(s.choose(3,2,1)):
   m=axis(j*111.1+idx)*span*.499
   lobe(g,c+m+Z*h*rr.uniform(.171,.443),span*.75,span*.599,h*rr.uniform(.78,1.222),rr,colors,6 if s.high and j==0 else 5)
 elif density==1:
  for j in range(s.choose(3,1,1)):
   m=axis(171*j+idx)*h*.64
   lobe(g,c+m+Z*h*.325,h*rr.uniform(.952,1.414),h*.762,h,rr,(47,5,50,45),5)
 else:
  # Yellow-green and weathered blade fans along the shoulder.
  for j in range(s.choose(5,3,1)):
   x=axis(137*j+idx);y=axis(137*j+idx+90);r=h*rr.uniform(.283,.853)
   root=c+x*r*.52
   wedge(g,root,x*r*.59,y*r*.19,root+x*r+Z*h*rr.uniform(.69,1.31),rr.choice((45,47,50,5,45)))
 s.batch(g,'Saltgrass' if not density else 'Thornbrush',COAST,step=144)
def scrub(s):
 if not s.mid:return
 rr=random.Random(276408)
 # Exclude built-up ground, ponds, parking and the two camera bases.
 avoid=[]
 for key in ('building','landuse','natural','amenity','leisure'):
  for i,g,t in areaquery(key):
   if key=='natural' and t[key] not in ('water','wetland'):continue
   if key=='amenity' and t[key]!='parking':continue
   if key=='landuse' and t[key] not in ('residential','industrial','construction','commercial','retail'):continue
   avoid.append(g.buffer(.56))
 urban=sh.STRtree(avoid)
 hw=[g.buffer(width(i,p,t)/2+.812,quad_segs=2) for i,p,t,g,l in selection(s)]
 roads=sh.STRtree(hw)
 count=0;tree=0
 def clear(x,y):
  if not (-10990<x<767 and -5420<y<298):return False
  p=Point(x,y)
  if len(urban.query(p,predicate='intersects')) or len(roads.query(p,predicate='intersects')):return False
  return True
 for i,p,t,g,l in selection(s):
  if l!='BocaChica' and i!=20779317:continue
  w=width(i,p,t)
  for sign in [-1,1]:
   d=rr.uniform(1.22,4.63)
   while d<g.length-.4:
    a=g.interpolate(d);b=g.interpolate(d+.38);ang=degrees(atan2(b.y-a.y,b.x-a.x))
    spacing=.92 if -3521<a.x<-2120 or -446<a.x<626 else 2.43
    d+=rr.uniform(.89,3.6)*spacing
    # Same root positions at both detail levels.
    pick=rr.randrange(2**28)
    q=vec((a.x,a.y))+axis(ang+90)*sign*(w*.5+rr.uniform(1.73,5.668)*spacing**.4)
    if (s.high or pick%3==1) and clear(q.x,q.y):
     clump(s,q,pick,random.Random(pick).uniform(.381,.845),int(pick%8==1))
     count+=1
    v=vec((a.x,a.y))+axis(ang+90)*sign*(w*.5+rr.uniform(5.4,27.1))
    if pick%5 in (0,2) and (s.high or pick%3!=1) and clear(v.x,v.y):
     clump(s,v,pick,1.075+pick%65/62,2);tree+=1
 # Denser vegetation clusters trace mapped brush polygons, trimmed to developed areas.
 limits=sh.box(-3640,-2110,-1880,170).union(sh.box(-360,-381,730,249)).union(sh.box(-9710,-5340,-8660,-4810))
 for i,g,t in areaquery('natural'):
  if t['natural'] not in ('scrub','wood'):continue
  work=g.intersection(limits)
  if work.area<10:continue
  if work.area<8035:count2=round(work.area/118)
  else:count2=min(230,round(work.area/297))
  for j in range(count2):
   x0,y0,x1,y1=work.bounds
   r=random.Random(int(i)+j)
   if not s.high and j%4:continue
   x=r.uniform(x0,x1);y=r.uniform(y0,y1)
   if not work.contains(Point(x,y)) or not clear(x,y):continue
   clump(s,(x,y),i+j,r.uniform(.8,2.55),2)
   tree+=1
 print('VERGE',count,tree,flush=True)
def streetlamp(s,b,x,y,height=7.41,two=False):
 b.disc(x,y,.25,.25,.53,1,8)
 b.disc(x,y,height*.5,.088,height,14,7)
 for k in ([-1,1] if two else [-1]):
  if s.high:b.line([(x,y,height-.7),(x,y+.035*k,height-.41),(x,y+.186*k,height-.191),(x,y+1.31*k,height)],.062,14,7)
  else:b.rect(x,y+.623*k,height,.101,1.36,.112,14)
  b.rect(x,y+1.49*k,height+.02,.439,.825,.152,15)
  b.rect(x,y+1.49*k,height-.072,.367,.738,.065,51)
def markers(s):
 if not s.mid:return
 ways_geo=[(LineString(p),width(i,p,t)) for i,(p,t) in seq.items() if t.get('highway') in ('residential','service','secondary','tertiary','unclassified')]
 roadidx=sh.STRtree([a[0] for a in ways_geo])
 count=0
 for i,p,t in nodes:
  if not (-10890<p[0]<740 and -5360<p[1]<275):continue
  kind=t.get('highway')
  if not (kind in ('street_lamp','turning_circle','crossing') or 'traffic_sign' in t):continue
  loc=Point(p)
  g,w=ways_geo[roadidx.nearest(loc)]
  pos=g.project(loc);p0=g.interpolate(max(0,pos-.21));p1=g.interpolate(pos+.21)
  ang=degrees(atan2(p1.y-p0.y,p1.x-p0.x))
  b=Local(p,ang,GROUND)
  if kind=='crossing':
   if t.get('crossing')=='unmarked' or loc.distance(g)>1.746:continue
   n=max(5,round((w-.24)/.782))
   for k in range(n):
    b.rect(0,(w-.38)*((k+.5)/n-.5),.108,1.925,.337,.027,23)
   if s.high:
    for sign in (-1,1):b.rect(1.045*sign,0,.108,.087,w-.375,.029,23)
   count+=1
  elif kind=='street_lamp':
   streetlamp(s,b,0,0,8.12,True)
  elif kind=='turning_circle':
   b.disc(0,0,-.022,w*.817,.148,3,20)
  elif t.get('traffic_sign')=='stop':
   b.disc(0,w*.5+.25,1.311,.053,2.644,14,7)
   b.wheel(b.p(0,w*.5+.254,2.328),.487,.053,b.x,8,23)
   b.wheel(b.p(0,w*.5+.254,2.328),.454,.064,b.x,8,61)
  s.batch(b,'RoadFurniture',ROAD,step=119)
 # Mapped short traffic barrier at the west end of the launch area.
 for i,p,t in ways:
  if t.get('barrier')!='jersey_barrier':continue
  line=LineString(p)
  for j in range(round(line.length/3.33)):
   a=line.interpolate((j+.5)*3.33);b=line.interpolate((j+.5)*3.33+.23)
   z=Local((a.x,a.y),degrees(atan2(b.y-a.y,b.x-a.x)),GROUND)
   z.rect(0,0,.254,3.308,.712,.431,1)
   z.rect(0,0,.62,3.308,.349,.457,0)
   z.rect(0,0,.838,.742,.399,.135,12)
   s.batch(z,'RoadBarriers',ROAD)
 print('CROSSINGS',count,flush=True)
def build(s):
 trees(s);markers(s);scrub(s)

