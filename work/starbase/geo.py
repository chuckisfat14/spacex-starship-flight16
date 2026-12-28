from pathlib import Path
import xml.etree.ElementTree as E, numpy as np
from math import *
base=Path(__file__).resolve().parent
data=base/'data'
root=E.parse(data/'layout.osm').getroot()
r2=E.parse(data/'west.osm').getroot()
for k in ['node','way']:
    ids={n.get('id') for n in root.findall(k)}
    root.extend(n for n in r2.findall(k) if n.get('id') not in ids)
lon0,lat0=-97.15806655,25.9970461
def plan(lon,lat):return np.array([(lon-lon0)*100110.,(lat-lat0)*110805.])
def tags(n):return {x.get('k'):x.get('v') for x in n.findall('tag')}
pts={a.get('id'):plan(float(a.get('lon')),float(a.get('lat'))) for a in root.findall('node')}
nodes=[(n.get('id'),pts[n.get('id')],tags(n)) for n in root.findall('node') if n.find('tag')!=None]
ways=[(a.get('id'),np.stack([pts[x.get('ref')] for x in a.findall('nd')]),tags(a)) for a in root.findall('way')]
def mid(p):return (p.min(axis=0)+p.max(axis=0))*.5
def size(p):return p.max(axis=0)-p.min(axis=0)
if __name__=='__main__':
    print(len(nodes),len(ways))
    for i,p,t in nodes+ways:
        if 'name' in t and any(k in t for k in ['building','landuse','industrial','man_made','aeroway','highway','place','rocket','natural','tourism','historic','amenity','office','railway','aerospace','leisure','craft','military','power','building:part']):
            print(i,t.get('name'),(p if p.ndim==1 else mid(p)).round().astype(int),size(p).round().astype(int) if p.ndim>1 else '',t.get('height',''))

