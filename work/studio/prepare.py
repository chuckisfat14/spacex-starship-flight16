from pathlib import Path
import json, shutil,subprocess, numpy as np
p=Path(__file__).resolve().parent
out=p.parents[1]/'outputs'
lib=p/'Flight16_Stack'
res=lib/'PBR'
res.mkdir(exist_ok=True)
for root in ('Booster23','Ship43','Mechazilla','Pad2'):
    for tex in (out/root/'Textures').glob('*.png'):
        if not (res/tex.name).exists():shutil.copy2(tex,res/tex.name)
def rows(k):return json.loads((p/(k+'.json')).read_text())
api=(p.parent/'tower/mock_api.luau').read_text()
ctrl=(out/'Mechazilla/Roblox/MechazillaController.luau').read_text()
test=(p.parent/'tower/mock_test.luau').read_text().split('    for f=1,571')[0]
names='{'+','.join('{'+','.join('"'+r['name']+'"' for r in rows('T'+k))+'}' for k in '012')+'}'
test=api+'\nlocal Impl=(function()\n'+ctrl+'\nend)()\nlocal filenames='+names+'\n'+test+'''
    ctrl:pose({height=114.55,left=34,right=34,shoeL=.32,shoeR=.32,swing=0,retract=0})
    for _,row in ipairs(ctrl.parts) do
       logRow(level,row.part.Name,row.part.CFrame,row.part.Size)
    end
end
'''
(p/'posed.luau').write_text(test,encoding='utf8')
result=subprocess.check_output([str(p.parent/'booster/runtime/luau/luau.exe'),'posed.luau'],cwd=p)
poses={}
for line in result.decode().splitlines():
    level,name,*data=line.split()
    d=np.array(list(map(float,data)))
    poses[name]=[d[:3].tolist(),d[3:12].reshape(3,3).T.ravel().tolist(),d[12:15].tolist()]
assert len(poses)==87
(p/'Tpose.json').write_text(json.dumps(poses))
print(len(poses),'transforms',len(list(res.iterdir())),'maps')

