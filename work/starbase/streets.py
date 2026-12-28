"""Connected street corridors, works surfaces, forks, shoulders and pavement."""
from scene import *
from shapely import box
R='OSM roads / TX4 / RGV'
EDGE=box(-10990,-5680,820,330)
FOCUS=box(-11000,-4430,745,270).union(box(-9470,-5380,-8730,-4540))
def eachpiece(g):
 if g.geom_type in ('LineString','Polygon'):return [g] if not g.is_empty else []
 if hasattr(g,'geoms'):return [q for a in g.geoms for q in eachpiece(a)]
 return []
def cover(s,name,shapes,z,slot,thickness=.18,split=236,e=.074,ref=R):
 if not shapes:return
 stitched=sh.union_all(shapes,grid_size=.009).intersection(EDGE)
 parts=defaultdict(list)
 for shape in polygons(stitched):
  x0,y0,x1,y1=shape.bounds
  for x in range(floor(x0/split),1+floor(x1/split)):
   for y in range(floor(y0/split),1+floor(y1/split)):
    p=shape.intersection(box(x*split,y*split,(x+1)*split,(y+1)*split))
    parts[x,y].extend([k for k in polygons(p) if k.area>.05])
 for key,gs in parts.items():
  b=Draw()
  for g in gs:
   if g.area<(.25 if s.mid else 6):continue
   # prevent single-precision slivers in the distant outlying districts
   g=sh.set_precision(g.simplify(e),.026 if abs(g.bounds[0])>4000 else .01)
   if g.area<.02:continue
   b.extrude(g,GROUND+z-thickness,thickness,slot,simplify=.025)
  if b.ntri:s.out(b,name,ref,role='Street' if name in ('BocaChica','Local','Outer') else 'Surface')
def width(i,p,t):
 k=t['highway']
 v={'secondary':11.5,'tertiary':11.5,'service':5.4,'residential':6.8,'unclassified':7.8,'footway':1.75,'path':1.5,'pedestrian':2.2,'track':4.25,'construction':5.0}[k]
 if (i in [1384805738,1230331495]):v=8.6
 if k=='service' and t.get('service') in ('parking_aisle','driveway'):v=3.7
 if k=='residential' and -2620<mid(p)[0]<-2480:v=4.6
 if i in [20779317]:v=9
 if i in (460952430,460952426,460955672,1309488126):v=4.85
 return v
def selection(s):
 for i,(p,t) in seq.items():
  k=t.get('highway')
  if not k:continue
  if (k=='track' and not FOCUS.contains(Point(mid(p)))) or i in [1491605065,1491605066,1504197191]:continue
  r=LineString(p)
  if r.length<.35:continue
  q='BocaChica' if k in ('secondary','tertiary') or i==1230331495 else 'Outer' if k in ('unclassified','residential') else 'Path' if k in ('footway','path','pedestrian') else 'Dirt' if k in ('track','construction') or t.get('surface') in ('dirt','unpaved','sand') else 'Local'
  if q=='Path' and not s.mid:continue
  if q=='Dirt' and not s.mid and k=='track':continue
  for g in eachpiece(r.intersection(EDGE)):
   if g.length>1 and g.geom_type=='LineString':yield i,p,t,g,q
def solve(s):
 q=defaultdict(list)
 for i,p,t,g,layer in selection(s):
  w=width(i,p,t)
  if g.is_ring and layer in ('Path','Local') and t.get('area')=='yes':
   q[layer].append(Polygon(g));continue
  q[layer].append(g.buffer(w*.5,quad_segs=s.choose(4,3,2),join_style=2,mitre_limit=1.5))
  if layer=='BocaChica' or i==20779317:
   q['Shoulder'].append(g.buffer(w*.5+1.15,quad_segs=2,join_style=2,mitre_limit=1.5))
   if i==1384805738 or not s.mid:continue
   for k in (-1,1):
    edge=g.offset_curve(k*(w*.5-.8),quad_segs=2,join_style=2)
    q['White'].append(edge.buffer(.087,cap_style=2,join_style=2))
    cen=g.offset_curve(k*.14,quad_segs=2,join_style=2)
    q['Yellow'].append(cen.buffer(.068,cap_style=2,join_style=2))
  if layer=='Outer' and s.high and -3000<mid(p)[0]<-2150:
   q['VillageKerb'].append(g.buffer(w*.5+.2,quad_segs=4,join_style=2).difference(g.buffer(w*.5,quad_segs=4,join_style=2)))
 return q
