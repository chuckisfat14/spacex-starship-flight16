--!optimize 2
-- A local audio graph for B23 and S43. Only the steady, post-impact texture
-- of a stock, non-musical sound goes into it. Nothing to upload or authorize.
local Mix={}
Mix.__index=Mix
local filter=Enum.AudioFilterType
local clamp,noise,exp=math.clamp,math.noise,math.exp
local function unit(parent,class,name,props)
    local x=Instance.new("Audio"..class)
    x.Name=name
    for key,value in props or {} do x[key]=value end
    x.Parent=parent
    return x
end
local function wire(src,dest)
    local w=Instance.new("Wire")
    w.SourceInstance=src
    w.TargetInstance=dest
    w.Parent=dest
    return dest
end
local function fx(src,class,key,props)
    return wire(src,unit(src.Parent,class,key,props))
end
local function band(src,kind,hz,q,gain)
    return fx(src,"Filter",kind.Name..hz,{FilterType=kind,Frequency=hz,Q=q or .707,Gain=gain or 0})
end
local function drive(src,amount)
    return fx(src,"Distortion","Saturation",{Level=amount})
end
local function flutter(src,freq,depth)
    return fx(src,"Tremolo","Pressure variation",{Frequency=freq,Depth=depth,Shape=.32,Duty=.48})
end
local function gain(src,key,level)
    return fx(src,"Fader",key,{Volume=level})
end
-- The loop boundaries match local level and waveform direction. Different
-- periods and start positions prevent a recurring synchronized beat.
local regions={
    NumberRange.new(.195034,.507143), NumberRange.new(.213152,.699456),
    NumberRange.new(.294059,.543719), NumberRange.new(.241542,.513152),
    NumberRange.new(.541383,.972426), NumberRange.new(.644172,1.162222)
}
local function stage(parent,name,master,ship)
    local folder=Instance.new("Folder")
    folder.Name=name folder.Parent=parent
    local s={voices={},level=0,running=false,ship=ship,phase=if ship then 31.43 else 1.26}
    local function layer(key,trim)
        return unit(folder,"Fader",key,{Volume=trim or 1})
    end
    local function voice(bus,n,seed,speed,volume)
        local region=regions[n]
        local p=unit(folder,"Player",bus.Name.." "..(#s.voices+1),{
            Asset="rbxasset://sounds/impact_water.mp3", AutoLoad=true,
            Looping=true, LoopRegion=region, PlaybackRegion=region,
            PlaybackSpeed=speed, Volume=volume
        })
        wire(p,bus)
        if ship then seed=region.Min+(seed-region.Min+.173)%(region.Max-region.Min) end
        table.insert(s.voices,{player=p,start=seed,speed=speed})
    end

    -- Low-frequency pressure. Two high passes reject infrasonic content.
    local bass=layer("Chambers",2.9)
    voice(bass,1,.382,.061,1.22)
    voice(bass,2,.298,.084,1.26)
    voice(bass,3,.465,.128,.95)
    local low=band(band(bass,filter.Highpass12dB,27),filter.Highpass12dB,33)
    low=band(low,filter.Peak,if ship then 63 else 52,2.55,7.3)
    low=drive(gain(band(low,filter.Lowpass12dB,202),"Pressure input",1.88),.281)
    s.roll=flutter(low,11,0)
    s.bass=gain(s.roll,"Rumble",0)

    -- Denser mid band keeps the thrust audible on small speakers.
    local plume=layer("Combustion",2.7)
    voice(plume,4,.302,.287,1.4)
    voice(plume,5,.694,.423,2.4)
    voice(plume,2,.485,.843,.8)
    local body=drive(gain(band(plume,filter.Highpass12dB,112),"Combustion input",1.5),.275)
    s.body=gain(band(body,filter.Lowpass12dB,7800),"Roar",0)

    -- Rapid overlapping ripples, independent of the frame rate. The slow
    -- controls below vary both modulation frequencies to avoid a rotor tone.
    local pulses=layer("Pressure fronts",2.25)
    voice(pulses,6,.689,.24,5.6)
    voice(pulses,2,.22,.16,1.3)
    s.pulse=flutter(drive(band(pulses,filter.Highpass12dB,66),.64),16.2,.64)
    s.breakup=flutter(s.pulse,12.3,.42)
    s.crackle=gain(band(s.breakup,filter.Lowpass12dB,1930),"Crackle",0)
    local edge=layer("Jet edges",2.25)
    voice(edge,5,.75,1.11,3.9)
    voice(edge,6,.892,1.43,4.2)
    local high=band(band(drive(edge,.48),filter.Highpass12dB,1060),filter.Lowpass12dB,6300)
    s.fizz=flutter(high,17,.91)
    s.grit=gain(s.fizz,"Tearing",0)

    local sum=layer("Summing",.812)
    for _,out in {s.bass,s.body,s.crackle,s.grit} do wire(out,sum) end
    s.weight=band(sum,filter.Peak,207,1.5,2.8)
    s.carry=band(s.weight,filter.Peak,51,2.7,0)
    -- Round the highest pressure peaks before the distance fader. This
    -- keeps distant engines quiet even when both stages are firing.
    local pressure=gain(drive(s.carry,.041),"Headroom",1.17)
    s.out=gain(pressure,"Thrust",0)
    wire(s.out,master)
    return s
