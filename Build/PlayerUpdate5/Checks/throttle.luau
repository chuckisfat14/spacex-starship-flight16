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
local bus=game.SoundService["Flight 16 engines"]
assert(bus.Output.Volume==0)
local r={samples={},defects=0}
f("mode",8) f("speed",1)
for _,p in {{-5,1},{-1.82,1},{.55,1},{16.92,1},{18.68,1},{20.92,1},{28.95,4},{47.87,1},{59.3,1},{65.85,1},{215.3,2},{225.65,2},{231.53,2},{233.61,2}} do
    local t=p[1]
    f("angle",p[2]) f("seek",t-.68)
    task.wait(.73)
    local row={t=t,at=m:GetAttribute("Playhead"),B=m:GetAttribute("EngineB"),S=m:GetAttribute("EngineS"),
        near=m:GetAttribute("SoundDistance"),gainB=bus.B23.Thrust.Volume,gainS=bus.S43.Thrust.Volume,
        rms=bus.Meter.RmsLevel,peak=bus.Meter.PeakLevel}
    if bus.Output.Volume~=0 then r.defects+=1 end
    table.insert(r.samples,row)
end
f("mode",8) f("pause")
return r
