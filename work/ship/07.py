import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from raptors import *
ss=list(sockets())
items=[build_engine(*s) for s in ss]
refresh()
assert len([o for o in scene.objects if o.get('role')=='primary'])==44
assert all(weld(get(o['socket']).matrix_world.translation,o['exit']) for o in items)
free=min((Vec(u['exit'])-Vec(v['exit'])).xy.length-u['radius']-v['radius'] for u in items for v in items if u!=v)
assert free>.15,free
assert all(abs(origin(o['primary']).z-CEIL+.08)<1e-5 for o in items)
model=dict(units='metres',axes='Z up, tower toward +Y, X lateral',studs_per_metre=3.5,root='S43_Ship',collection='S43_Flight',height=H,contactL=[-4.82,0,SEAT],contactR=[4.82,0,SEAT],sqd=[0,4.7,4.1],engines=items)
(W/'interfaces.json').write_text(json.dumps(model,indent=2))
save_stage(7,f'Three vacuum and three sea-level engines have independent mount pivots, proxies and exit targets. The nearest pair of bell rims clears by {free:.3f} m in the neutral pose.',dict(clearance=free,engines=items))

