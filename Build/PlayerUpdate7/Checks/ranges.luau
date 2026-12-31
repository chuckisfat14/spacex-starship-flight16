-- Run only in a local Studio Play client with the muted QA marker.
local m=workspace.FlightPlayback
local mix=game.SoundService["Flight 16 mix"]
assert(game:GetService("RunService"):IsStudio() and game:GetService("RunService"):IsClient())
assert(game.PlaceId==0 and game.ReplicatedStorage:FindFirstChild("SilentTest") and mix.Volume==0)
assert(m:GetAttribute("Version")=="PublishHD-7.1")
local function f(...) m.Director:Fire(...) end
local pl=game.Players.LocalPlayer
local root=pl.Character.HumanoidRootPart
local cam=workspace.CurrentCamera
local function state() return m:GetAttribute("State") end
local bus=game.SoundService["Flight 16 engines"]
local rows={pad={},launch={}}
local function snap(label)
    local r={distance=label,static=mix.Static.Volume,hiss=mix.Radio.Volume,vent=mix.Venting.Volume,roar=bus.B23.Thrust.Volume,core=bus.B23["10-Ground-Shaker"].Volume,edge=bus.B23["07-Thirty-Three"].Volume,rms=bus.Meter.RmsLevel,time=m:GetAttribute("Playhead"),measured=m:GetAttribute("SoundDistance"),power=m:GetAttribute("EngineB"),engineOn=bus.B23["10-Ground-Shaker"].IsPlaying}
    r.other=0
    for _,s in mix:GetChildren() do
        if s:IsA('Sound') and s.Name~='Wind' and s.Name~='Gusts' and s.Playing then r.other+=1 end
    end
    return r
end
f("mode",8) f("speed",1) f("walk") task.wait(.35)
-- Hold the real Explore avatar at known distances independent of window focus.
rows.explore=state()
root.Anchored=true
for _,d in {12,45,125,350,780,1200,2200} do
    pl.Character:PivotTo(CFrame.new(3.5*d,185,117.25))
    task.wait(.51)
    table.insert(rows.pad,snap(d))
end
root.Anchored=false
f("choice",5) task.wait(.6)
rows.gigabay=snap(0)
f("mode",8) f("seek",1) f("speed",.25) f("angle",1) f("free")
task.wait(.6)
local aspect=cam.ViewportSize.X/math.max(1,cam.ViewportSize.Y)
local radius=124.4*3.5*1.521*math.max(1,.72/math.max(.25,aspect))
local offset=Vector3.new(math.sin(-.68),0,math.cos(-.68))*radius
for _,d in {12,45,125,310,350,780,1000,1200,2100,2200,40} do
    f("free") f("free") f("framing",{0,-.12/.00535,0,Vector3.new(d*3.5,-62.2*3.5,0)-offset})
    task.wait(.42)
    table.insert(rows.launch,snap(d))
end
f("mode",8) f("speed",1) f("pause")
return rows
