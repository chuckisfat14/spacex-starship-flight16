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
local R=require(game.ReplicatedStorage.Recovery)
local r={times={},peak=0,stand=0,angle=0,heights=0,samples=0}
for tick=138000,145000,5 do
    local time=tick*.001
    local s=R.station(time)
    for _,d in {37,19,0,-22,-6.93,6.93} do
        local p,a,tilt=R.track(s+d,if d==0 then 5.8 else 1.9)
        if s+d>=107.8 then
            r.peak=math.max(r.peak,math.abs(p.Y+12.97))
            r.heights+=1
        end
    end
    r.samples+=1
end
f("mode",8) f("angle",0)
for _,t in {141.645,141.705,142.1,142.62,142.74,143.88,143.94,144.05,144.20,144.4,144.415,142.1} do
    f("seek",t) f("pause") task.wait(.178)
    local c=workspace["Flight 16 convoy"]
    local s=c:GetAttribute("Metres")
    local bad=0
    local function check(part,off,y)
        local p=part:GetPivot()
        local dy=math.abs(p.Position.Y/3.5+12.97-y)
        if s+off>107.8 then r.peak=math.max(r.peak,dy) end
        if s+off>114 then r.angle=math.max(r.angle,math.abs(p.LookVector.Y)) end
        return p.Position.Y/3.5
    end
    local stand=check(c["B23 transport stand"],0,0)
    local transporter=check(c["West SPMT"],0,0)
    check(c["East SPMT"],0,0)
    r.stand=math.max(r.stand,math.abs(stand-transporter))
    local lead=check(c["Road escort"].Coachwork,37,0)
    local pilot=check(c["Pilot truck"].Coachwork,19,0)
    local rear=check(c["Rear escort"].Coachwork,-22,0)
    local n=0
    for _,o in c:GetChildren() do
        if o.Name:match("Steerable axle") then
            n+=1
            local err=math.abs(o:GetPivot().Position.Y/3.5+12.97-.473)
            r.peak=math.max(r.peak,err)
        end
    end
    assert(n==24)
    table.insert(r.times,{t=t,carrier=transporter,front=lead,pilot=pilot,rear=rear,axles=n})
end
return r
