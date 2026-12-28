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
f("mode",8)
for _,time in {-9.5,-3.7,-2.09,1,7.1,15.1,16.9,18.6,24,36,46.98,52.9,56.1,61.5,65.1,69.1,73.57,92,144,162.1,187,196,215,223,226,231.1,232.31} do
    f("seek",time)
    f("angle",if time>66 and time<190 then 4 else 0)
    task.wait(.54) snap()
end
f("pause") task.wait(.7) snap()
return samples
