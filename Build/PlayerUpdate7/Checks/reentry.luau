-- Run from a muted local Studio client once FlightPlayback is ready.
local run=game:GetService("RunService")
local light=game:GetService("Lighting")
local m=workspace.FlightPlayback
assert(run:IsStudio() and run:IsClient() and game.PlaceId==0)
assert(game.ReplicatedStorage:FindFirstChild("SilentTest") and game.SoundService["Flight 16 mix"].Volume==0)
local function f(...) m.Director:Fire(...) end
local function seek(t,cam)
    f("seek",t) f("angle",cam) f("pause")
    task.wait(.14)
end
f("mode",8) f("speed",1) f("lighting",0)
seek(0,4)
local ship=workspace.Ship43
local veil=game.Players.LocalPlayer.PlayerGui["Atmospheric passage"]["High haze"]
local day=light.ExposureCompensation
local mapped={}
local r={surfaces=0,removals=0,samples=0,issues={}}
local function check(ok,label)
    if not ok then table.insert(r.issues,label.." at "..tostring(m:GetAttribute("Playhead"))) end
end
for _,p in ship:GetDescendants() do
    if p:IsA("MeshPart") then
        local skin=p:FindFirstChildOfClass("SurfaceAppearance")
        check(skin and p.Color~=Color3.new(1,1,1),"Missing finish or backing color")
        mapped[p]={skin,p.CastShadow}
        r.surfaces+=1
    end
end
local conn=ship.AncestryChanged:Connect(function() r.removals+=1 end)
local function sample(space,park)
    r.samples+=1
    local orbital=workspace:FindFirstChild("Flight16Orbit")
    check(ship.Parent==workspace and workspace:FindFirstChild("Ship43")==ship,"Hull changed")
    check((orbital~=nil)==space,"Wrong scene")
    local lost,masked,shadow=0,0,0
    for p,entry in mapped do
        if not p:IsDescendantOf(ship) or not entry[1] or entry[1].Parent~=p then lost+=1 end
        if p.LocalTransparencyModifier>0 then masked+=1 end
        if entry[2]~=p.CastShadow then shadow+=1 end
    end
    check(lost==0,"Lost paint")
    check(masked==(if space then 2 else 0),"Bay visibility")
    if space then
        local carrier=orbital and orbital:FindFirstChild("Ship 43 orbital hardware")
        check(carrier and (carrier:GetPivot().Position-ship:GetPivot().Position).Magnitude<.01,"Carrier offset")
    else
        check(veil.BackgroundTransparency>.999,"Stuck transition")
        if not park then check(math.abs(light.ExposureCompensation-day)<.001,"Exposure") end
        if park then check(ship:GetPivot().Y>80000,"Ground camera") end
        if m:GetAttribute("Playhead")>=214 then
            check(shadow==0 and not workspace:FindFirstChild("Starbase from above"),"Landing shadows or sky")
            check(ship:GetPivot().Y<4000,"Landing position")
        end
    end
end
for _,at in {{103,6,true},{103,3,false,true},{163,4,true},{190.96,4,true},
    {191,2,false},{191.01,4,false},{217.7,2,false},{230,4,false},{189.7,4,true}} do
    seek(at[1],at[2]) sample(at[3],at[4])
    if at[1]==163 then
        -- Allow the real-time orbital texture pre-roll to finish at low FPS.
        local deadline=os.clock()+2
        repeat run.Heartbeat:Wait() until veil.BackgroundTransparency>.999 or os.clock()>=deadline
    elseif at[1]==190.96 then check(veil.BackgroundTransparency>.999,"Stuck orbital transition") end
end
-- Follow S43 in free cam through a real-time exit as well as paused seeks.
local deadline=os.clock()+2
repeat run.Heartbeat:Wait() until veil.BackgroundTransparency>.999 or os.clock()>=deadline
f("free") f("seek",190.5)
r.peak=0
deadline=os.clock()+4
repeat
    run.Heartbeat:Wait()
    r.peak=math.max(r.peak,1-veil.BackgroundTransparency)
until m:GetAttribute("Playhead")>191.6 or os.clock()>=deadline
check(r.peak>.2 and r.peak<=.381,"Transition opacity")
f("pause") task.wait(.15)
check(m:GetAttribute("Playhead")>=191 and m:GetAttribute("FreeTarget")=="S","Free cam handoff")
sample(false)
seek(232,0) sample(false)
conn:Disconnect()
check(r.removals==0 and r.surfaces==242,"Persistent hull")
return r
