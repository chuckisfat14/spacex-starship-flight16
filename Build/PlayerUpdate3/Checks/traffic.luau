-- Run only in a local Studio Play client with the muted QA marker.
local m=workspace.FlightPlayback
local mix=game.SoundService["Flight 16 mix"]
assert(game:GetService("RunService"):IsStudio() and game:GetService("RunService"):IsClient())
assert(game.PlaceId==0 and game.ReplicatedStorage:FindFirstChild("SilentTest") and mix.Volume==0)
assert(m:GetAttribute("Version")=="PublishHD-3")
local function f(...) m.Director:Fire(...) end
local pl=game.Players.LocalPlayer
local root=pl.Character.HumanoidRootPart
local cam=workspace.CurrentCamera
local function state() return m:GetAttribute("State") end
local function folder() return workspace:FindFirstChild("StarbaseTraffic") end
local function stats()
    local g=folder()
    if not g then return {n=0} end
    local t={total=g:GetAttribute('Fleet'),n=0,near=0,lights=0,beams=0,active=0,lit=0,body=0,truck=0,solid=0}
    for _,v in g:GetChildren() do
        t.n+=1
        if (v:GetPivot().Position-cam.CFrame.Position).Magnitude<175*3.5 then t.near+=1 end
        if v:GetAttribute("Sculpted") then t.body+=1 end
        if string.find(v.Name,"Cybertruck") then t.truck+=1 end
        for _,p in v:GetDescendants() do
            if p.Name=="Headlamp" or p.Name=="Tail" then
                t.lights+=1
                if p.Material==Enum.Material.Neon then t.lit+=1 end
            end
            if p:IsA("SpotLight") then
                t.beams+=1
                if p.Enabled then t.active+=1 end
            end
            if p:IsA("BasePart") and (p.CanCollide or p.CanQuery or p.CanTouch or not p.Anchored) then t.solid+=1 end
        end
    end
    return t
end
f('mode',8) f('lighting',2) f('walk') task.wait(.3)
local r={places={},checks={},bad=0}
for _,p in {1,6,8,4} do
    f("choice",p) task.wait(.55)
    r.places["loc"..p]=stats()
end
local g=folder()
if not g then return {error="traffic missing",state=state()} end
-- Bring a wheel close enough to trigger the detailed animation tier.
local follow=g:GetChildren()[1]
cam.CameraType=Enum.CameraType.Scriptable
cam.CFrame=follow:GetPivot()*CFrame.new(0,9,31)
task.wait(.16)
local record={}
for _,v in g:GetChildren() do record[v]={v:GetPivot(),v:GetPivot():ToObjectSpace(v.Front:GetPivot())} end
task.wait(.671)
local move,rotate,drift=0,0,0
for v,ref in record do
    if v.Parent then
        local car=v:GetPivot()
        local dx=car.Position-ref[1].Position
        if dx.Magnitude>3 and dx.Unit:Dot(ref[1].LookVector)>.4 then move+=1 end
        local axle=car:ToObjectSpace(v.Front:GetPivot())
        if axle.LookVector:Dot(ref[2].LookVector)<.995 then rotate+=1 end
        drift=math.max(drift,(axle.Position-ref[2].Position).Magnitude)
    end
end
r.move=move r.rotate=rotate r.drift=drift
cam.CameraType=Enum.CameraType.Custom
task.wait(.22)
f("lighting",1) task.wait(.4) r.night=stats()
f("lighting",2) task.wait(.27) r.day=stats()
f("mode",8) f("lighting",0) f("speed",1)
for _,at in {2,60,64,83,84,107,122,129,142,156,169.5,171,174,179,137,41,162,-6} do
    f("seek",at) f("angle",3) f("pause")
    task.wait(.38)
    local x=m:GetAttribute("Playhead")
    local cars=folder()
    local trucks=workspace:FindFirstChild("Flight 16 convoy")
    local fail=(cars~=nil)~=(at<64 or at>173) or (trucks~=nil)~=(at>=84)
    if fail then r.bad+=1 end
    table.insert(r.checks,{t=x,expected=at,vehicles=stats().n,convoy=trucks~=nil,arrived=trucks and trucks:GetAttribute("Arrived")})
end
local fixed=folder() and folder():GetChildren()[1]
if fixed then
    local start=fixed:GetPivot()
    task.wait(.35)
    r.paused=(fixed:GetPivot().Position-start.Position).Magnitude
end
return r
