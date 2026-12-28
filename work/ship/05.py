import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from ceramics import *
parts=heat_all()
count=sum(t['cells'] for t in parts.values())
cuts=sum(t['cut'] for t in parts.values())
assert all(t['cells']>0 for t in parts.values())
for fw in (True,False):assert parts[flap_id(fw,-1)]==parts[flap_id(fw,1)]
refresh()
assert abs(max((get(nose_id(7)+'_Keystone').matrix_world@v.co).z for v in get(nose_id(7)+'_Keystone').data.vertices)-H)<.001
save_stage(5,f'{count:,} closed ceramic cells, including {cuts:,} edge cuts, follow the nose and hull above the skirt and the four control surfaces. The cap reaches 52.10 m.',parts)

