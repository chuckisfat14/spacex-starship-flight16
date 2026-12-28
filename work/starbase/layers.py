from geo import *
import sys,re
sys.path.insert(0,str(base/('deps13' if sys.version_info.minor==13 else 'deps')))
import shapely as sh
from shapely import Polygon,LineString,Point, MultiLineString
seq={int(k):(p,t) for k,p,t in ways}
def pts4(i):return seq[i][0]
def t4(i):return seq[i][1]
def rejoin(keys):return sh.polygonize([LineString(pts4(i)) for i in keys])
def polygons(g):
 if g.is_empty:return []
 if g.geom_type=='Polygon':return [g]
 if not hasattr(g,'geoms'):return []
 return [p for u in g.geoms for p in polygons(u)]
def poly(i):
 if i in relations:return relations[i][0]
 return Polygon(pts4(i)).buffer(0)
relations={}
for r in root.findall('relation'):
 t=tags(r)
 if t.get('type')!='multipolygon':continue
 cats={k:[int(m.get('ref')) for m in r.findall('member') if m.get('role')==k and int(m.get('ref')) in seq] for k in ('outer','inner')}
 if not cats['outer']:continue
 outer=sh.union_all(polygons(rejoin(cats['outer'])))
 inner=sh.union_all(polygons(rejoin(cats['inner']))) if cats['inner'] else None
 final=outer.difference(inner) if inner else outer
 if final.area>1:relations[int(r.get('id'))]=final,t
def ttags(i):return relations[i][1] if i in relations else seq[i][1]
def areaquery(key):
 for i,(p,t) in seq.items():
  if key in t and len(p)>=4 and (p[0]==p[-1]).all():yield i,poly(i),t
 for i,(g,t) in relations.items():
  if key in t:yield i,g,t
def simple(g,e=.06):return sh.set_precision(g,.006).simplify(e)
def xy(g):return np.array(g.exterior.coords)[:-1]
def bounds(g):return np.array(g.bounds).reshape(2,2)
def centre(g):return np.array(g.centroid.coords[0])
def basis(g):
 c=xy(g.minimum_rotated_rectangle)
 e=np.roll(c,-1,axis=0)-c
 l=np.linalg.norm(e,axis=1)
 j=int(np.argmax(l))
 theta=(degrees(atan2(e[j,1],e[j,0]))+90)%180-90
 return c.mean(axis=0),l[j],l[(j+1)%4],theta
def nm(t,k='name'):return str(t.get(k,''))[:35]
def dim(t,d=0):
 m=re.search(r'^[0-9.]+',str(t.get('height','')))
 return float(m.group()) if m else d
def district(x,y):
 if x<-3800:
  if y<-4650 and x<-8500:return 'Massey'
  if x<-6900:return 'MilkyWay'
  if y<-3610 and -6100<x<-5200:return 'RioWest'
  return 'SH4West'
 if x<-2100 and y>-1850:
  if y>-.18*(x+2700)-790 and x>-2970:
   if x< -2540:return 'Residences'
   if x< -2430 or y<-665:return 'Village'
   return 'Civic'
  if x<-3070 and y<-1070:return 'Sanchez'
  if x<-2960:return 'Bays'
  if x<-2600 and y<-860:return 'Works'
  if x>-2575 and y>-825:return 'Village'
  return 'Works'
 if x<-350:return 'Causeway'
 if y>50 and x<140:return 'Approach'
 if y>-58 and x>=140:
  if x<461:return 'Farm'
  return 'Dunes'
 if x<135:return 'PadTwo'
 if x<519:return 'PadOne'
 return 'Dunes'
if __name__=='__main__':
 for i,(g,t) in relations.items():print(i,round(g.area),nm(t),t.get('building'),t.get('landuse'),g.geom_type,g.is_valid)

