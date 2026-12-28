import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from breakup import *
pieces=library();debris=samples(pieces)
assert len(pieces)==36 and len({o['name'] for o in pieces})==36
assert len(debris)==360 and all(o['mesh'] in D.objects and o['source'] in D.objects for o in debris)
assert all(k.get('role') not in ('fragment','fx_proxy') for k in D.collections['S43_Flight'].all_objects)
save_stage(10,'36 separate fragment designs across three sizes, each with its own proxy. A 360-piece placement example references the intact components. No fragment belongs to the flight collection.',dict(triangles=sum(o['triangles'] for o in pieces),examples=len(debris),sizes=[12,12,12]))

