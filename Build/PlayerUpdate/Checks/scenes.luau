-- Only for an isolated, muted Studio Play client after loading.
assert(game:GetService("RunService"):IsStudio() and game:GetService("RunService"):IsClient())
assert(game.PlaceId==0 and game.ReplicatedStorage:FindFirstChild("SilentTest") and game.SoundService["Flight 16 mix"].Volume==0)
assert(workspace.FlightPlayback:GetAttribute("Version")=="PublishHD-2")
local m=workspace.FlightPlayback
local mix=game.SoundService["Flight 16 mix"]
local function f(...) m.Director:Fire(...) end
local out={}
for _,mode in {1,2,3,4,5,8} do
    f("mode",mode) task.wait(.4)
    local t=m:GetAttribute("TowerTime")
    if mode==1 then t=m:GetAttribute("ImpactB") end
    if mode==8 then t=2.5 end
    f("seek",t-.22)
    task.wait(1.1)
    table.insert(out,{scene=m:GetAttribute("Scenario"),clock=m:GetAttribute("Playhead"),t=t,ambience=mix.Radio.Playing and mix.Airband.Playing,engineShake=m:GetAttribute("ShakeLimit"),collapse=m:GetAttribute("Collapse"),active=m:GetAttribute("State"),mixInstances=#mix:GetChildren()})
end
f("pause")
return out
