"""Validate captured measurements from Checks/*.luau in the local muted Play clients."""
from pathlib import Path
import json

def read(name):
    return json.loads(Path(__file__).with_name(name+".json").read_text(encoding="utf8"))

def items(table):
    return [table[str(i+1)] for i in range(len(table))] if isinstance(table,dict) else table

ctrl=read("flight")
assert ctrl['walk']==ctrl['single']=='Walk' and ctrl['open']=='Walk' and ctrl['walkMotion']>3
assert ctrl['enter']==ctrl['stillFly']==ctrl['openFlying']=='Fly'
assert ctrl['menu'] and ctrl['stillOpen'] and ctrl['duringFly']
assert not ctrl['pad'] and ctrl['hover']<.1 and not ctrl['anchored']
assert ctrl['body'] and ctrl['flyMotion']>120 and ctrl['cameraMotion']>120
assert 430<ctrl['studSpeed']<=441
for key in ('viewer','explore','flight'):
    labels=set(ctrl[key].split(','))
    assert labels>={'Auto','Coordinates'} and not labels.intersection({'Auto light','3D map','Fly','Prev','Next'})
turn=read("steering")
assert turn['stop']=='Walk' and turn['back']=='Fly' and turn['pause']=='Paused'
assert turn['resume']!='Paused' and turn['gone'] and turn['afterLaunch']
assert turn['up']['vertical']>100 and turn['down']['vertical']< -100 and abs(turn['flat']['vertical']) < 1
assert 430<turn['diagonal']<=441
assert all(turn[k]['align']>.99 and 430<turn[k]['speed']<=441 for k in ('up','flat','down'))
print("Passed camera steering, flight controls, viewer pause and walking/flying with Places open.")
r=read("ranges")
for key,channel,half,cutoff in [('pad','static',125,780),('launch','roar',310,2200)]:
    measurements={row['distance']:row[channel] for row in items(r[key])}
    levels=[measurements[d] for d in sorted(measurements)]
    assert all(a>=b for a,b in zip(levels,levels[1:]))
    assert .45<measurements[half]/measurements[12]<.55 and measurements[cutoff]==0
    print(key,channel,measurements[12],measurements[half],measurements[cutoff])
assert r['gigabay']['roar']==r['gigabay']['static']==0
orbit=read('orbit')
assert not orbit['bad'] and orbit['space']>4 and orbit['air']>4
for row in items(orbit['samples']):
    if row['orbit']:
        assert row['on']==0 and row['gain']==0 and row['gated']==row['characters']
print('Passed orbital silence, character gating and atmospheric restart.')
t=read("traffic")
assert t['move']>0 and t['rotate']>0 and t['drift']<.02 and t['paused']<.001
assert t['night']['active']>0 and t['night']['lights']==t['night']['lit']>0
assert t['day']['active']==t['day']['lit']==0
for loc in t['places'].values():
    assert loc['total']==43 and loc['body']==loc['n']>0 and loc['solid']==0
assert t['bad']==0
for row in items(t['checks']):
    x=row['expected']
    assert abs(row['t']-x)<.1
    assert (row['vehicles']==0)==(64<=x<=173)
    assert row['convoy']==(x>=84)
    if x>=84: assert row['arrived']==(x>=170)
print('Passed moving traffic, wheel animation, night beams and',len(t['checks']),'transport timeline checks.')

