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
f("mode",8) f("angle",0) f("seek",-4.4)
local x,zero,wraps,maxT,minT,minNoise,maxAmp,n=nil,0,0,0,4,5000,0,0
local top=0 local low=100
local start=os.clock()
repeat
    task.wait(.05)
    local t=m:GetAttribute("Playhead")
    if t>=-.44 and t<16.4 then
        local bank=mix["B23 roar"] local pos=bank.TimePosition
        local noise=bank.PlaybackLoudness+mix["B23 foundation"].PlaybackLoudness+mix["B23 breakup"].PlaybackLoudness
        minNoise=math.min(minNoise,noise)
        if not bank.Playing or noise<1 then zero+=1 end
        if x and pos<x then wraps+=1 end
        n+=1 maxT=math.max(maxT,pos) minT=math.min(minT,pos) x=pos
        top=math.max(top,bank.Volume) low=math.min(low,bank.Volume)
        maxAmp=math.max(maxAmp,m:GetAttribute("ShakeLimit"))
    end
until t>=16.5 or os.clock()-start>27
return {samples=n,mute=mix.Volume,minPosition=minT,maxPosition=maxT,vibration=maxAmp,floor=minNoise,silent=zero,wraps=wraps,peakGain=top,minGain=low}
