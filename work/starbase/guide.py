"""Assemble the local, keyboard-accessible city photo index and scale locator."""
from pathlib import Path
import json, re, html, struct, ast, math
from collections import defaultdict
base=Path(__file__).resolve().parent
out=base.parents[1]/'outputs/Starbase'
v=out/'Views'
plan=json.loads((out/'Inspection/MapGeometry.json').read_text(encoding='utf8'))['layers']
# view, district group, title, focus location, width in metres, description, evidence
rows=[
(1,'Production','Production campus',-2933,-1118,1340,'Look from the Sanchez yard across the two Mega Bays and the wider Gigabay. The low white roof links the halls to Starfactory. The village continues toward the upper left.','GIGA · TOUR · RGV26'),
(17,'Production','Starfactory',-2835,-1049,790,'The floor plate follows the mapped outline. Repeating roof monitors, service doors and glazing give the long façade its scale. The public map supplies a height of 16.3 m.','HQ · RGV26 · TOUR'),
(2,'Production','Main entrance',-2596,-907,270,'The white X marks the entrance canopy. The glass reflects the surrounding bays. The nearby clock is tied to the simulated launch during Roblox playback.','HQ · CLOCK'),
(19,'Production','Office frontage',-2640,-931,352,'The roadside office wing uses independent sign lettering and a dark curtain wall. The base atlas gives the glazing a different finish from the steel cladding.','HQ · BUILD'),
(3,'Production','Gigabay',-2943,-1260,375,'The 116 m hall has two folded fabric doors on the mapped transfer lanes. It occupies the former High Bay area. Its exterior represents the late 2026 build.','GIGA · DOORS'),
(4,'Production','Mega Bays',-3045,-1135,430,'Both narrow stacking halls rise about 100 m. Roof units and service entrances identify their rear walls. The larger mass behind them is Gigabay.','GIGA · RGV26'),
(21,'Production','Sanchez yard',-3115,-1282,588,'The storage ring stands, tank rows and open work surfaces use the mapped yard as a guide. Mobile equipment is representative.','BUILD · OLM'),
(27,'Production','Mars mural',-3005,-1318,320,'Open parking levels meet a simplified mural made of layered geometry. Its landscape, rocket silhouettes and colours refer to the garage artwork reported in 2024.','MARS · RGV26'),
(5,'Production','Rocket Garden',-3224,-1245,238,'These reduced display models represent Booster 12 and Ship 20. The service yard and the Flight 16 launch hardware remain separate.','GARDEN · HIST'),
(6,'Production','Starbase sign',-3124,-1550,220,'The wordmark faces the state road beside the Sanchez site. Individual letter faces, wheel stops, the parking canopy and streetlights give the frontage scale.','SIGN · TX4'),
(18,'Village','Village approach',-2305,-485,750,'The street grid runs north from State Highway 4, past civic buildings, parking areas and rows of homes. Low coastal flats lie beyond.','COMMUNITY · HOMES'),
(8,'Village','LBJ Boulevard',-2240,-509,258,'The modeled entrance uses two palm planters, roadside signs and the first marked crossing. Landscaping and furniture represent the streetscape as a group.','COMMUNITY · HOMES'),
(7,'Village','Civic core',-2302,-428,270,'Starmart fronts a marked parking aisle near the recreation area. The current civic footprint remains in place while a separate city hall project is pending.','HALL · COMMUNITY'),
(23,'Village','Residential streets',-2604,-637,569,'The housing blocks follow public footprints. Roof shapes, colours, window rhythms and parked vehicles vary by type. The scenery excludes personal identifiers and interiors.','HOMES · VERGE'),
(9,'Village','Residential blocks',-2636,-550,375,'Gabled homes stand alongside simple service buildings and footpaths. A small group of roofs uses darker solar panels.','HOMES · VERGE'),
(10,'Village','Trailer court',-2595,-790,221,'Rounded aluminum trailers sit in angled rows and small courts. Their shells, wheels, stairs and roof fittings are distinct mesh elements.','HOMES'),
(11,'West','Rio West',-5490,-3775,598,'The western housing area has low apartment blocks, detached homes and shared recreation space. Future development announced for the wider area remains outside the model.','RIO · HOMES'),
(15,'West','Massey’s test grounds',-9193,-5174,681,'The highway spur reaches the test yard among the tidal flats. Tank rows and test stands remain visible. Hardware brought here after Flight 16 is omitted.','MAS · MAS26'),
(16,'West','Compression stand',-9161,-5069,212,'The rig’s open frame, broad collars and elevated platform identify this stop from the yard. The dimensions above its mapped footprint are visual estimates.','MAS · MAS26'),
(12,'Launch','Starhopper',70,169,190,'Three splayed legs support the historical test vehicle at its later roadside position. Its shell is 17.9 m above the lot at the crown, with small fittings above it.','HOPPER'),
(13,'Launch','Tank farm',287,1,487,'White horizontal vessels sit behind the roadside wall. The material and shape of the pipe racks are visible exterior details. The pipe runs have no simulated service function.','P2 · WORKS'),
(29,'Launch','Launch road',284,8,592,'The road passes repeated vessel banks and a shield wall. The older tower rises behind the farm. Use the combined launch scene to see the adjacent active pad and rocket.','TX4 · P1 · P2'),
(14,'Launch','Pad 1 reconstruction',365,-102,482,'The older tower overlooks the new trench and exposed supports. In the December references the replacement launch table was still at Sanchez. Pad 2 hosts Flight 16.','P1 · OLM · TOUCH')]
def path(ring,x,y,k):
 return 'M'+' '.join('%g,%g'%(round(280+(p[0]-x)*k,1),round(137-(p[1]-y)*k,1)) for p in ring)
def drawing(x,y,w):
 # Keep these map views self-contained. The selected scale is invariant when CSS scales the entire viewport.
 k=560/w
 def visible(r):
  u,q=zip(*r)
  return max(u)>=x-w*.51 and min(u)<=x+w*.51 and max(q)>=y-w*.251 and min(q)<=y+w*.251
 def paths(key):
  if key in ('highway','street','path'):
   return ''.join(path(g,x,y,k) for g in plan[key] if visible(g))
  return ''.join(''.join(path(r,x,y,k)+'Z' for r in g) for g in plan[key] if visible(g[0]))
 out=[]
 for key in ('parcel','park','parking','path','street','highway','building'):
  s=paths(key)
  if s:out.append('<path class="'+key+'" d="'+s+'"/>')
 tick=max(t for t in [10,20,25,50,75,100,125,150,200] if k*t<119)
 out.append('<path class="measure" d="M25 233v7h%.2fv-7"/><text x="24" y="221">%d m</text>'%(tick*k,tick))
 return ''.join(out)
views=[]
for i,group,title,x,y,w,body,ref in rows:
 files=list(v.glob(f'{i:02}_*.png'))
 assert len(files)==1,(i,files)
 with files[0].open('rb') as f:
  assert struct.unpack('>II',f.read(24)[16:])==(2160,1350)
 views.append(dict(id=f'{i:02}',group=group,title=title,x=x,y=y,w=w,body=body,ref=ref,file='Views/'+files[0].name,map=drawing(x,y,w)))
index=(base/'guide-template.html').read_text(encoding='utf8')
index=index.replace('@DATA@',json.dumps(views,ensure_ascii=False,separators=(',',':')))
(out/'Explore.html').write_text(index,encoding='utf8')
print('INDEX',len(rows),len(index),len(set(v['file'] for v in views)))

