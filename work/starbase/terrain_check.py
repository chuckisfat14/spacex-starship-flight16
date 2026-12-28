from pathlib import Path
from collections import defaultdict,Counter
import json,struct,sys
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent/'deps'))
import numpy as np
from layers import *
parent=base.parent/'studio'
content=parent/'Flight16_Stack'
def mesh(row,k):
 src=(content/k/(row['name']+'.mesh')).read_bytes()
 n,nf=struct.unpack_from('<II',src,17)
 info=np.ndarray((n,8),dtype='<f4',buffer=src,offset=25,strides=(40,4))
 return (info[:,:3]+row['ctr'])@np.array([[1.,0,0],[0,0,1],[0,-1,0]])/3.5
def surfaces(k):
 tiles={}
 for row in json.loads((parent/(k+'.json')).read_text()):
  i,j=(int(u) for u in row['name'].split('_')[-2:])
  a=mesh(row,k)
  n=int(round(np.sqrt(len(a))))
  tiles[i,j]=a[:,2].reshape((n,n))
 return tiles
def elevation(tiles,x,y):
 ix=(x+11000.)/500.;iy=(5000.-y)/500.
 i=int(ix);j=int(iy)
 if (i,j) not in tiles:return np.nan
 z=tiles[i,j];n=len(z)-1
 fx=(ix-i)*n;fy=(iy-j)*n
 u=int(fx);v=int(fy)
 dx=fx-u;dy=fy-v
 if dx+dy<=1:return z[v,u]*(1-dx-dy)+z[v,u+1]*dx+z[v+1,u]*dy
 return z[v+1,u+1]*(dx+dy-1)+z[v,u+1]*(1-dy)+z[v+1,u]*(1-dx)
for k in ('Coast','Banks'):
 ti=surfaces(k)
 for i,(p,t) in seq.items():
  if not t.get('highway') in ('secondary','tertiary','unclassified','residential'):continue
  g=LineString(p).intersection(sh.box(-10986,-5660,810,329))
  if g.is_empty or g.length<=1:continue
  xy=np.array([g.interpolate(d).coords[0] for d in np.arange(0,g.length,3.)])
  z=np.array([elevation(ti,*q) for q in xy])+13.048
  m=(z<-.094)|(z>.066)|~np.isfinite(z)
  if m.sum():print(k,i,t['highway'],m.sum()*3,len(m)*3,'XY',np.rint(xy[m].min(0)),np.rint(xy[m].max(0)),'elev',round(min(z),2),round(max(z),2))
 for i,g,t in areaquery('building'):
  xy=centre(g);z=elevation(ti,*xy)+13.048
  if z>.066 or z<-.094:print('BUILD',k,i,np.rint(xy),round(z,2))

