from scene import *
def build(s):
 assert abs(mid(pts4(1207227015)).max())<.2
 assert np.linalg.norm(mid(pts4(1486752423))-[0,-33.5])<4
 assert round(K*9,2)==31.5
 assert abs(basis(poly(1352374225))[3]+33)<1
 assert abs(basis(poly(1549519359))[3]-51.5)<1
 candidates={20322867:'Starfactory',1252887571:'Office',984432804:'Mega_1',1174313744:'Mega_2',1413320503:'Giga',1270592420:'Garden_S20',1487066435:'Garden_B12',732730820:'Starhopper',968227813:'Pad_1',1207227015:'Pad_2',561982687:'Starmart',1265276294:'Raptor_Nest',1174316205:'Inventory',1228332588:'Service',1193021635:'Payload',561986945:'Civic',1225344783:'Massey_stand',1265944520:'Massey_table'}
 for i,n in candidates.items():
  g=poly(i);c,w,d,a=basis(g);z=0 if i==1207227015 else A
  b=Local(c,a,z,kind='Study')
  b.rect(0,0,-.12,w,d,.24,2)
  h=dim(ttags(i))
  if h:
   for l in [-1,1]:
    for m in [-1,1]:
     b.rect(l*(w/2-.12),m*(d/2-.12),h/2,.22,.22,h,1)
   b.rect(0,0,h-.12,w,d,.24,1)
  s.out(b,n,f'OSM {i}',role='Datum')
 for i in [1352374225,1549519359]:
  c,w,d,a=basis(poly(i))
  g=Local(c,a,GROUND,kind='Study')
  g.rect(0,0,.2,w,d,.35,1)
  s.out(g,'Trench_'+str(i),f'OSM {i}')
 data={'projection':dict(origin=[lon0,lat0],metres_per_degree=[100110,110805],ground=GROUND,stud_scale=K),'footprints':[{'id':i,'name':n,'m':xyz(centre(poly(i))),'heightTag':dim(ttags(i)) or None} for i,n in candidates.items()]}
 (REVIEW/'site.json').write_text(json.dumps(data,indent=2))

