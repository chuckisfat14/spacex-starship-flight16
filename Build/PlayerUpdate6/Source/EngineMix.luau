--!optimize 2
-- Four full-length 48 kHz loops. ReplicatedStorage holds the actual asset
-- references so the place and its imported sounds travel together.
local bank=game:GetService("ReplicatedStorage"):WaitForChild("EngineRecordings")
local Mix={}
Mix.__index=Mix
local clamp,exp=math.clamp,math.exp
local function audio(parent,kind,key,props)
    local instance=Instance.new("Audio"..kind)
    instance.Name=key
    for k,v in props or {} do instance[k]=v end
    instance.Parent=parent
    return instance
end
local function wire(src,dest)
    local w=Instance.new("Wire")
    w.SourceInstance=src
    w.TargetInstance=dest
    w.Parent=dest
    return dest
end
local function stage(parent,name,master,core,edge)
    local folder=Instance.new("Folder")
    folder.Name=name
    folder.Parent=parent
    local out=audio(folder,"Fader","Thrust",{Volume=0})
    wire(out,master)
    local function voice(key)
        local player=audio(folder,"Player",key,{
            Asset=bank:WaitForChild(key).SoundId,AutoLoad=true,Looping=true,Volume=0
        })
        wire(player,out)
        return player
    end
    return {core=voice(core),edge=voice(edge),out=out,level=0,running=false,
        blend=0,ship=name=="S43",throttle=0,far=0}
end
function Mix.new(testing)
    local folder=Instance.new("Folder")
    folder.Name="Flight 16 engines"
    local limiter=audio(folder,"Limiter","Peak ceiling",{MaxLevel=-1.8,Release=.035})
    local monitor=wire(limiter,audio(folder,"Fader","Mission",{Volume=1}))
    local output=wire(monitor,audio(folder,"Fader","Output",{Volume=if testing then 0 else 1}))
    local self=setmetatable({folder=folder,monitor=monitor},Mix)
    self.b=stage(folder,"B23",limiter,"10-Ground-Shaker","07-Thirty-Three")
    self.s=stage(folder,"S43",limiter,"01-Flame-Trench","03-Shock-Front")
    if testing then
        wire(monitor,audio(folder,"Analyzer","Meter",{WindowSize=Enum.AudioWindowSize.Large}))
    end
    wire(output,audio(folder,"DeviceOutput","Speakers"))
    folder.Parent=game:GetService("SoundService")
    task.delay(25,function()
        if not folder.Parent then return end
        for _,s in {self.b,self.s} do
            for _,p in {s.core,s.edge} do
                if not p.IsReady then warn("F16 engine audio unavailable",p.Name,p.Asset) end
            end
        end
    end)
    return self
end
function Mix:mute(value)
    self.monitor.Volume=if value then 0 else 1
end
local function stop(s)
    if not s.running then return end
    s.out.Volume=0
    s.running=false
    s.level=0
    s.core:Stop()
    s.edge:Stop()
end
function Mix:stop()
    stop(self.b)
    stop(self.s)
end
local function play(player,volume,pitch)
    if not player.IsReady then return end
    if math.abs(player.PlaybackSpeed-pitch)>.001 then player.PlaybackSpeed=pitch end
    player.Volume=volume
    if not player.IsPlaying then player:Play() end
end
local function throttle(s,power,thrust,distance,gain,dt,rate)
    if gain<=0 then stop(s) return end
    if power<=0 and not s.running then return end
    local tau=if power>s.level then .055 else .068
    s.level+=(power-s.level)*(1-exp(-dt/tau))
    if power<=0 and s.level<.001 then stop(s) return end
    if power>0 then
        local far=clamp((distance-90)/425,0,1)
        s.far=far*far*(3-2*far)
        s.throttle=clamp(thrust,0,1)
    end
    -- Equal-power crossfade. Full thrust brings out the sharp pressure
    -- fronts. From a distance, the crackle carries over the rolling bass.
    local desired=(if s.ship then .20 else .32)+.16*s.throttle+.33*s.far
    if not s.core.IsReady then desired=1 elseif not s.edge.IsReady then desired=0 end
    s.blend=if s.running then s.blend+(desired-s.blend)*(1-exp(-dt/.105)) else desired
    local a=s.blend*math.pi*.5
    local pitch=rate*(.91+.09*s.throttle)
    play(s.core,math.cos(a),pitch)
    play(s.edge,math.sin(a),pitch)
    s.out.Volume=1.26*s.level*gain
    s.running=true
end
function Mix:step(dt,rate,bPower,bThrottle,bDistance,bGain,sPower,sThrottle,sDistance,sGain)
    throttle(self.b,bPower,bThrottle,bDistance,bGain,dt,rate)
    throttle(self.s,sPower,sThrottle,sDistance,sGain,dt,rate)
end
return Mix
