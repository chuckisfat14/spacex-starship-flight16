from pathlib import Path
import json,shutil,hashlib,sys,subprocess
from test import *
dst=w.parents[2]/'outputs'/'Mechazilla'/'Destruction'
src=dst/'Roblox'
src.mkdir(exist_ok=True)
def q(n):return f'{n:.6f}'.rstrip('0').rstrip('.') or '0'
def stock():
    manifest=json.loads(read(dst/'Sections.json'))
    line=['-- Centre and oriented size, in studs, for each imported MeshPart.','local rows={}']
    for lod in [0,1]:
        line.append('rows['+str(lod)+']={')
        for title in ('Sections','Fragments'):
            parts=manifest['files'][f'Tower2_{title}_L{lod}.fbx']
            for name,r in parts.items():
                line.append(name+'={'+','.join(q(n) for n in r['positionStuds']+r['sizeStuds'])+'},')
        line.append('}')
    line.append('''local Stock={}
function Stock.bind(container,level)
    local specs=assert(rows[level],"Tower damage requires matching L0 or L1")
    local found={}
    for _,part in ipairs(container:GetDescendants()) do
        if not part:IsA("MeshPart") then continue end
        local id=part.Name:match("T2F_[%w_]+")
        local s=id and specs[id]
        assert(s,"Unexpected fracture part "..part.Name)
        assert(not found[id],"Duplicate fracture part "..id)
        found[id]=true
        part.Name=id
        part.Anchored=true part.CanCollide=false part.CanQuery=false part.CanTouch=false
        part.Size=Vector3.new(s[4],s[5],s[6])
        -- TowerDamage applies the authored yaw at spawn.
        part.CFrame=CFrame.new(s[1],s[2],s[3])
    end
    for id in pairs(specs) do assert(found[id],"Missing fracture part "..id) end
    return container
end
return Stock''')
    (src/'TowerStock.luau').write_text('\n'.join(line)+'\n',encoding='ascii',newline='\n')
def copy():
    stock()
    for v in [s/'TowerDamage.luau',s/'TowerMap.luau',s/'Flight.luau',dst.parent/'Roblox'/'MechazillaController.luau',w/'TowerDemo.client.luau']:
        shutil.copyfile(v,src/v.name)
    for f in src.glob('*.luau'):
        compile(f)
    print('Packaged',len(list(src.glob('*.luau'))),'Luau files')
def timelines():
    data=json.loads(read(w/'motion.json'))
    out={'units':'Time is in seconds after first contact, positive Y up in Roblox studs. The Blender study starts 24 frames earlier.','modes':{}}
    for mode,r in data.items():
        keys=('time','cell','region','member','speedMps','released','chips','duration','impactFrame','last','fps','position')
        ev={k:r[k] for k in keys}
        ev['stage']='B23' if int(mode)%2 else 'S43'
        ev['fileScene']={'4':'01   Ship strike','5':'02   Booster strike','2':'03   Ship scrape','3':'04   Booster scrape'}[mode]
        ev['fixedEdges']=len(r['rims'])
        ev['sections']={name:{k:round(row[k],5) for k in ('birth','release','hit','end')} for name,row in r['rows'].items() if name.startswith('T2F_')}
        out['modes'][mode]=ev
    (dst/'Timing.json').write_text(json.dumps(out,indent=1),encoding='utf8')
def validate():
    base=read(w/'bundle.luau').split('local function exercise(d,mode)')[0]
    base+=mod('Stock',read(src/'TowerStock.luau'))
    base+='''
for level=0,1 do
    local stock=loadGroup(level==0 and "DF" or "EF")
    local model=loadGroup(level==0 and "T0" or "T1")
    local ct=Tower.new(model,CFrame.identity,{collisions="exterior"})
    ct:pose({height=114.55,left=34,right=34,shoeL=.32,shoeR=.32,swing=-103,retract=4})
    local old={}
    for _,p in ipairs(stock:GetDescendants()) do
        old[p]={p.Position,p.Size}
        p.CFrame=CFrame.new(8,15,99) p.Size=Vector3.one
    end
    local st=Stock.bind(stock,level)
    for _,p in ipairs(st:GetDescendants()) do
        if not p.Name:find("Shard") then assert((p.Position-old[p][1]).Magnitude<.0002,p.Name) end
        assert((p.Size-old[p][2]).Magnitude<.0002,p.Name)
    end
    local d=Damage.new({DF=st},ct)
    F.prepare(2) F.resolve(d:scan())
    local event=F.events[1]
    d:step(event.time+.15)
    assert(#d.rims>=10)
    for _,r in ipairs(d.rims) do assert(r.part.Transparency==0) end
    d:step(event.time)
    for _,r in ipairs(d.rims) do assert(r.part.Transparency==1) end
    d:reset() clean(d)
    -- Direct hit on footing, exposed service arm and both upper arms. Outside supports remain intact.
    local C,A=CFrame.new,CFrame.Angles
    for _,ab in ipairs({{0,15},{-100,273},{68,395},{-58,395}}) do
        local a,b=C(ab[1],ab[2],520)*A(-math.pi*.5,0,0),C(ab[1],ab[2],223)*A(-math.pi*.5,0,0)
        local impact=d:sweep("B",a,b,100,115)
        assert(impact and not impact.collapse)
        d:destroy()
        d.events={impact}
        d:step(impact.time+.5)
        assert(impact.displaced>=1 and impact.displaced<=2)
        if impact.cell=="Foot" then
            for _,r in ipairs(d.rows) do
                if r.event and r.id=="Foot" then assert(r.half.X<8 and r.clip) end
            end
        end
        d:step(impact.time+10)
        assert(d.settled)
        print(level,impact.cell,impact.displaced,impact.fragments,#d.rims)
        d:reset() clean(d)
    end
    d:destroy()
end
print("STOCK PASS")
'''
    (w/'stock_test.luau').write_text(base,encoding='utf8')
    result=subprocess.run([exe/'luau.exe',w/'stock_test.luau'],text=True,capture_output=True)
    (w/'stock.log').write_text(result.stdout+result.stderr)
    print(result.stdout[-1000:],result.stderr[:500])
    assert result.returncode==0
if __name__=='__main__':
    copy();timelines();validate()
