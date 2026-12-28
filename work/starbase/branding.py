from scene import *
from shapely.affinity import affine_transform
glyphs={
 'S':[[(.77,.925),(.12,.925),(.07,.86),(.07,.579),(.14,.514),(.716,.514),(.776,.45),(.776,.136),(.72,.072),(.056,.072)]],
 'T':[[(.01,.925),(.83,.925)],[(.42,.89),(.42,.019)]],
 'A':[[(0,.025),(.427,.963),(.486,.963),(.924,.025)],[(.163,.313),(.738,.313)]],
 'R':[[(.079,.019),(.079,.925),(.689,.925),(.788,.824),(.788,.583),(.697,.49),(.086,.49)],[(.396,.486),(.788,.038)]],
 'B':[[(.078,.068),(.078,.925),(.663,.925),(.768,.831),(.768,.61),(.674,.514),(.081,.514)],[(.673,.514),(.787,.411),(.787,.17),(.679,.068),(.078,.068)]],
 'E':[[(.78,.923),(.068,.923),(.068,.072),(.78,.072)],[(.065,.515),(.633,.515)]],
 'P':[[(.078,.019),(.078,.925),(.683,.925),(.806,.818),(.806,.577),(.704,.481),(.078,.481)]],
 'C':[[(.778,.923),(.158,.923),(.076,.823),(.076,.172),(.166,.072),(.778,.072)]]
}
def glyph(letter):
 return sh.union_all([LineString(stroke).buffer(.076,cap_style=2,join_style=2,mitre_limit=1.8) for stroke in glyphs[letter]])
def sx():
 def swoop(t):return (1.68*t,.08+1.69*t-.593*t*t)
 a=[swoop(j/14) for j in range(15)]
 z=[(x,y-.09*(1-j/14)) for j,(x,y) in enumerate(a)]
 return sh.union_all([Polygon(a+z[-2::-1]),Polygon([(.04,.909),(.29,.909),(1.11,0),(.838,0)])]).buffer(.005)
def emblem(b,geom,x,y,z,width,height,thick,slot):
 u,v,w,h=geom.bounds
 p=affine_transform(geom,[width/(w-u),0,0,height/(h-v),x-(w+u)*.5*width/(w-u),z-v*height/(h-v)])
 a=Draw();a.extrude(p,-y,thick,slot,simplify=.008)
 a.v=[b.p(point.x,-point.z,point.y) for point in a.v]
 b.absorb(a)
def word(b,text,x,y,z,width,height,thick,slot):
 factor=1.16 if text=='STARBASE' else 1.03
 total=(len(text)-1)*factor+(.91 if text=='STARBASE' else 1.65)
 for i,l in enumerate(text):
  size=.855 if l!='X' else 1.65
  x1=x+((i*factor+size*.5)/total-.5)*width
  shape=glyph(l) if l!='X' else sx()
  emblem(b,shape,x1,y,z,size*width/total,height*(1 if l!='X' else 1.34),thick,slot)
def flag(s,b,x,y,h=20):
 # Modest wind-driven curvature in a fixed daylight pose.
 b.disc(x,y,h*.5,.091,h,16,12);b.disc(x,y,.45,.203,.90,16,12)
 if not s.mid:return
 length=h*.238
 def q(t,v):return b.p(x+t*length,y-.15+.26*sin(t*9.5-.2*v)-t*.55,h-.26-length*.526*v-.37*t+.087*sin(v*3+t*7))
 for j in range(13):
  for k in range(7):
   b.prism([q(k/7,j/13),q(k/7,(j+1)/13),q((k+1)/7,(j+1)/13),q((k+1)/7,j/13)],b.y*.034,18 if j<7 and k<3 else 61 if j%2==0 else 17)
 if s.high:
  for y0 in range(9):
   for x0 in range(6-y0%2):
    b.box(q((x0+.52+.5*(y0%2))/14,(y0+.5)*7/117),(.06,.145,.06),17)