def build(s):
 srf=defaultdict(list)
 for i,g,t in areaquery('landuse'):
  if i in (1411625104,1498624693,1494068343):continue
  k=t['landuse']
  if k=='industrial':srf['Aprons'].append(g)
  if k=='construction':srf['Fill'].append(g)
  if k in ('residential','grass','recreation_ground','village_green'):srf['Garden'].append(g)
 for i,g,t in areaquery('leisure'):
  if t.get('leisure')=='park':srf['Garden'].append(g)
 for i,g,t in areaquery('amenity'):
  if t.get('amenity')=='parking' and i!=1498624693:srf['Parking'].append(g)
 for i,g,t in areaquery('building'):
  x,y=centre(g)
  if -2940<x<-2150 and -835<y<-250 and t.get('building') in ('house','detached','static_caravan','yes'):
   srf['Lawn'].append(g.convex_hull.buffer(1.85 if t.get('building')!='static_caravan' else .75,join_style=2))
 # hide fills beneath later, authoritative urban footprints
 for k,z,slot in [('Fill',.007,4),('Garden',.014,45),('Lawn',.024,50),('Aprons',.032,0),('Parking',.04,48)]:
  if k=='Lawn' and not s.mid:continue
  cover(s,k,srf[k],z,slot,split=(48 if k=='Aprons' else 160) if k in ('Aprons','Parking') else 202,e=s.choose(.11,.19,.51))
 q=solve(s)
 # Retain asphalt through each junction and stop the sidewalks at the carriageway.
 if q['Path']:
  curb=sh.union_all([*q['Outer'],*q['Local'],*q['BocaChica']],grid_size=.01)
  q['Path']=[g.difference(curb) for g in q['Path']]
 for k,z,slot in [('Shoulder',.048,46),('Dirt',.055,43),('Local',.062,3),('Outer',.069,48),('Path',.077,1),('BocaChica',.085,2),('White',.097,23),('Yellow',.097,12),('VillageKerb',.11,1)]:
  if k=='VillageKerb' and q[k]:
   cuts=sh.union_all([*q['Local'],*q['BocaChica'],*q['Outer'],*q['Path']],grid_size=.012)
   q[k]=[g.difference(cuts) for g in q[k]]
  cover(s,k,q[k],z,slot,e=.01 if k in ('White','Yellow','VillageKerb') else s.choose(.08,.12,.32))
 if s.mid:
  for i,p,t,g,k in selection(s):
   if k=='BocaChica' or i==20779317:
    for a,b in zip(list(g.coords),list(g.coords)[1:]):
     p,q=vec(a),vec(b);h=(q-p).length
     if h<5:continue
     count=int(ceil(h/370));ang=degrees(atan2((q-p).y,(q-p).x))
     for j in range(count):
      c=p+(q-p)*((.5+j)/count)
      s.hit('Road',(c.x,c.y,GROUND-.08),(h/count,width(i,np.array([a,b]),t)-.35,.244),ang)
  # Advance markers along the coastal highway and island bollards at the roundabout.
  if s.high:
   for i,p,t,g,k in selection(s):
    if k!='BocaChica' or g.length<140:continue
    w=width(i,p,t)
    for k in range(36,int(g.length)-15,78):
     c=g.interpolate(k);f=g.interpolate(k+1)
     ang=degrees(atan2(f.y-c.y,f.x-c.x))
     b=Local((c.x,c.y),ang,GROUND)
     for side in (-1,1):
      yy=(w/2+.76)*side
      b.rect(0,yy,.54,.065,.112,1.06,23)
      b.rect(0,yy,.95,.073,.118,.156,13)
      b.rect(0,yy,.97,.079,.077,.076,51)
     s.batch(b,'Delineators',R)
   # No private addresses or route directions are encoded in the scene.
   for i,p,t in ways:
    if i=='1384805738':
     c=centre(Polygon(p));b=Local(c,0,GROUND)
     b.disc(0,0,.11,8.76,.21,1,38);b.disc(0,0,.24,7.98,.15,46,38)
     b.hoop(0,0,.29,8.14,.19,.34,1,38)
     s.out(b,'Roundabout',R,dist='Dunes')
 import verge
 verge.build(s)

