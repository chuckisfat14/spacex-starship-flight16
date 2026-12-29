"""Check v6, the source mirror, Roblox IDs and the real muted playtest data."""
from build_update import here,base,takes,index,recordings,FIELDS,ET,json
from pathlib import Path
import re,sys
release=(base/'Flight16_Publish_v6.rbxlx').read_bytes()
older=(base/'Flight16_Publish_v5.rbxlx').read_bytes()
assert FIELDS.sub(b'',release.replace(recordings(False),b''))==FIELDS.sub(b'',older)
assert release.count(b'rbxassetid://')==4 and b'rbxasset://Flight16_Stack' not in release
assert b'PublishHD-6' in release and b'>SilentTest<' not in release
assert {k:x[0] for k,x in index(release).items()}=={f.name:f.read_text(encoding='utf-8-sig') for f in (here/'Source').glob('*.luau')}
if len(sys.argv)>1:
    name=sys.argv[1]
    assert re.fullmatch('F16_Test[0-9]{2}',name)
    data=(here/(name+'.rbxlx')).read_bytes()
    spot=data.index(b'>SilentTest<')
    start=data.rindex(b'<Item ',0,spot)
    end=data.index(b'</Item>',spot)+7
    assert ET.fromstring(data[start:end]).findtext('Properties/bool[@name="Value"]')=='true'
    assert data[:start]+data[end:]==release
    print('Only the mute flag differs between the release and QA files.')
print('Verified all scripts, the four original WAVs and the in-place audio references.')
def read(key):
    return json.loads((here/(key+'.json')).read_text(encoding='utf-8-sig'))
sound=read('sound')
assert not sound['issues']
ids=read('assets')
assert set(sound['clips'])==set(takes)
for name,v in sound['clips'].items():
    assert v['stage']==('S43' if name[:2] in ('01','03') else 'B23')
    assert v['asset']=='rbxassetid://'+ids[name] and v['ready'] and abs(v['length']-12)<.2
assert set(sound['samples'])=={'liftoff','ascent','boosterCatch','shipCatch'}
for label,v in sound['samples'].items():
    assert v['low']>.0001 and v['both'] and v['peak']<1 and min(v['core'],v['edge'])>0
print('Both recording pairs played at liftoff/ascent and landing.')
r=read('reentry')
assert not r['issues'] and r['surfaces']==242 and r['removals']==0 and r['samples']>=11 and r['peak']<=.381
d=read('descent')
assert d['frames']>100 and d['endTime']>=233 and d['burnFrames']>50 and d['haze']<=.381
assert d['dropouts']==d['missing']==d['wrongScene']==d['losses']==0
print('Ship retained all finishes through the orbital exit and landing.')
o=read('orbit')
assert o['bad']==0 and o['space']>=5 and o['air']>=5
r=read('ranges')
def by_distance(rows):
    # Studio may encode a Luau array as an object with numeric string keys.
    return {v['distance']:v for v in (rows.values() if isinstance(rows,dict) else rows)}
data=by_distance(r['launch'])
assert data[40]['rms']>data[310]['rms']>data[1000]['rms']>data[2200]['rms']
for distance in (2100,2200):
    assert data[distance]['roar']==data[distance]['rms']==0 and not data[distance]['engineOn']
pad=by_distance(r['pad'])
assert pad[12]['static']>pad[125]['static']>pad[350]['static']>pad[780]['static']==0
print('Orbit silence, wind removal and the distance falloff passed.')
