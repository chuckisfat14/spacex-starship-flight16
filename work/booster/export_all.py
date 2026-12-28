import os,sys,csv
sys.path.insert(0,os.path.dirname(__file__))
from fbx_ops import *
from interfaces import metadata
from topology import check_solids
from metrics import metrics
metadata()
info=json.loads((W/'interfaces.json').read_text())
info['axes_stud']='Fbx world X=3.5 X, Y=3.5 Z, Z=-3.5 Y. Hierarchical meshes inherit their root scaling.'
info['position_m']={'Launch':[0,-33.50,3.70],'TowerCatch':[0,-33.50,64.30]}
info['levels']={};info['primaries']={}
info['materials']={k:{c:'../Textures/'+k+'_'+m+'.png' for c,m in [('ColorMap','BaseColor'),('NormalMap','Normal'),('MetalnessMap','Metallic'),('RoughnessMap','Roughness')]} for k in ('B23_Shell','B23_Structure','B23_Raptor')}
bpy.ops.wm.open_mainfile(filepath=str(ST/'09.blend'))
info['geometry_audit']={}
for level in (0,1,2):
    lname='LOD'+str(level)
    objs=visual_scene(level)
    visual=info['levels'][lname]=export(FB/('B23_'+lname+'.fbx'),objs)
    info['geometry_audit'][lname]=check_solids(objs)
    if not level:
        for o in objs:
            if o.get('role')!='primary':continue
            n=o.name
            item=dict(mesh=n,proxy=o['proxy'],assembly=o.users_collection[0].name,
                 pivot_m=list(o.matrix_world.translation),pivot_stud=to_stud(o.matrix_world.translation),source=o['source'])
            if 'shaft_axis' in o:item['shaft_axis_m']=list(o['shaft_axis'])
            if 'engine_index' in o:item['engine']=o['engine_index']
            info['primaries'][n]=item
    for n,data in info['primaries'].items():
        assert n in visual and visual[n]['role']=='primary'
        data[lname+'_children']=sorted(k for k,x in visual.items() if x['parent']==n and x['type']=='MESH')
    print(lname,info['geometry_audit'][lname],flush=True)
proxies=list(bpy.data.collections['B23_Collision'].objects)
info['collision']=export(FB/'B23_Collision.fbx',proxies,True)
info['geometry_audit']['collision']=check_solids(proxies)
with open(FB/'Components.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['Assembly','Primary','Collision','Blender X (m)','Blender Y (m)','Blender Z (m)','Studio X (stud)','Studio Y (stud)','Studio Z (stud)','LOD0 details','LOD1 details','LOD2 details','Reference'])
    for k,row in sorted(info['primaries'].items(),key=lambda x:(x[1]['assembly'],x[0])):
        w.writerow([row['assembly'],k,row['proxy']]+[round(v,6) for v in row['pivot_m']+row['pivot_stud']]+[' | '.join(row['LOD'+str(l)+'_children']) for l in range(3)]+[row['source']])
with open(FB/'Nozzles.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['Slot','Engine','Exit','Cluster','Gimbal','Clock (deg)','Blender X (m)','Blender Y (m)','Blender Z (m)','Studio X (stud)','Studio Y (stud)','Studio Z (stud)'])
    for e in info['engines']:
        w.writerow([e['id'],e['primary'],e['socket'],e['cluster'],e['gimballed'],e['clock_deg']]+[round(v,6) for v in e['exit']+e['roblox']])
(FB/'Booster23.json').write_text(json.dumps(info,indent=2),encoding='utf-8')
bpy.ops.wm.open_mainfile(filepath=str(ST/'10.blend'))
ff=list(bpy.data.collections['B23_Fragments'].all_objects)
pp=list(bpy.data.collections['B23_FragmentCollision'].objects)
export(FB/'B23_Fragments.fbx',ff)
export(FB/'B23_FragmentCollision.fbx',pp,True)
frag=json.loads((W/'fragments.json').read_text())
frag['geometry_audit']=check_solids(ff+pp)
(FB/'Fragments.json').write_text(json.dumps(frag,indent=2),encoding='utf-8')
print('Exported six FBX packages',flush=True)
