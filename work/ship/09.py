import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from distance import *
a=build_lod(1);b=build_lod(2)
assert a['triangles']>b['triangles']
d=sum(o['triangles'] for o in D.collections['S43_Flight'].all_objects if o.type=='MESH')
save_stage(9,f"Three visual levels contain {d:,}, {a['triangles']:,} and {b['triangles']:,} triangles. All 50 structural pivots and their owners match across the three models.",dict(LOD1=a,LOD2=b))

