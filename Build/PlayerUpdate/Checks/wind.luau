-- Only for an isolated, muted Studio Play client after loading.
assert(game:GetService("RunService"):IsStudio() and game:GetService("RunService"):IsClient())
assert(game.PlaceId==0 and game.ReplicatedStorage:FindFirstChild("SilentTest") and game.SoundService["Flight 16 mix"].Volume==0)
assert(workspace.FlightPlayback:GetAttribute("Version")=="PublishHD-2")
local m=workspace.FlightPlayback
local mix=game.SoundService["Flight 16 mix"]
assert(mix.Volume==0)
local function f(...) m.Director:Fire(...) end
local rows={}
local bad=0
f("mode",8) f("speed",1)
for _,pair in {{-7,0},{67,4},{83,3},{103,4},{117,3},{184,4},{195,4},{214,4},{249,0},{-9,"walk"},{-9,"fly"}} do
    if pair[2]=="walk" then f("walk") elseif pair[2]=="fly" then f("view") else f("seek",pair[1]) f("angle",pair[2]) end
    task.wait(1.76)
    local orbit=workspace:FindFirstChild("Flight16Orbit")~=nil
    local ground=not orbit
    local windy=mix.Wind.Playing and mix.Gusts.Playing and mix.Wind.Volume>1 and mix.Gusts.Volume>1
    local calm=not mix.Wind.Playing and not mix.Gusts.Playing and mix.Wind.Volume==0 and mix.Gusts.Volume==0
    local ambient=mix.Radio.Playing and mix.Static.Playing and mix.Airband.Playing and mix.Radio.PlaybackLoudness+mix.Static.PlaybackLoudness+mix.Airband.PlaybackLoudness>0
    if (ground and not windy) or (orbit and not calm) or not ambient then bad+=1 end
    table.insert(rows,{camera=pair[2],time=m:GetAttribute("Playhead"),orbit=orbit,wind=mix.Wind.Volume,gust=mix.Gusts.Volume,ambient=ambient,radio=mix.Radio.Volume})
end
f("mode",8)
return {errors=bad,results=rows}
