from params import *
from xml.etree import ElementTree as ET
def v(pt):return 'V('+','.join(str(round(x,8)) for x in pt)+')'
def xyz(p):return [p[0]*K,p[2]*K,-p[1]*K]
def load(k):return json.loads((W/('B23_'+k+'_expected.json')).read_text())
s=(FB/'Booster23Controller.luau').read_text(encoding='utf-8')
assert ET.parse(FB/'Booster23Controller.rbxmx').find('.//ProtectedString').text==s
rows=[(W/'stub.luau').read_text(encoding='utf-8'),s,'end)()','local truth={']
for k,tag in [('LOD0','[0]'),('LOD1','[1]'),('LOD2','[2]'),('Collision','col'),('Fragments','frag')]:
    rows.append('  '+tag+' = {')
    for name,it in load(k).items():
        if it['type']!='MESH':continue
        p0,p1=map(xyz,it['bounds_m'])
        size=[abs(x-y) for x,y in zip(p0,p1)]
        ctr=[(x+y)/2 for x,y in zip(p0,p1)]
        rows.append('  '+name+' = {'+','.join(v(p) for p in [size,ctr,it['pivot_stud']])+'},')
    rows.append('  },')
rows.extend(['}','local exits={'])
for it in json.loads((W/'interfaces.json').read_text())['engines']:rows.append(v(it['roblox'])+',')
rows.extend(['}',(W/'checks.luau').read_text(encoding='utf-8')])
(W/'exercise.luau').write_text('\n'.join(rows),encoding='utf-8')

