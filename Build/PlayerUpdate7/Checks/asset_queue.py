"""Run the actual v6/v7 GroundDetail schedulers in the Luau CLI.

Camera positions, elapsed time and Roblox asset calls are test doubles. The
lot bounds, scheduler and retry paths come straight from the project. Use
the companion Studio checks for real rendering, materials and movement.
"""
from pathlib import Path
import subprocess, re, json, html, tempfile, shutil

base=Path(__file__).resolve().parents[2]
luau=base.parent/'work/booster/runtime/luau/luau.exe'
if not luau.is_file():
    luau=shutil.which('luau')
    if not luau:
        raise SystemExit('Install the Luau CLI or add the project Luau runtime to PATH.')
s=(base/"Flight16_Publish_v6.rbxlx").read_text()
lots=json.loads(html.unescape(re.search('name="Name">Lots</string>.*?<string name="Value">([^<]+)</string>',s,flags=re.S).group(1)))
assert len(lots)==966
specs=json.dumps(lots,separators=(',',':')).replace('[','{').replace(']','}')
tests=r'''
local now=0
local os={clock=function() return now end}
local queue={}
local function resume(co)
    local ok,why=coroutine.resume(co)
    assert(ok,tostring(why))
    if coroutine.status(co)~="dead" then table.insert(queue,co) end
end
local task={spawn=function(fn) resume(coroutine.create(fn)) end,wait=coroutine.yield}
local function tick()
    now+=.02
    local q=queue
    queue={}
    for _,co in q do resume(co) end
end
local Vector3,mt={},{}
function Vector3.new(x,y,z)
    return setmetatable({X=x,Y=y,Z=z,Magnitude=math.sqrt(x*x+y*y+z*z)},mt)
end
local V=Vector3.new
Vector3.zero=V(0,0,0)
mt.__sub=function(a,b) return V(a.X-b.X,a.Y-b.Y,a.Z-b.Z) end
mt.__add=function(a,b) return V(a.X+b.X,a.Y+b.Y,a.Z+b.Z) end
mt.__mul=function(a,b) return V(a.X*b,a.Y*b,a.Z*b) end
mt.__index={
    Min=function(a,b) return V(math.min(a.X,b.X),math.min(a.Y,b.Y),math.min(a.Z,b.Z)) end,
    Max=function(a,b) return V(math.max(a.X,b.X),math.max(a.Y,b.Y),math.max(a.Z,b.Z)) end
}
local CFrame={new=function(p) return p end}
local Color3={new=function(...) return {} end,fromRGB=function(...) return {} end}
local Content={fromObject=function(v) return v end}
local function warn() end
local Instance={}
function Instance.new(typ)
    return {class=typ,attrs={},LocalTransparencyModifier=0,Transparency=0,Parent=nil,
        Destroy=function(self) self.Parent=nil self.dead=true end,
        SetAttribute=function(self,key,val) self.attrs[key]=val end}
end
local packets={Lots={Value=true}}
for _,row in lots do packets[row[1]]=row[1] end
local data={MissionDetails={GroundPackets=packets}}
local script={Parent=data}
local game={}
local workspace={}
local api={}
function game:GetService() return api end
function api:JSONDecode() return lots end
function api:CreateDataModelContentAsync(v)
    coroutine.yield()
    return {Name="Success"},v
end
function api:CreateSurfaceAppearanceAsync() error('Unsupported static map') end
local faults,attempts,created={},{},{}
local mock={}
function mock.image() return Instance.new("Image") end
function mock.model() return {GetDescendants=function() return {} end} end
function mock.patch(key)
    coroutine.yield()
    attempts[key]=(attempts[key] or 0)+1
    if attempts[key]<=(faults[key] or 0) then error("Transient allocation") end
    local item=Instance.new("MeshPart")
    table.insert(created,item)
    return item
end
local function require() return mock end
local function module()
--GROUND--
end
local g
task.spawn(function() g=module().new(true) end)
repeat tick() until g
local cam={}
local function frames(n,p)
    cam.CFrame={Position=p}
    for i=1,n do
        tick()
        g:step(cam,.02)
        assert(g.jobs<=1,"Unexpected overlapping bakes")
    end
end
local function inspect()
    local duplicate,visible,parts,missing,detached=0,0,{},0,0
    for _,p in created do
        if p.Parent==g.ground then
            if parts[p.Name] then duplicate+=1 end
            parts[p.Name]=true
            if p.Transparency<1 then visible+=1 end
        end
    end
    for _,slot in g.slots do
        if slot.active and not parts[slot.key] then missing+=1 end
        if slot.part and not slot.part.Parent then detached+=1 end
    end
    return duplicate,visible,missing,detached
end
local pad=V(0,8,211)
local high=V(0,86000,0)
local key="C2110Apron"
faults[key]=2
frames(300,pad)
local double,shown,missing,orphan=inspect()
print("two transient faults", "attempts", attempts[key], "missing", missing, "duplicates", double, "active",g.ground.attrs.Active)
local critical={}
for _,slot in g.slots do
    if slot.resident then table.insert(critical,slot) end
end
if version==6 then
    assert(missing==1 and attempts[key]==1,"v6 regression should reproduce")
    return
end
assert(#critical==20)
assert(missing==0 and double==0 and attempts[key]==3)
local keeper
for _,slot in critical do
    if slot.key==key then keeper=slot.part end
end
assert(keeper and keeper.Parent==g.ground)
local stops={pad,high,V(-34323,8,17122),V(-11000,8,3921),V(-7731,8,1850),V(2250,8,1460),V(700,8,-280)}
math.randomseed(6016)
for i=1,450 do
    frames(math.random(1,10),stops[math.random(1,#stops)])
    assert(keeper.Parent==g.ground and not keeper.dead,"Pad unloaded")
    if i%30==0 then
        local d=inspect()
        assert(d==0,"Duplicate patch")
    end
end
frames(1600,high)
local _,v,m,d=inspect()
print("450 fast switches + 32s in orbit", "created",#created,"visible",v,"missing",m,"detached",d)
assert(v==0 and m==0 and d==0)
local count=0
for _,slot in g.slots do if slot.part then count+=1 end end
assert(count==20, "Cache failed to expire")
frames(250,pad)
double,shown,missing,orphan=inspect()
print("after landing", "visible", shown, "active",g.ground.attrs.Active, "missing",missing,"duplicates", double,"detached",orphan)
assert(shown>=20 and missing==0 and double==0 and orphan==0 and keeper.Transparency==0)
faults[key]=attempts[key]+3
keeper:Destroy()
for _,slot in critical do
    if slot.key=="C2210Apron" then slot.part.Transparency=1 end
end
frames(300,pad)
double,shown,missing,orphan=inspect()
print("forced removal + 3 failures", "visible",shown,"missing", missing,"duplicates",double,"detached",orphan,"failed",g.missing)
assert(shown>=20 and missing==0 and double==0 and orphan==0 and g.missing==0 and not g.ground.attrs.Problem)
print("PASS")
'''
with tempfile.TemporaryDirectory(prefix='Flight16-loader-') as tmp:
    for v in (6,7):
        print("v",v,flush=True)
        body=(base/f'PlayerUpdate{v}/Source/GroundDetail.luau').read_text(encoding='utf-8-sig')
        test=Path(tmp)/f'stress{v}.luau'
        test.write_text(f"local version={v}\nlocal lots="+specs+"\n"+tests.replace("--GROUND--",body),encoding='utf-8')
        subprocess.run([str(luau),str(test)],check=True)
