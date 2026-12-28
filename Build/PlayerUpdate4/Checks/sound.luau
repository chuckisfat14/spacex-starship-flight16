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
local bed=mix["Continuous thrust"]
assert(bed.Volume==0)
local r={forbidden={},checks={},bLoops=0,sLoops=0,badSpikes=0,frames=0,missing=0,touches=0}
local function inspect()
    local b,s=0,0
    for _,snd in mix:GetChildren() do
        if not snd:IsA("Sound") then continue end
        local id=snd.SoundId
        if id:find("jump_land") or (id:find("impact_explosion") and (snd.Looped or snd.Name~="Sonic report")) then
            table.insert(r.forbidden,snd.Name)
        end
        if snd.SoundGroup==bed and snd.IsLoaded and snd.Looped and snd.TimeLength>9 then
            if snd.Name:sub(1,3)=="B23" then b+=1 end
            if snd.Name:sub(1,3)=="S43" then s+=1 end
        end
    end
    r.bLoops=b r.sLoops=s
end
f("mode",8) f("speed",1) f("angle",1) f("seek",.4) task.wait(.36)
inspect()
local listener=game:GetService("RunService").RenderStepped:Connect(function()
    r.frames+=1
    for _,snd in mix:GetChildren() do
        if snd:IsA("Sound") and snd.Playing and (snd.SoundId:find("jump_land") or snd.SoundId:find("impact_explosion")) then
            r.badSpikes+=1
        end
    end
end)
local sec=os.clock()
local l=mix["B23 roar"]
local pos=l.TimePosition
local low,high=10,0
while os.clock()-sec<3.72 do
    task.wait()
    if not l.Playing then r.missing+=1 end
    low=math.min(low,l.Volume)
    high=math.max(high,l.Volume)
end
r.start=pos r.finish=l.TimePosition r.low=low r.high=high
for _,p in {{20.32,1},{28,4},{46.77,1},{64.01,1,true},{83.21,1,true},{97.48,1,true},{101.15,1,true},{108.6,1,true},{116.86,1,true},{122.1,1,true},{123.9,1,true},{214.14,4},{220,4},{232,4,true},{245.97,4,true},{250.13,4,true}} do
    f('angle',p[2]) f('seek',p[1]-.11)
    task.wait(.41)
    if p[3] then r.touches+=1 end
    table.insert(r.checks,{t=p[1],b=l.Volume,ship=mix["S43 bell"].Volume,thrust=m:GetAttribute("EngineS")})
end
listener:Disconnect()
f("mode",1) task.wait(.2)
r.impacts=0
for _,snd in mix:GetChildren() do
    if snd.Name=="Impact" and not snd.Looped then r.impacts+=1 end
end
f("mode",8) f("pause")
return r
