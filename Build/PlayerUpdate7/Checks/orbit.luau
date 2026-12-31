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
local engines=game.SoundService["Flight 16 engines"]
local r={samples={},bad=0,air=0,space=0,actual=0}
local test=Instance.new("Sound")
test.Name="Silent QA voice"
test.Volume=.68 test.Parent=root
local stream=Instance.new("AudioPlayer")
stream.Name="Silent QA stream"
stream.Volume=.87 stream.Parent=root
local added
f("mode",8) f("speed",1)
for _,p in {{22,4},{43.3,4},{46.7,4},{67.4,4},{71,3},{73.3,4},{74,4,true},{86.4,6},{103,4},{103,3},{130,4},{169,0},{181.6,4},{190.1,4},{193,4},{215,4},{225,0},{67.5,4},{-6,0}} do
    f("seek",p[1]) f("angle",p[2])
    if p[3] then f("pause") end
    task.wait(.41)
    local space=workspace:FindFirstChild("Flight16Orbit")~=nil
    if space and not added then
        added=Instance.new("Sound") added.Parent=root
        stream.Volume=.71
        task.wait(.095)
    end
    local all,n,signal=0,0,0
    for _,sound in mix:GetChildren() do
        if sound:IsA("Sound") then
            all+=1
            if sound.Playing then n+=1 end
            signal+=sound.Volume
        end
    end
    local c=0 local muted=0
    for _,snd in pl.Character:GetDescendants() do
        if snd:IsA("Sound") then
            c+=1
            if snd.SoundGroup and snd.SoundGroup.Volume==0 then muted+=1 end
        elseif snd:IsA("AudioPlayer") then
            c+=1
            if snd.Volume==0 then muted+=1 end
        end
    end
    r.actual=math.max(r.actual,c-2-(if added then 1 else 0))
    local running=0
    for _,v in engines:GetDescendants() do
        if v:IsA("AudioPlayer") and v.IsPlaying then running+=1 end
    end
    if space then
        if running>0 or engines.Mission.Volume~=0 or engines.Meter.PeakLevel>.001 then r.bad+=1 end
        r.space+=1
        if n~=0 or muted~=c or signal~=0 or stream.Volume~=0 then r.bad+=1 end
    else
        r.air+=1
        if test.SoundGroup or stream.Volume==0 or mix:FindFirstChild("Wind") or mix:FindFirstChild("Gusts") or mix:FindFirstChild("Reentry") or (added and added.SoundGroup) then r.bad+=1 end
    end
    table.insert(r.samples,{t=p[1],cam=p[2],orbit=space,all=all,on=n,gain=signal,characters=c,gated=muted,stream=stream.Volume,ship=engines.S43.Thrust.Volume,engines=running,meter=engines.Meter.PeakLevel})
end
test:Destroy() stream:Destroy()
if added then added:Destroy() end
return r
