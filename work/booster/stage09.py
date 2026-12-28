import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from aft import *
from metrics import *
from engines import raptors
from staging import staging
from fins import fins
from detail import detail
from checks import check
report={}
for k in (0,1,2):
    if k:
        ctx=Build(k)
        for key,loc in [('Ship_Interface',(0,0,H)),('Contact_L',(-PADX,0,ZPAD)),('Contact_R',(PADX,0,ZPAD)),('Engine_Plane',(0,0,0))]:
            ctx.empty('B23_'+key,loc,ctx.subgroup('Datums'),ctx.root)
        for fn in [hull,staging,fins,chines,aft,raptors,detail]:fn(ctx)
        ctx.vehicle.hide_viewport=False
    bpy.context.view_layer.update()
    st=report['LOD'+str(k)]=metrics(k)
    print('Verified LOD',k,st,flush=True)
    if k:ctx.vehicle.hide_viewport=True
co=[o for o in bpy.context.scene.objects if o.get('role')=='proxy']
assert len(co)==60
report['collision']=audit(co)
report['collision']['meshes']=len(co)
report['collision']['largest_mesh']=max(o['tris'] for o in co)
(W/'statistics.json').write_text(json.dumps(report,indent=2))
assert report['LOD2']['triangles']<report['LOD1']['triangles']<report['LOD0']['triangles']
check(9,'All 60 primary pivots, 33 exhaust sockets and the full 72.30 m profile match in three models. Their triangle counts are '+', '.join(f"{report[key]['triangles']:,}" for key in ['LOD0','LOD1','LOD2'])+' from near to far.',report)
