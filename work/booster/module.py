"""Serialize the audited exported dimensions into a Studio ModuleScript."""
from params import *
def get(f):return json.loads((FB/f).read_text())
def vec(p):return [p[0]*K,p[2]*K,-p[1]*K]
def num(q):return ('%.6f'%q).rstrip('0').rstrip('.') if abs(q)>.000001 else '0'
def nums(q):return ','.join(num(a) for a in q)
def mesh_record(v):
    lo,hi=map(vec,v['bounds_m'])
    centre=[(a+b)*.5 for a,b in zip(lo,hi)]
    size=[abs(a-b) for a,b in zip(lo,hi)]
    return '{"'+v['owner']+'","'+v['material']+'",'+nums(centre+size+v['pivot_stud'])+'}'
def table_rows(rec,indent):
    return '\n'.join(' '*indent+n+' = '+mesh_record(v)+',' for n,v in sorted(rec.items()) if v['type']=='MESH')
d=get('Booster23.json')
frag=json.loads((W/'B23_Fragments_expected.json').read_text())
lines=['local visuals = {']
for lvl in range(3):
    rows=table_rows(d['levels']['LOD'+str(lvl)],8)
    lines.extend([f'    [{lvl}] = {{',rows,'    },'])
lines.extend(['}','local collisions = {',table_rows(d['collision'],4),'}','local assemblies = {'])
lines.extend(f'    {n} = "{v["assembly"]}",' for n,v in sorted(d['primaries'].items()))
lines.extend(['}','local nozzles = {'])
lines.extend('    {"'+r['primary']+'",'+nums(r['roblox'])+'},' for r in d['engines'])
lines.extend(['}','local datums = {'])
for name,component,pos in [('B23_Ship_Interface','B23_HotStage',d['ship']),('B23_Contact_L','B23_Fin_L',d['contactL']),('B23_Contact_R','B23_Fin_R',d['contactR'])]:
    lines.append('    '+name+' = {"'+component+'",'+nums(vec(pos))+'},')
lines.extend(['}','local debris = {',table_rows(frag,4),'}'])
s=(W/'Booster.template').read_text().replace('$MESH_TABLES','\n'.join(lines))
(FB/'Booster23Controller.luau').write_text(s,encoding='utf-8')
p='<roblox version="4"><External>null</External><External>nil</External><Item class="ModuleScript" referent="B23CTRL"><Properties><string name="Name">Booster23Controller</string><ProtectedString name="Source"><![CDATA['+s.replace(']]>',']]]]><![CDATA[>')+']]></ProtectedString></Properties></Item></roblox>'
(FB/'Booster23Controller.rbxmx').write_text(p,encoding='utf-8')
print('Controller source characters',len(s))

