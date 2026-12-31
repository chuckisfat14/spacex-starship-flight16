-- Run in the muted QA client via the Studio Director.
local run=game:GetService("RunService")
local rs=game:GetService("ReplicatedStorage")
local m=workspace.FlightPlayback
assert(run:IsStudio() and run:IsClient() and game.PlaceId==0 and rs.SilentTest.Value)
assert(m:GetAttribute("Version")=="PublishHD-7.1" and game.SoundService["Flight 16 mix"].Volume==0)
local light=game:GetService("Lighting")
local function f(...) m.Director:Fire(...) end
local function seek(t,c)
    f("seek",t) f("angle",c) f("pause")
    task.wait(.16)
end
local r={issues={},samples=0,masked=0,clear=0,inside=0,ground=0}
local function check(p,label)
    if not p then table.insert(r.issues,label.." @ "..tostring(m:GetAttribute("Playhead"))) end
end
local section=workspace["Boca Chica clouds"]
check(#section:GetChildren()==72 and m:GetAttribute("CloudSections")==36,"Incomplete geometry")
for _,x in section:GetChildren() do
    check(x:IsA("MeshPart") and x.Anchored and not x.CanCollide and not x.CanQuery and not x.CastShadow
        and x:FindFirstChildOfClass("SurfaceAppearance")~=nil,"Invalid surface")
end
local function scan(k,hidden)
    local n,wrong,fx,wrongFx=0,0,0,0
    local rig=if k=="B" then workspace.Booster23 else workspace.Ship43
    for _,p in rig:GetDescendants() do
        if p:IsA("MeshPart") and p.Transparency<1 then
            n+=1
            if math.abs(p.LocalTransparencyModifier-(if hidden then 1 else 0))>.001 then wrong+=1 end
        elseif p:IsA("Beam") or p:IsA("ParticleEmitter") or p:IsA("Trail") then
            fx+=1
            if math.abs(p.LocalTransparencyModifier-(if hidden then 1 else 0))>.001 then wrongFx+=1 end
        end
    end
    check(fx>0 and n>=100 and wrong==0 and wrongFx==0,k.." hull "..wrong.."/"..n.." VFX "..wrongFx.."/"..fx)
    if hidden then r.masked+=n else r.clear+=n end
end
f("mode",8) f("lighting",2)
for _,a in {{-3,3,0,0},{15,3,0,0},{22.3,3,1,1},{34,3,1,1},{33,1,0,0},
    {35,4,0,0},{41,3,1,1},{46,3,0},{48,3,0},{52,1,0},{23,3,1,1},
    {205,3,0,1},{209.8,3,0,1},{214,3,0,0},{215,0,0,0},{221.25,0,0,0},{232,0,0,0}} do
    seek(a[1],a[2])
    r.samples+=1
    if a[2]==3 then
        check(workspace.CurrentCamera.CFrame.Y/3.5<12,"Ground camera moved above the deck")
        r.ground+=1
    end
    if a[3]~=nil then scan("B",a[3]==1) end
    if a[4]~=nil then scan("S",a[4]==1) end
end
seek(21.2,3)
local low,high
for _,p in workspace.Booster23:GetDescendants() do
    if p:IsA("MeshPart") and p.Transparency<1 then
        if not low or p.Position.Y<low.Position.Y then low=p end
        if not high or p.Position.Y>high.Position.Y then high=p end
    end
end
r.maskGradient=high.LocalTransparencyModifier-low.LocalTransparencyModifier
check(r.maskGradient>.045,"Cloud depth ordering")
for _,t in {21.7,22.4,45.1,210.65} do
    seek(t,0)
    local mist=m:GetAttribute("CloudMist")
    if mist and mist>.35 then
        r.inside+=1
        local c=workspace.CurrentCamera.CFrame
        local depth=(workspace["Suspended mist"].Position-c.Position):Dot(c.LookVector)
        check(depth>900 and depth<970,"Mist must be sorted behind engine beams")
    end
    scan(if t<=46 then "B" else "S",false)
end
check(r.inside>=3,"No cloud passage")
seek(102,4)
check(m:GetAttribute("CloudMist")==0 and workspace["Suspended mist"].Transparency==1,"Mist in orbit")
for _,x in section:GetChildren() do check(x.Transparency==1,"Cloud deck in orbital view") end
seek(24,3) scan("S",true)
seek(103,4)
local hide=0
for _,p in workspace.Ship43:GetDescendants() do
    if p:IsA("MeshPart") and p.LocalTransparencyModifier>.001 then hide+=1 end
end
check(hide==2,"Payload door visibility")
seek(22,0) f("walk") task.wait(.64)
scan("B",false) scan("S",false)
check(m:GetAttribute("CloudMist")==0 and light.FogStart==1050 and light.FogEnd==8400 and workspace["Suspended mist"].Transparency==1,"Stuck mist")
check(m:GetAttribute("State")=="Walk","Explore return")
return game.HttpService:JSONEncode(r)
