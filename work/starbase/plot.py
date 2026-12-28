from layers import *
from PIL import Image,ImageDraw,ImageFont
f=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',11)
fl=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',13)
def render(n,x0,x1,y0,y1,s=1):
 img=Image.new('RGB',(int((x1-x0)*s),int((y1-y0)*s)),'#f3efdc')
 d=ImageDraw.Draw(img)
 def p(x,y,*a):return int((x-x0)*s),int((y1-y)*s)
 def paint(g,fc,ec):
  for shell in polygons(g):
   d.polygon([p(*q) for q in shell.exterior.coords],fc,ec)
 def label(pt,tx,col='black',big=False):
  d.text(p(*pt),tx,col,font=fl if big else f,anchor='mm',stroke_width=1,stroke_fill='white')
 bounds=sh.box(x0,y0,x1,y1)
 for key in ['natural','landuse','amenity','leisure','man_made','water','barrier']:
  for i,g,t in areaquery(key):
   if not bounds.intersects(g) or 'building' in t:continue
   fill={'natural':'#cddcb6','landuse':'#cec4b6','amenity':'#c4c6cf','leisure':'#94a769','man_made':'#96acbf','water':'#a1b7cb','barrier':None}[key]
   if t[key]=='construction':fill='#ddc4af'
   paint(g,fill,'#928879')
 for i,(u,t) in seq.items():
  k=t.get('highway')
  if k:
   width={'secondary':12,'tertiary':12,'residential':6.5,'service':6,'footway':1.9,'track':3}.get(k,7)
   d.line([p(*a) for a in u],{'secondary':'#385365','tertiary':'#385365','footway':'#fbfbfb'}.get(k,'#7a8484'),width=max(1,round(s*width)),joint='curve')
  if t.get('barrier') and 'building' not in t:d.line([p(*a) for a in u],'#5a6363',width=1)
 labels=[]
 for i,g,t in areaquery('building'):
  if not bounds.intersects(g):continue
  color={'static_caravan':'#cde9ff','apartments':'#e1c15b','office':'#b9e4db','industrial':'#b6b6bc','roof':'#f0edcd','house':'#f1eddc','construction':'#b88a65','yes':'#dfdfdf'}.get(t.get('building'),'#de7268')
  if g.area>=3800 or t.get('name'):color='#efac89'
  paint(g,color,'#4a6366')
  if g.area*s*s>1040 or t.get('name'):labels.append((centre(g),t.get('name',str(i)[-4:])[:18]))
 for i,g,t in areaquery('man_made'):
  if t.get('name') and bounds.intersects(g) and not t.get('building'):labels.append((centre(g),t['name'][:14]))
 for i,u,t in ways:
  if i in ('1486731987','1486752422','1549519359'):d.line([p(*a) for a in u],'red',width=3)
 for xx in range(ceil(x0/100)*100,x1,100):
  col='#abaea1';d.line((p(xx,y0),p(xx,y1)),col)
  for yy in (y1-12/s,y0+12/s):label((xx,yy),str(xx))
 for yy in range(ceil(y0/100)*100,y1,100):
  d.line((p(x0,yy),p(x1,yy)),col);label((x0+18/s,yy),str(yy))
 for a,b in labels:label(a,b)
 for i,a,t in nodes:
  if 'name' in t and bounds.contains(Point(a)):label(a,'*'+t['name'][:18],'#3b5289',True)
 img.save(base/(n+'.png'))
if __name__=='__main__':
 render('urban',-3510,-1980,-1770,-236,.85)
 render('production',-3400,-2550,-1750,-787,1.3)
 render('launch',-236,610,-345,240,1.6)
 render('village',-2930,-1960,-952,-241,1.35)
 render('massey',-9470,-8750,-5390,-4750,1.35)
 render('west',-5850,-5140,-4070,-3350,1.35)

