-- Only for an isolated, muted Studio Play client after loading.
assert(game:GetService("RunService"):IsStudio() and game:GetService("RunService"):IsClient())
assert(game.PlaceId==0 and game.ReplicatedStorage:FindFirstChild("SilentTest") and game.SoundService["Flight 16 mix"].Volume==0)
assert(workspace.FlightPlayback:GetAttribute("Version")=="PublishHD-2")
local m=workspace.FlightPlayback
local function f(...) m.Director:Fire(...) end
f("mode",8) f("seek",85.33) f("angle",4) f("pause") task.wait(.2)
local root=workspace:FindFirstChild("Flight16Orbit")
local pack=root:FindFirstChild("Starlink V3 • deployed and stowed",true)
local ship=root:FindFirstChild("Ship 43 in orbit",true)
local reports={seen=0,n=0,near=0,visible=0,arraysNear=0,nearestTwo=999,formTwo=999,final=0,samples=0}
local seen={}
for step=0,199 do
    local t=85.45+step*.24
    f("seek",t) f("pause")
    game:GetService("RunService").Heartbeat:Wait()
    reports.samples+=1
    local by=0 local shown=0 local prev={}
    local origin=ship:GetPivot():PointToWorldSpace(Vector3.new(0,35.23*3.5,-4.5*3.5))
    for _,g in pack:GetChildren() do
        local exit=g:GetAttribute("ClearanceTime")
        if not exit or exit>t then continue end
        local bus=g:FindFirstChild("V3Bus")
        if not bus then return {bad=g:GetChildren()[1].Name} end
        seen[g.Name]=true
        if bus.Transparency>.94 then continue end
        shown+=1
        local dist=(bus.Position-origin).Magnitude/3.5
        if dist<35 then by+=1 end
        if (t-exit)>1.99 and (t-exit)<=2.24 then reports.formTwo=math.min(dist,reports.formTwo) end
        if dist<23 and g:FindFirstChild("Array L") then reports.arraysNear+=1 end
        for _,x in prev do
            reports.nearestTwo=math.min(reports.nearestTwo,(x-bus.Position).Magnitude/3.5)
        end
        table.insert(prev,bus.Position)
    end
    reports.visible=math.max(shown,reports.visible)
    reports.near=math.max(by,reports.near)
    reports.n=math.max(reports.n,pack:GetAttribute("Deployed"))
end
for _ in seen do reports.seen+=1 end
f("seek",133.5) f("pause") task.wait(.25)
reports.final=m:GetAttribute("Released")
reports.door=m:GetAttribute("BayOpen")
reports.retired=pack.Parent==nil
return reports
