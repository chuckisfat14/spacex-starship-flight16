from params import *
import json
m=json.loads((OUT/'Reference'/'Rig.json').read_text(encoding='utf8'))
def num(x):
    return '0' if abs(x)<1.e-7 else f'{x:.7f}'.rstrip('0').rstrip('.')
def elements(values):
    return ','.join(num(x) if not isinstance(x,str) else '"'+x+'"' for x in values)
rows=[]
for tier in ('LOD0','LOD1','LOD2'):
    for x in sorted(m['meshes'][tier],key=lambda i:i['name']):
        rows.append(f'    {x["name"]} = {{'+elements([x['assembly'],*x['position'],*x['size']]) + '},')
boxes=[]
for b in m['collision_boxes_blender']:
    boxes.append('    {'+elements([b['label'],b['owner'],b['kind'],*b['center'],*b['size'],*b['x'],*b['y'],*b['z']])+'},')
template=(HERE/'Controller.template').read_text(encoding='utf8')
target=OUT/'Roblox'/'MechazillaController.luau'
code=template.replace('@@MESHES@@','\n'.join(rows)).replace('@@BOXES@@','\n'.join(boxes))
target.write_text(code,encoding='utf8')
print(target,len(code),len(rows),len(boxes))
