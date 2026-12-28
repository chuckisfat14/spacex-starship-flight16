from architect import *
VILLAGE='OSM housing / HOMES / COMMUNITY'
def residential(i,g,t):
 c,w,d,a=basis(g);x,y=c
 if t['building'] in ('house','static_caravan','detached'):return True
 if not -2910<x<-2080 or not -846<y<0:return False
 if (1164326768<=i<=1164326784) or (1225346974<=i<=1225346990) or (1342586897<=i<=1342586906):return True
 return i in (1164326785,1225344799,1225346954,1247896666,1252202336,1254512825,1343347728,1227932651)
def yard(s,i,g):
 fc,span,theta=front(g)
 if span<3.2:return
 b=Local(fc,theta)
 c=b.p();r=LineString([c[:2],b.p(0,-28)[:2]]).intersection(roads)
 if r.is_empty:return
 dq=r.distance(Point(c[:2]))-2.57
 if dq<1.7 or dq>23.95:return
 # Reject connections across a neighboring footprint.
 test=LineString([b.p(0,-1.43)[:2],b.p(0,-dq)[:2]])
 if any(not resids[n].equals(g) and resids[n].intersects(test) for n in housing.query(test)):return
 wide=span>8.1 and i%3
 shift=(2.56 if i%2 else -2.56) if wide else 0
 if wide:
  test=LineString([b.p(shift,-.68)[:2],b.p(shift,-dq)[:2]])
  if any(not resids[n].equals(g) and resids[n].intersects(test.buffer(1.65)) for n in housing.query(test)):return
  b.rect(shift,-dq*.5,-.066,3.62,dq,.13,1)
  b.rect(shift*.44,-1.725,-.052,abs(shift)+.48,.96,.11,1)
  if s.high and dq>7.03 and i%4:
   v=Local(b.p(shift,-4.05),theta-90)
   car(s,v,0,0,(17,14,17,13,15,58,32)[i%7])
   b.absorb(v)
 else:b.rect(0,-dq*.5,-.05,1.378,dq,.094,1)
 if s.high:
  side=-1 if shift>0 else 1
  b.rect(side*1.546,-1.16,.268,.46,1.91,.511,37)
  for j in range(3):
   b.disc(side*1.545,-.52-j*.507,.647,.277,.349,44 if j!=1 else 47,6)
  if dq>5 and span>7:
   palm(s,b,side*2.17,-dq*.61,5.8+(i*7%45)/14,1.28 if i%3 else 1.16)
 s.batch(b,'Porch_links',VILLAGE)
roads=sh.union_all([LineString(p) for i,(p,t) in seq.items() if t.get('highway') in ('residential','service')])
resids=[g for i,g,t in areaquery('building') if residential(i,g,t)]
housing=sh.STRtree(resids)
def build(s):
 households=Counter()
 for i,g,t in areaquery('building'):
  if not residential(i,g,t):continue
  c,w,d,a=basis(g);x,y=c
  if d<5.71:
   stream=(w<9.47 and d<3.65 and x>-3800)
   label='Airstream' if stream else 'Modular'
   b=trailer(s,i,g,stream)
  else:
   modern=i%9==2
   wall=(32,33,32,32,34,36,32,34)[i%8]
   roof=(41,40,41,41,11,40,41,39)[i%8]
   label='Courtyard' if modern else 'Gable'
   b=housepart(s,i,g,VILLAGE,wall,roof,3.38 if not modern else 3.54,modern=modern)
  households[label]+=1
  dist=district(*c)
  if x>-2900 and y>-855 and dist=='Works':dist='Village'
  if s.high:s.out(b,label,VILLAGE,dist=dist,role='Housing')
  else:s.batch(b,label,VILLAGE,dist=dist,step=146)
  if d>7 and s.mid:yard(s,i,g)
  if d>7 and s.mid and i%5 in (0,1):
   fc,span,theta=front(g)
   if span<6:continue
   v=Local(fc,theta)
   px=-min(span*.351,4.7);py=-1.63
   if Point(v.p(px,py)[:2]).distance(STREET)>3.28:
    palm(s,v,px,py,4.5+(i*7%45)/11,.8 if i%2 else .95)
    s.batch(v,'Palms',VILLAGE,dist=dist)
 from streetlife import home_plot
 home_plot(s)
 print('RESIDENTIAL',dict(households),flush=True)

