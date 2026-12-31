-- Studio-only, in a muted --test place. The meter is upstream of the mute.
local m=workspace.FlightPlayback
local run=game:GetService("RunService")
local service=game.SoundService
local mix=service["Flight 16 mix"]
local bus=service["Flight 16 engines"]
local meter=bus.Meter
local bank=game.ReplicatedStorage.EngineRecordings
assert(run:IsStudio() and run:IsClient() and game.PlaceId==0 and game.ReplicatedStorage.SilentTest.Value)
assert(m:GetAttribute("Version")=="PublishHD-7.1" and mix.Volume==0 and bus.Output.Volume==0)
local function f(...) m.Director:Fire(...) end
local answer={clips={},samples={},issues={}}
local function check(ok,msg) if not ok then table.insert(answer.issues,msg) end end
for _,name in {"Wind","Gusts","Reentry"} do check(not mix:FindFirstChild(name),name) end
local names={B23={"10-Ground-Shaker","07-Thirty-Three"},S43={"01-Flame-Trench","03-Shock-Front"}}
local players=0
for _,v in bus:GetDescendants() do
    if v:IsA("AudioPlayer") then
        local k=v.Parent.Name
        players+=1
        check(table.find(names[k],v.Name)~=nil and bank[v.Name].SoundId==v.Asset,v.Name.." assignment")
        check(v.Looping and v.IsReady and math.abs(v.TimeLength-12)<.2,v.Name.." readiness")
        answer.clips[v.Name]={stage=k,asset=v.Asset,length=v.TimeLength,ready=v.IsReady}
    end
end
check(players==4,"player count")
local function sample(label,k,seconds)
    task.wait(.5)
    local a=bus[k][names[k][1]]
    local b=bus[k][names[k][2]]
    local sum,min,peak,count=0,10,0,0
    local untilTime=os.clock()+seconds
    local both=true
    repeat
        run.Heartbeat:Wait()
        count+=1
        local level=meter.RmsLevel
        min=math.min(min,level)
        sum+=level^2
        peak=math.max(peak,meter.PeakLevel)
        both=both and a.IsPlaying and b.IsPlaying
    until os.clock()>=untilTime
    answer.samples[label]={rms=math.sqrt(sum/count),low=min,peak=peak,frames=count,both=both,
        power=bus[k].Thrust.Volume,core=a.Volume,edge=b.Volume,pitch=a.PlaybackSpeed}
    check(both and a.Volume>.035 and b.Volume>.035 and min>.0001,label.." signal")
end
f("mode",8) f("speed",1) f("seek",.25) f("angle",1)
sample("liftoff","B23",12.64)
f("audio") task.wait(.32)
check(bus.Mission.Volume==0 and meter.PeakLevel<.001,"mute")
f("audio") task.wait(.25)
check(meter.RmsLevel>.001,"unmute")
f("pause") task.wait(.25)
check(meter.PeakLevel<.001,"pause")
f("seek",29.3) f("angle",4)
sample("ascent","S43",1)
f("seek",52) f("angle",4) task.wait(.48)
check(bus.Mission.Volume==0 and meter.PeakLevel<.001,"orbit")
for _,v in bus:GetDescendants() do if v:IsA("AudioPlayer") then check(not v.IsPlaying,v.Name.." orbit") end end
f("angle",1) f("seek",56)
sample("boosterCatch","B23",.6)
f("angle",4) f("seek",218)
sample("shipCatch","S43",.6)
f("seek",233) task.wait(.84)
check(meter.PeakLevel<.001,"cutoff")
f("pause")
return answer
