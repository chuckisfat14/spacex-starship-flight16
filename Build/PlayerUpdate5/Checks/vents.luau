-- Run only in a local Studio Play client with the muted QA marker.
local m=workspace.FlightPlayback
local mix=game.SoundService["Flight 16 mix"]
assert(game:GetService("RunService"):IsStudio() and game:GetService("RunService"):IsClient())
assert(game.PlaceId==0 and game.ReplicatedStorage:FindFirstChild("SilentTest") and mix.Volume==0)
assert(m:GetAttribute("Version")=="PublishHD-5")
local function f(...) m.Director:Fire(...) end
local pl=game.Players.LocalPlayer
local root=pl.Character.HumanoidRootPart
local cam=workspace.CurrentCamera
local function state() return m:GetAttribute("State") end
local r={samples={},problems=0,anchorError=0,closest=1e6,blocked=0,peak=0}
local K=3.5
local ship
local function check(value) if not value then r.problems+=1 end end
local function scan(t,camMode)
    f("seek",t) f("angle",camMode or 2) f("pause") task.wait(.125)
    local origin=ship.Origin
    local row={t=t,camera=camMode or 2,enabled=0,clouds=0,rise=0,peakAlpha=0}
    local a=origin:FindFirstChild("S43 vent R")
    for _,side in {1,-1} do
        local tag="S43 vent "..(if side==1 then "R" else "L")
        local pos=origin[tag]
        local angle=math.rad(136*side)
        local radial=Vector3.new(math.sin(angle),0,math.cos(angle))
        local expected=(radial*4.558+Vector3.yAxis*30.66)*K
        r.anchorError=math.max(r.anchorError,(pos.Position-expected).Magnitude)
        local b=pos["Pressure jet"]
        check(b.Enabled==pos.Expansion.Enabled)
        check(b.Attachment0==pos and b.Attachment1==origin[tag.." stream"])
        local rising=(b.Attachment1.WorldPosition-pos.WorldPosition)/K
        for i=1,13 do
            local mist=origin[tag.." cloud "..i].Condensation
            if mist.Enabled then row.clouds+=1 end
        end
        if b.Enabled then
            row.enabled+=1
            row.rise=math.max(row.rise,rising.Y)
            r.peak=math.max(r.peak,rising.Magnitude)
            row.peakAlpha=math.max(row.peakAlpha,1-b.Transparency.Keypoints[1].Value)
            local away=origin.CFrame:VectorToObjectSpace(rising):Dot(radial)
            check(away>0 and rising.Magnitude<26 and b.Width0>0 and b.Width0<b.Width1)
            check(b.TextureContent~=Content.none and b.TextureContent==pos.Expansion.TextureContent)
        end
    end
    row.onboard=select(2,cam:WorldToViewportPoint(a.WorldPosition))
    local actual=(cam.CFrame.Position-origin.Position).Magnitude
    check(actual>1 and actual<1e7 and state()=="Paused")
    if row.camera==2 and t>=212 then
        local eye=origin.CFrame:PointToObjectSpace(cam.CFrame.Position)/K
        local desired=if t<229 then Vector3.new(7.1,38.9,-2.5) else Vector3.new(3.81,36.5,-4.72)
        check((eye-desired).Magnitude<.01)
    end
    table.insert(r.samples,row)
    return origin["S43 vent R stream"].Position,origin["S43 vent R cloud 7"].Position
end
f("mode",8) f("speed",1) f("map",false) f("sensors",false)
ship=workspace.Ship43
scan(0,0) scan(28,4) scan(79,4)
scan(212.8) scan(214.05) scan(214.78)
local p,w=scan(216.8)
scan(218.6,0) scan(221.82) scan(225.14,4) scan(228.33,3)
scan(228.99) scan(229.01) scan(231.7) scan(232.4) scan(249.93)
f("speed",.25)
local q,z=scan(216.8)
r.repeatError=math.max((p-q).Magnitude,(w-z).Magnitude)
task.wait(.4)
r.pausedError=(workspace.Ship43.Origin["S43 vent R stream"].Position-q).Magnitude
local params=RaycastParams.new()
params.FilterType=Enum.RaycastFilterType.Include
params.FilterDescendantsInstances={workspace.Ship43,workspace.Tower2}
r.frames=0
f("speed",1)
for _,t in {198,208,213.35,214.7,216,217.5,218.9,220.4,225,228.6,228.93,228.99,229.01,229.35,229.65,230.4,231.33,231.9,232.1,232.62,233.4,234.6,237,241,245,250,253,258,262} do
    f("seek",t) f("pause")
    game:GetService("RunService").Heartbeat:Wait()
    local eye=cam.CFrame.Position
    for _,x in {-.17,0,.17} do
        local ray=workspace:Raycast(eye,(cam.CFrame.LookVector+x*cam.CFrame.RightVector)*K*15,params)
        if ray then
            r.closest=math.min(r.closest,ray.Distance/K)
            if ray.Distance<K*.7 then r.blocked+=1 end
        end
    end
    r.frames+=1
end
f("mode",1) f("seek",5) f("pause") task.wait(.23)
r.cleared=not workspace.Ship43.Origin["S43 vent R"]["Pressure jet"].Enabled
f("mode",8) f("pause")
return r
