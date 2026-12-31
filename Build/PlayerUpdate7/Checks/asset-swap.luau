-- Muted QA only. Compare the same pad and hulls before and after rapid cuts.
local rs=game:GetService("ReplicatedStorage")
local run=game:GetService("RunService")
assert(run:IsStudio() and run:IsClient() and game.PlaceId==0)
assert(rs:FindFirstChild("SilentTest") and game.SoundService["Flight 16 mix"].Volume==0)
local m=workspace.FlightPlayback
local city=workspace.Starbase
local current=city.Current
local ground=workspace["Starbase ground detail"]
local function f(...) m.Director:Fire(...) end
local function seek(t,cam)
    f("seek",t) f("angle",cam) f("pause")
end
local r={issues={},cuts={},removed={pad=0,apron=0}}
local function check(ok,label)
    if not ok then table.insert(r.issues,label) end
end
local function count(parent)
    local n=0
    if not parent then return 0 end
    for _,p in parent:GetDescendants() do
        if p:IsA("MeshPart") and p.Transparency<.99 and p.LocalTransparencyModifier<.99 then n+=1 end
    end
    return n
end
local c1=current.ChildRemoved:Connect(function(x)
    if x.Name=="PadTwo_L0" then r.removed.pad+=1 end
end)
local c2=ground.ChildRemoved:Connect(function(x)
    if x.Name:find("^C2[12]10Apron") then r.removed.apron+=1 end
end)
local function sample(name)
    local pad=current:FindFirstChild("PadTwo_L0")
    local visible=count(pad)
    local n=0
    for _,x in ground:GetChildren() do
        if x:IsA("MeshPart") and x.Name:find("^C2[12]10Apron") and x.Transparency<.99 and x.LocalTransparencyModifier<.99 then n+=1 end
    end
    local row={name=name,pad=visible,apron=n,districts=#current:GetChildren(),lots=#ground:GetChildren()-1,
        active=ground:GetAttribute("Active"),city=city:GetAttribute("Status"),
        problem=ground:GetAttribute("Problem"),eye=tostring(workspace.CurrentCamera.CFrame.Position)}
    table.insert(r.cuts,row)
    check(m:GetAttribute("State")=="Walk",name.." exploration")
    check(visible==2 and n==2,name.." pad/ground")
    check(city:GetAttribute("Status")=="Ready" and row.districts==16,name.." city")
    check(count(workspace:FindFirstChild("Booster23"))>=110,name.." booster")
    check(count(workspace:FindFirstChild("Ship43"))>=242,name.." ship")
    check(count(workspace:FindFirstChild("Tower2"))>=47,name.." tower")
    check(count(workspace:FindFirstChild("Mount"))>=36,name.." mount")
end
f("mode",8) f("lighting",2)
seek(-5,0) task.wait(.2)
f("walk") task.wait(1.5) sample("initial")
for i,t in {125,36,191.1,125,88,175,63,150} do
    seek(t,4) task.wait(if i%2==0 then .34 else .07)
    f("walk")
    if i%3==1 then
        task.wait(.45)
        sample("return "..i)
    else task.wait(.07) end
end
task.wait(1.2) sample("steady")
c1:Disconnect() c2:Disconnect()
return r
