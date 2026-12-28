-- Only for an isolated, muted Studio Play client after loading.
assert(game:GetService("RunService"):IsStudio() and game:GetService("RunService"):IsClient())
assert(game.PlaceId==0 and game.ReplicatedStorage:FindFirstChild("SilentTest") and game.SoundService["Flight 16 mix"].Volume==0)
assert(workspace.FlightPlayback:GetAttribute("Version")=="PublishHD-2")
local m=workspace.FlightPlayback
local mix=game.SoundService["Flight 16 mix"]
assert(mix.Volume==0)
local function f(...) m.Director:Fire(...) end
local samples={}
local function round(n) return math.floor(n*1000+.5)/1000 end
local function snap()
    local parts={}
    for _,s in mix:GetChildren() do
        if s:IsA("Sound") and s.Playing and s.Volume>.001 then
            parts[s.Name]={round(s.Volume),round(s.PlaybackSpeed),math.floor(s.PlaybackLoudness+.5),round(s.TimePosition)}
        end
    end
    table.insert(samples,{t=round(m:GetAttribute("Playhead")),view=m:GetAttribute("State"),orbit=m:GetAttribute("OrbitView"),s=round(m:GetAttribute("EngineS")),b=round(m:GetAttribute("EngineB")),d=round(m:GetAttribute("SoundDistance")),v=round(1000000*m:GetAttribute("ShakeLimit")),audio=parts})
end
f("mode",8) f("seek",4) f("angle",1) f("free") f("speed",.25)
for _,steps in {24,10,5,0,-4,-7,-9,-16} do
    f("center") f("framing",{0,-18,steps})
    task.wait(.29) snap()
end
f("pause") task.wait(.15) snap()
f("center") f("seek",4) task.wait(.5) snap()
f("scenes") task.wait(.25) snap()
f("seek",12) f("angle",0) task.wait(.5) snap()
f("seek",37) f("angle",1) task.wait(.45) snap()
f("seek",67.35) f("angle",4) f("free") task.wait(.52) snap()
f("seek",115) task.wait(.7) snap()
f("seek",232.4) f("angle",0) task.wait(.58) snap()
f("speed",1) f("walk") task.wait(.72) snap()
f("view") task.wait(.5) snap()
f("view") task.wait(.2) snap()
return samples
