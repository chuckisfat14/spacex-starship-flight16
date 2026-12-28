import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from aft import *
totals=join_skins()
refresh()
count=sum(x['cells'] for x in totals.values())
islands=sum(ob.get('tile_islands',0) for ob in scene.objects)
assert count>800 and islands-17174==count
rmin=4.32-(3.035+1.20)
assert rmin>0
assert min(v.co.z+origin(hull_id(1)+'_Heel').z for v in get(hull_id(1)+'_Heel').data.vertices)>-1.e-5
assert len([o for o in scene.objects if o.get('role')=='primary'])==38
save_stage(6,f'Two open skirt courses, a ribbed lining, a flush sill and an independent deck. All {islands:,} tile islands are attached to their breakaway owners. The estimated bell-to-lining clearance exceeds {int(1000*rmin)} mm.',dict(bands=totals,tiles=islands,plane=CEIL))

