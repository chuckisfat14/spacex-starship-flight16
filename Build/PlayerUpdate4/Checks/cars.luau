-- Run only in a local Studio Play client with the muted QA marker.
local m=workspace.FlightPlayback
local mix=game.SoundService["Flight 16 mix"]
assert(game:GetService("RunService"):IsStudio() and game:GetService("RunService"):IsClient())
assert(game.PlaceId==0 and game.ReplicatedStorage:FindFirstChild("SilentTest") and mix.Volume==0)
assert(m:GetAttribute("Version")=="PublishHD-4")
local function f(...) m.Director:Fire(...) end
local pl=game.Players.LocalPlayer
local root=pl.Character.HumanoidRootPart
local cam=workspace.CurrentCamera
local function state() return m:GetAttribute("State") end
local Run=game:GetService("RunService")
local h=pl.Character:FindFirstChildOfClass("Humanoid")
local function move(cf)
    pl.Character:PivotTo(cf)
    root.AssemblyLinearVelocity=Vector3.zero
    root.AssemblyAngularVelocity=Vector3.zero
    cam.CFrame=CFrame.lookAt(cf.Position+Vector3.new(0,9,18),cf.Position)
end
f("mode",8) f("seek",-9) f("walk")
task.wait(.34)
local fleet=assert(workspace:FindFirstChild("StarbaseTraffic"))
local result={fleet=fleet:GetAttribute("Fleet"),state=state(),tests={}}
local function choose(name)
    for _,where in {1,8,5,1} do
        f("choice",where) task.wait(.34)
        local pick
        local score=math.huge
        for _,car in fleet:GetChildren() do
            if not car.Name:find(name) or not car.Name:find("bound") or car.Body.LocalTransparencyModifier>.01 then continue end
            local scoreHere=math.abs(car:GetPivot().X)
            if scoreHere<score then score=scoreHere pick=car end
        end
        if pick then return pick end
    end
    error("No car "..name)
end
for _,name in {"Model3","Cybertruck"} do
    local car=choose(name)
    local half=(if name=="Model3" then .91 else 1.035)*3.5
    local fore=(if name=="Model3" then 2.34 else 2.855)*3.5
    local r={car=car.Name,enabled=0,visuals=0,hull=#car.Collision:GetChildren(),sculpted=car:GetAttribute("Sculpted")}
    result.tests[name]=r
    move(car:GetPivot()*CFrame.new(half+4,3.08,-18))
    task.wait(.1)
    local p=RaycastParams.new()
    p.FilterType=Enum.RaycastFilterType.Include
    p.FilterDescendantsInstances={car}
    p.RespectCanCollide=true
    local cf=car:GetPivot()
    local function ray(x,y,z)
        local start=cf:PointToWorldSpace(Vector3.new(x,y,z))
        local hit=workspace:Raycast(start,cf:PointToWorldSpace(Vector3.new(0,2,0))-start,p)
        return if hit then (hit.Position-cf.Position).Magnitude else -1
    end
    r.width=ray(12,2,0)
    r.height=ray(0,12,0)
    r.front=ray(0,2,-15)
    for _,v in car:GetDescendants() do
        if v:IsA("BasePart") and v.CanCollide then
            if v.Parent==car.Collision and v.Transparency==1 then r.enabled+=1 else r.visuals+=1 end
        end
    end
    r.velocity=car.Collision.Body.AssemblyLinearVelocity.Magnitude
    r.side=100 r.samples=0
    move(car:GetPivot()*CFrame.new(half+2.1,3.02,-fore-3))
    Run:BindToRenderStep("SideQA",Enum.RenderPriority.Input.Value+5,function() h:Move(-cf.RightVector,false) end)
    local t=os.clock()
    repeat
        Run.Heartbeat:Wait()
        local offset=car:GetPivot():PointToObjectSpace(root.Position)
        if math.abs(offset.Z)<fore-.35 then
            r.side=math.min(r.side,offset.X-half)
            r.samples+=1
        end
    until os.clock()-t>.47
    Run:UnbindFromRenderStep("SideQA")
    h:Move(Vector3.zero)
    r.maxSpeed=0 r.peak=0 r.inside=0 r.frames=0 r.closest=999 r.minPush=1000 r.attempts=0
    for i=1,6 do
        cf=car:GetPivot()
        move(cf*CFrame.new(0,3.05,-24+i*.26))
        local start=root.Position
        t=os.clock()
        repeat
            Run.Heartbeat:Wait()
            local offset=car:GetPivot():PointToObjectSpace(root.Position)
            r.maxSpeed=math.max(r.maxSpeed,root.AssemblyLinearVelocity.Magnitude)
            r.peak=math.max(r.peak,offset.Y)
            if math.abs(offset.X)<half and offset.Y<4.5 and math.abs(offset.Z)<fore-.25 then r.inside+=1 end
            r.closest=math.min(r.closest,-offset.Z-fore)
            r.frames+=1
        until os.clock()-t>.66
        r.attempts+=1
        r.minPush=math.min(r.minPush,(root.Position-start):Dot(cf.LookVector))
    end
    r.health=h.Health
    cf=car:GetPivot()
    move(cf*CFrame.new(0,r.height+3.04,0))
    root.AssemblyLinearVelocity=car.Collision.Body.AssemblyLinearVelocity
    task.wait(.28)
    r.roofHeight=car:GetPivot():PointToObjectSpace(root.Position).Y
    r.floor=h.FloorMaterial.Name
end
f("launch") task.wait(.26)
result.playback=0
for _,p in fleet:GetDescendants() do if p:IsA("BasePart") and p.CanCollide then result.playback+=1 end end
f("seek",142.1) task.wait(.3)
result.cleared=fleet.Parent==nil
f("seek",185) f("angle",4) task.wait(.27)
result.hiddenInOrbit=fleet.Parent==nil and m:GetAttribute("OrbitView")
f("angle",3) task.wait(.28)
result.returned=fleet.Parent==workspace
return result
