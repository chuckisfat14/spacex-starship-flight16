from pathlib import Path
import sys, math, os, struct,json
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parent/'deps'))
import shapefile
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
import xml.etree.ElementTree as ET
x0,y0=-10500,-5000
x1,y1=3500,5000
lon=-97.15806655
lat=25.9970461
def world(x,y):
    return (x-lon)*100110,(y-lat)*110805
def drawMask(m=10,dr=False):
    wh=((x1-x0)//m,(y1-y0)//m)
    transform=lambda a,b:((a-x0)/m,(y1-b)/m)
    r=shapefile.Reader(str(p/'water.zip'))
    water=Image.new('L',wh,0)
    draw=ImageDraw.Draw(water)
    for f in r.iterShapeRecords(bbox=(-97.27,25.945,-97.09,26.06)):
        s=f.shape
        types=list(s.parts)+[len(s.points)]
        for i,j in zip(types,types[1:]):
            orig=np.array(s.points[i:j])
            cw=(np.diff(orig[:,0])*(orig[1:,1]+orig[:-1,1])).sum()>0
            xy=[transform(*world(*pt[:2])) for pt in s.points[i:j]]
            draw.polygon(xy,fill=(240 if f.record['FULLNAME'].startswith('Gulf') else 100) if cw else 0)
    # Extend seaward to model's horizon beyond dataset boundary.
    if dr:
        field=water.convert('RGB')
        d=ImageDraw.Draw(field)
        src=ET.parse(p.parent/'starbase/data/layout.osm')
        nodes={n.get('id'):transform(*world(float(n.get("lon")),float(n.get("lat")))) for n in src.findall('node')}
        for way in src.findall('way'):
            x={a.get("k"):a.get("v") for a in way.findall("tag")}
            t=[nodes[a.get("ref")] for a in way.findall("nd") if a.get("ref") in nodes]
            if 'building' in x and len(t)>2:d.polygon(t,(218,188,110))
            if 'highway' in x and len(t)>1:d.line(t,(200,130,51))
        for mark,color in [((0,0),'red'),((0,-750),'green'),((0,-1600),'green'),((-320,-1600),'yellow'),((-8000,0),'red')]:
            u,v=transform(*mark)
            d.ellipse((u-6,v-6,u+6,v+6),fill=color)
        field.save(p/'checkWater.png')
    return water
if __name__=='__main__':drawMask(10,True)

