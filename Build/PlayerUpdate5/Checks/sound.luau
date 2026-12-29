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
local meter=bus.Meter
assert(bus.Output.Volume==0)
local r={forbidden=0,probes={},contacts={},voices=0}
for _,snd in bus:GetDescendants() do
    if snd:IsA("AudioPlayer") then
        if not snd.IsReady or not snd.Looping or snd.Asset~="rbxasset://sounds/impact_water.mp3" or snd.PlaybackRegion.Min<.18 then r.forbidden+=1 end
        r.voices+=1
    end
end
for _,snd in mix:GetDescendants() do
    if snd:IsA("Sound") and (snd.Name:match("^B23") or snd.Name:match("^S43") or snd.SoundId:find("jump_land") or (snd.SoundId:find("impact_explosion") and snd.Looped)) then r.forbidden+=1 end
end
local function db(x) return math.round(200*math.log10(math.max(x,1e-6)))*.1 end
local function capture(k,duration,stage)
    local tick=os.clock()
    local peak=0 local sum=0 local frames=0 local levels={}
    local missing=0 local bounds=0
    local bass=0 local mid=0 local hi=0 local all=0
    local ch=bus[stage]
    local players={}
    local edgePower,bodyPower=0,0
    for _,v in ch:GetChildren() do if v:IsA("AudioPlayer") then table.insert(players,v) end end
    local lowest=1e6 local highest=0 local maxSpike=0 local last=0
    repeat
        game:GetService("RunService").Heartbeat:Wait()
        frames+=1
        edgePower+=ch.Crackle.Volume^2
        bodyPower+=ch.Roar.Volume^2
        local rms=meter.RmsLevel
        if rms<=.0001 then missing+=1 end
        local level=db(rms)
        if last~=0 then maxSpike=math.max(maxSpike,level-last) end
        last=level
        sum+=rms*rms
        peak=math.max(peak,meter.PeakLevel)
        table.insert(levels,level)
        for _,v in players do
            if not v.IsPlaying then missing+=1 end
            if v.TimePosition<v.LoopRegion.Min-.004 or v.TimePosition>v.LoopRegion.Max+.004 then bounds+=1 end
        end
        local s=meter:GetSpectrum()
        for i,p in s do
            local hz=(i-1)*24000/#s
            all+=p*p
            if hz>=34 and hz<160 then bass+=p*p elseif hz>=160 and hz<1200 then mid+=p*p elseif hz>=1200 then hi+=p*p end
        end
        local d=m:GetAttribute("SoundDistance")
        lowest=math.min(lowest,d) highest=math.max(highest,d)
    until os.clock()-tick>=duration
    table.sort(levels)
    r.probes[k]={peak=db(peak),rms=db(math.sqrt(sum/frames)),p05=levels[math.ceil(frames*.05)],p95=levels[math.ceil(frames*.95)],
        missing=missing,bounds=bounds,frames=frames,spike=maxSpike,bass=bass/math.max(all,1e-10),mid=mid/math.max(all,1e-10),hi=hi/math.max(all,1e-10),
        low=lowest,high=highest,level=ch.Thrust.Volume,crackle=math.sqrt(edgePower/frames),body=math.sqrt(bodyPower/frames)}
end
f("mode",8) f("speed",1) f("seek",.2) f("angle",1) f("free")
local function frame(distance)
    local aspect=cam.ViewportSize.X/math.max(1,cam.ViewportSize.Y)
    local radius=124.4*3.5*1.521*math.max(1,.72/math.max(.25,aspect))
    local offset=Vector3.new(math.sin(-.68),0,math.cos(-.68))*radius
    f("free") f("free")
    f("framing",{0,-.12/.00535,0,Vector3.new(distance*3.5,-62.2*3.5,0)-offset})
    task.wait(.48)
end
frame(40) capture("near",6.6,"B23")
frame(540) capture("far",3.6,"B23")
f("audio") task.wait(.31) r.muted=meter.PeakLevel r.muteGain=bus.Mission.Volume
f("audio") task.wait(.29) r.unmuted=meter.RmsLevel
f("pause") task.wait(.25) r.pause=meter.PeakLevel
f("seek",26) f("angle",4) task.wait(.32) capture("ship",2.05,"S43")
for _,t in {64.01,83.21,97.48,101.15,108.6,116.86,122.1,123.9,232,245.97,250.13} do
    f("angle",if t<200 then 1 else 4) f("seek",t-.1)
    task.wait(.4)
    local hits=0
    for _,s in mix:GetChildren() do
        if s:IsA("Sound") and s.Playing and (s.SoundId:find("jump_land") or s.SoundId:find("impact_explosion")) then hits+=1 end
    end
    table.insert(r.contacts,{time=t,hits=hits})
end
f("mode",1) task.wait(.24)
r.impacts=0
for _,snd in mix:GetChildren() do
    if snd.Name=="Impact" and not snd.Looped then r.impacts+=1 end
end
f("mode",8) f("pause")
return r
