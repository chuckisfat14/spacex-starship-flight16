from pathlib import Path
import json,subprocess,sys,os
w=Path(__file__).resolve().parent
s=w.parents[1]/'studio'
exe=w.parents[1]/'booster'/'runtime'/'luau'
def read(q):return q.read_text(encoding='utf-8')
def mod(name,text):return 'local '+name+'=(function()\n'+text+'\nend)()\n'
def compile(q):subprocess.run([exe/'luau-compile.exe','--null',q],check=True)
def make():
    live=(w/'physics.luau').exists() and (w/'runtime.luau').exists()
    t=read(w/'detector.luau')
    if live:
        t+='\n'+read(w/'physics.luau')+'\n'+read(w/'runtime.luau')
        (s/'TowerDamage.luau').write_text(t,encoding='utf-8')
        compile(s/'TowerDamage.luau')
    else:t+='\nfunction Damage:reset() end\nreturn Damage\n'
    t=t.replace('local F = require(script.Parent.Flight)','').replace('local Map = require(script.Parent.TowerMap)','')
    compile(s/'TowerMap.luau')
    bundle=read(w.parent/'mock_api.luau')+'\n'+read(w/'frame_api.luau')+'\n'
    bundle+=mod('F',read(s/'Flight.luau'))+mod('Map',read(s/'TowerMap.luau'))+mod('Damage',t)
    if live:
        bundle+=mod('Tower',read(w.parents[2]/'outputs'/'Mechazilla'/'Roblox'/'MechazillaController.luau'))
        bundle+='local data={}\n'
        for lod in ['DF','EF','T0','T1']:
            a=''.join('{"'+r['name']+'",'+','.join(str(round(c,6)) for c in r['ctr']+r['size'])+'},\n' for r in json.loads(read(s/(lod+'.json'))))
            bundle+='data["'+lod+'"]={\n'+a+'}\n'
        bundle+=read(w/'testcases.luau')+'\n'
    else:
        bundle+='''
local d=setmetatable({},Damage)
for i=1,5 do
    F.prepare(i)
    local tic=os.clock()
    local events=d:scan()
    print("Mode",i,"scan",os.clock()-tic,#events)
    for _,e in ipairs(events) do print("Hit",e.point,e.velocity,e.normal) end
    if i==1 then assert(#events==0) else
        assert(#events==1 and events[1].collapse==(i>=4) and events[1].kind==F.kind)
    end
end
'''
    q=w/'bundle.luau'
    q.write_text(bundle,encoding='utf-8')
    return q
if __name__=='__main__':
    q=make()
    if '--compile' in sys.argv:quit()
    p=subprocess.run([exe/'luau.exe',q]+sys.argv[1:],cwd=w,capture_output=True,text=True)
    (w/'test.log').write_text(p.stdout+p.stderr)
    print(p.stdout[:2400],p.stderr[:2400])
    sys.exit(p.returncode)