end

function Mix.new(testing)
    local folder=Instance.new("Folder")
    folder.Name="Flight 16 engines"
    local limiter=unit(folder,"Limiter","Peak ceiling",{MaxLevel=-1.8,Release=.010})
    -- Studio checks observe the signal before this final, independent mute.
    local monitor=gain(limiter,"Mission",1)
    local output=gain(monitor,"Output",if testing then 0 else 1)
    local self=setmetatable({folder=folder,monitor=monitor},Mix)
    self.b=stage(folder,"B23",limiter,false)
    self.s=stage(folder,"S43",limiter,true)
    if testing then
        fx(monitor,"Analyzer","Meter",{WindowSize=Enum.AudioWindowSize.Large})
    end
    wire(output,unit(folder,"DeviceOutput","Speakers"))
    folder.Parent=game:GetService("SoundService")
    return self
end
function Mix:mute(value)
    self.monitor.Volume=if value then 0 else 1
end
local function stop(s)
    if not s.running then return end
    s.out.Volume=0 s.level=0 s.running=false
    for _,v in s.voices do v.player:Stop() end
end
function Mix:stop()
    stop(self.b) stop(self.s)
end
local function throttle(s,power,throttle,distance,gainAtEar,dt,rate)
    if gainAtEar<=0 then stop(s) return end
    local tau=if power>s.level then .052 else .09
    s.level+=(power-s.level)*(1-exp(-dt/tau))
    if power==0 and s.level<.001 then stop(s) return end
    if power>0 then
        s.distance=distance s.atEar=gainAtEar s.throttle=throttle
    elseif not s.running then return end
    local far=clamp((s.distance-90)/425,0,1)
    far=far*far*(3-2*far)
    local u=s.throttle
    s.phase+=dt*rate
    local t=s.phase
    local function vary(freq,seed)
        return clamp(noise(t*freq,seed,.372)*2,-1,1)
    end
    -- Distance attenuation follows the stage, separate from playback pitch.
    -- The close sound has a dense, broad roar. Distant shots retain the
    -- irregular crackle and low rolling energy as the continuous edge falls.
    s.out.Volume=s.level*s.atEar
    -- Random pressure fronts excite the crackle and high tearing band
    -- together. Offset the low roar so they never cut out the whole motor.
    local front=clamp(.55+.81*vary(14.7,41)+.63*vary(25.9,46),0,1.42)
    s.bass.Volume=(.435-.095*far)*(1.08-.08*u)*(.994+.15*vary(5.8,61)+.49*far*vary(6.7,23))
    s.body.Volume=(.239-.183*far)*(.71+.29*u)*(.94+.215*vary(5.4,9))
    s.crackle.Volume=(.43-.042*far)*(.7+.3*u)*(.48+.7*front)
    s.grit.Volume=(.36-.183*far)*(.48+.52*u)*(.49+.86*front+.16*vary(13.3,91))
    s.weight.Gain=2.8*(1-far)
    s.carry.Gain=3.1*far
    s.roll.Depth=.028*far
    s.roll.Frequency=11+4.7*vary(9,1)
    s.pulse.Frequency=15+4.9*vary(12,2)
    s.breakup.Frequency=12+6*vary(10,3)
    s.fizz.Frequency=16+3.9*vary(16,4)
    local pitch=rate*(if s.ship then 1.16 else 1)*(.78+.22*u)
    for i,v in s.voices do
        local p=v.player
        if p.IsReady then
            local speed=v.speed*pitch*(1+.029*vary(.71+i*.019,i+9)+.012*vary(3.3,i+23))
            if math.abs(p.PlaybackSpeed-speed)>.001*speed then p.PlaybackSpeed=speed end
            if not p.IsPlaying then
                p.TimePosition=v.start
                p:Play()
            end
        end
    end
    s.running=true
end
function Mix:step(dt,rate,bPower,bThrottle,bDistance,bGain,sPower,sThrottle,sDistance,sGain)
    throttle(self.b,bPower,bThrottle,bDistance,bGain,dt,rate)
    throttle(self.s,sPower,sThrottle,sDistance,sGain,dt,rate)
end
return Mix
