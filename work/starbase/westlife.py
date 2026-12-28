"""Exterior visible fittings and yard activity at the western test site."""
from equipment import *
def collars(s,b):
 if not s.mid:return
 n=s.choose(36,18,10)
 for z,r,slot in [(2.371,6.927,55),(2.948,5.241,14),(19.845,6.682,14),(20.149,7.18,55)]:
  b.hoop(0,0,z,r,.512,.273,slot,n)
 for k in range(12):
  g=Local(b.c,b.ang+30*k)
  g.rect(5.994,0,2.387,2.319,1.347,.58,14)
  g.rect(6.249,0,19.491,1.477,1.633,.527,15)
  g.disc(6.141,0,15.398,.395,5.722,16,10 if s.high else 6)
  if s.high:
   for q in (-1,1):
    y=q*.466
    g.profile([(5.417,2.68),(6.899,2.68),(6.521,3.621),(5.991,3.621)],y-.055,y+.055,55)
    g.disc(6.815,y,2.694,.091,.266,16,7)
    g.rect(6.792,y,20.745,.981,.263,.918,14)
    g.disc(6.941,y,21.094,.114,.244,16,7)
   for z in [3.145,3.52,12.69,13.201,18.693]:
    g.disc(6.141,0,z,.452,.143,14,8)
   if k%3==0:
    g.disc(6.737,.251,10.219,.076,15.413,14,7)
    g.disc(6.728,-.148,10.191,.078,15.473,55,7)
    for h in (5.823,8.987,12.151,15.315):g.rect(6.513,0,h,.772,.838,.139,14)
  b.absorb(g)
def props(s):
 if not s.mid:return
 c=centre(poly(1225344783));b=Local(c,5)
 for k in range(19):
  a=360*k/19;d=9.347;u=Local(c,a)
  u.rect(d,0,.028,.21,2.648,.062,12)
  if k%3==1 or k%5==3:cone(s,u,d+.789,0)
  if s.high:u.rect(d+.235,0,.026,.071,2.603,.049,23)
  b.absorb(u)
 for q in [-1,1]:
  for i in range(5):
   x=10.515*q
   b.rect(x,-2.638-i*1.768,.444,.758,1.572,.887,1)
   b.rect(x,-2.638-i*1.768,.935,.485,1.263,.119,12)
  if s.high:
   for j in range(3):
    b.rect(q*(3.546+j*2.155),-11.961,.784,2.01,1.333,1.551,14)
    b.rect(q*(3.546+j*2.155),-11.186,.871,1.673,.268,1.227,30)
    b.rect(q*(3.546+j*2.155),-11.991,1.596,2.153,1.397,.122,16)
 s.batch(b,'PressApron',MAS,dist='Massey')
 # Work-day staging leaves all aisles and major equipment clear.
 crane_c=Point((-9248.22,-5277.12))
 qr=sh.STRtree([LineString(v).buffer(4.12) for v in [[(-9168,-5185),(-9139,-5185)],[(-9141,-5115),(-9100,-5115)],[(-9236,-5269),(-9236,-5223)]]])
 def invalid(x,y):
  return y<-5358 or ((x-c[0])**2+(y-c[1])**2)<21**2 or Point(x,y).distance(crane_c)<16 or len(qr.query(Point(x,y).buffer(6.501),predicate='intersects'))
 yard(s,2006,'Massey',[563895529],[
  ('Tanker',4,[0],invalid),('Stock',19,[0,1,3,2,4],invalid),('Skid',9,[0],invalid),('Lift',9,[0,1,2],invalid),
  ('Pickup',23,[0,1,2,3],invalid),('Lamp',13,[0],invalid)],-1.425,MAS)
 from tower import crane
 crane(s,(-9248.22,-5277.12),218.13,'Massey',MAS,A,48.31)
