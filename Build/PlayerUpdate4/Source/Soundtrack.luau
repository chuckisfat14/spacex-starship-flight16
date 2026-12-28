-- Built-in Player assets. Keep distance gain outside the envelopes so a
-- camera cut cannot carry close-up audio to the other side of Starbase.
local F=require(script.Parent.Flight)
local R=require(script.Parent.Recovery)
local service=game:GetService("SoundService")
local preload=game:GetService("ContentProvider")
local player=game:GetService("Players").LocalPlayer
local S={}
S.__index=S
local E,abs,sin=F.ease,math.abs,math.sin
local clamp=math.clamp
local function gate(t,a,b,c,d)
    return E(t,a,b)*(1-E(t,c,d))
end
local impact="impact_explosion_03.mp3"
local air="action_falling.ogg"
local spray="impact_water.mp3"
local vent="action_swim.mp3"

local function sound(self,name,file,low,mid,high)
    local s=Instance.new("Sound")
    s.Name=name
    s.SoundId="rbxasset://sounds/"..file
    s.SoundGroup=self.group s.Volume=0
    local eq=Instance.new("EqualizerSoundEffect")
    eq.LowGain=low eq.MidGain=mid eq.HighGain=high eq.Parent=s
    s.Parent=self.group
    table.insert(self.assets,s)
    return s
end

function S.new(_,mute)
    local group=Instance.new("SoundGroup")
    group.Name="Flight 16 mix"
    group.Volume=if mute then 0 else 1
    group.Parent=service
    local comp=Instance.new("CompressorSoundEffect")
    comp.Attack=.001 comp.Release=.11 comp.Ratio=14 comp.Threshold=-5
    comp.Parent=group
    local self=setmetatable({muted=mute,vacuum=false,group=group,loops={},cues={},assets={},now=0},S)
    -- The seamless ten-second air sample is much quieter than the former
    -- short impacts. Restore 30 dB on just the new layers, before the
    -- existing master compressor. The other sources retain their old gain.
    local bed=Instance.new("SoundGroup")
    bed.Name="Continuous thrust"
    bed.Volume=if mute then 0 else 10
    bed.Parent=group
    self.bed=bed
    local trim=Instance.new("EqualizerSoundEffect")
    trim.LowGain=10 trim.MidGain=10 trim.HighGain=10
    trim.Parent=bed
    local function loop(name,file,lo,mid,hi,a,b,start)
        local s=sound(self,name,file,lo,mid,hi)
        s.Looped=true
        if a then
            s.PlaybackRegionsEnabled=true
            s.PlaybackRegion=NumberRange.new(a,b)
            s.LoopRegion=s.PlaybackRegion
        end
        self.loops[name]={s=s,seed=start or 0,level=0}
        return s
    end
    local function flow(name,low,mid,high,seed)
        local s=loop(name,air,low,mid,high,nil,nil,seed)
        s.SoundGroup=bed
    end
    loop("Radio",air,-15,5,9,nil,nil,3.17)
    loop("Static",air,-23,3,9,nil,nil,7.64)
    -- Air is concentrated below 500 Hz. A separately high-passed band
    -- retains audible radio hiss on small speakers even during coasts.
    loop("Airband",vent,-36,-16,7,.2780045,4.4254195,1.54)
    loop("Wind",air,7,5,-5,nil,nil,.86)
    loop("Gusts",air,9,3,-9,nil,nil,5.72)
    loop("Venting",vent,-4,3,6,.195374,4.333333,2.24)
    loop("Water curtain",vent,3,3,1,.3239456,2.0225397,.74)
    -- Independent offsets and playback rates spread the old engine energy
    -- across the low rumble, body and high-frequency exhaust bands.
    flow("B23 foundation",5.4,.8,0,3.27)
    flow("B23 roar",2.3,1.9,0,6.18)
    flow("B23 body",-4.2,-3.6,0,1.53)
    flow("B23 exhaust",-7.8,-2.1,4,7.23)
    flow("B23 core",-15.5,8.7,9.1,4.47)
    flow("B23 shear",-3.1,5,-3,8.32)
    loop("B23 jets",air,-3,4,1,nil,nil,4.64)
    flow("S43 bell",2.9,-2,0,5.22)
    flow("S43 plume",1.5,-2.8,0,2.39)
    flow("S43 body",-8.3,-2.2,.1,8.87)
    flow("S43 exhaust",-4,8.1,10,1.04)
    flow("S43 core",-16.8,7.2,10,6.81)
    flow("S43 shear",-1.8,4.1,8.2,3.71)
    loop("S43 turbopumps",air,-12,4,3,nil,nil,1.34)
    loop("S43 gas",vent,0,2,-1,.2780045,4.4254195,.986)
    flow("Crawler",3,-12,-21,4.09)
    flow("Reentry",0,-3,-8,2.78)
    flow("Aftershock",4,-4,-8,7.48)
    self:scene()
    task.spawn(function() pcall(function() preload:PreloadAsync(self.assets) end) end)
    return self
end
function S:scene()
    -- Replace only discrete events. Keep the listener ambience and mixer
    -- alive when changing scenarios, including an already muted session.
    for _,x in self.cues do x.s:Destroy() end
    table.clear(self.cues)
    table.clear(self.assets)
    for _,v in self.loops do table.insert(self.assets,v.s) end
    -- A cue belongs to a moving stage, a fixed point of impact or the pad.
    local function hit(name,time,file,rate,level,low,mid,high,origin)
        local s=sound(self,name,file,low,mid,high)
        table.insert(self.cues,{s=s,at=time,rate=rate,volume=level,origin=origin})
    end
    -- Contact with the arms, mount or transport cradle is silent.
    -- Only destructive events receive an impact, never an engine start.
    for _,ev in F.events do
        local h=ev.time
        if ev.collapse then
            hit("Tower impact",h+.24,impact,.62,.93,1,1,-2,ev.point)
            hit("Structure",h+2.71,impact,.88,.48,-2,3,2,ev.point)
        else
            hit("Tower scrape",h,impact,.84,.21,0,-5,-14,ev.point)
        end
    end
    if F.graze then return end
    hit("Preflow",-9.17,spray,.7,.34,-2,1,1)
    if F.recovery then
        -- The single reentry sonic boom is independent of engine ignition.
        hit("Sonic report",202.51,impact,.69,.46,2,1,-6,"S")
    else
        for _,k in {"B","S"} do
            local h,origin=F.hit[k],F.contact[k]
            hit("Impact",h+.014,impact,.71,.86,1,0,1,origin)
            hit("Debris",h+.36,impact,1.41,.39,-3,3,1,origin)
            hit("Rebound",h+.61,impact,.94,.33,2,1,-3,origin)
        end
    end
end
function S:mute(b)
    self.muted=b
    self.group.Volume=if b or self.vacuum then 0 else 1
    self.bed.Volume=if b or self.vacuum then 0 else 10
end
local function mix(self,name,volume,rate,dt,gain)
    local l=self.loops[name]
    local s=l.s
    local a=if volume>l.level then .073 else .137
    local nextLevel=l.level+(volume-l.level)*(1-math.exp(-dt/a))
    if gain==0 or (nextLevel<.0008 and volume<.0008) then
        if s.Playing then s:Stop() end
        l.level=0 s.Volume=0
        return
    end
    l.level=nextLevel
    if not s.IsLoaded then return end
    if abs(s.PlaybackSpeed-rate)>.0015 then s.PlaybackSpeed=rate end
    s.Volume=clamp(nextLevel*(gain or 1),0,10)
    if not s.Playing then
        s.TimePosition=l.seed
        s:Play()
    end
end
-- Distances are in metres. Half level at 'radius', then taper to an
-- exact zero instead of leaving a fixed background level across the map.
local function fall(distance,radius,reach)
    if distance>=reach then return 0 end
    return (1-E(distance,reach*.65,reach))/(1+(distance/radius)^2)
end
local function range(eye,point)
    return (eye-point).Magnitude/F.k
end
local function stageRange(eye,k,t)
    if not F.visible(k) or (F.recovery and R.hidden(k,t)) then return math.huge end
    if t>=F.hit[k] then return range(eye,F.contact[k]) end
    -- The idle hiss follows the full stack, including an upper-stage rider.
    local foot,center=F.pose(k,t)
    local offset=eye-center.Position
    local half=(foot.Position-center.Position).Magnitude
    local axis=center.UpVector
    return (offset-axis*clamp(offset:Dot(axis),-half,half)).Magnitude/F.k
end
local function engine(load,count)
    if load<=0 then return 0 end
    local relative=load/count
    local peak=load/33
    return .58*relative^.52+.42*peak^.39
end
local mount=Vector3.new(0,10.02,117.25)
function S:step(t,playing,dt,state,b,bp,bd,s,sp,sd)
    -- Gate the whole bus on the first frame of the orbital view. Stop
    -- looping sources and one-shots as well, so nothing can leak through
    -- a mute toggle or resume as a stale tail when the ground view returns.
    if state.inOrbit then
        if not self.vacuum then
            self.vacuum=true
            self:mute(self.muted)
            for _,snd in self.assets do
                snd.Volume=0
                if snd.Playing then snd:Stop() end
            end
            for _,v in self.loops do v.level=0 end
        end
        return
    elseif self.vacuum then
        self.vacuum=false
        self:mute(self.muted)
    end
    dt=clamp(dt,0,.15)
    self.now+=dt
    local now=self.now
    local active=if playing then 1 else 0
    local clock=if state.walk then now else t
    local ch=state.walk and player.Character
    local root=ch and ch:FindFirstChild("HumanoidRootPart")
    local listener=if root then root.Position else workspace.CurrentCamera.CFrame.Position
    local padDist=range(listener,mount)
    local bDist=stageRange(listener,"B",t)
    local sDist=stageRange(listener,"S",t)
    local nearPad=fall(padDist,155,780)
    local nearHull=fall(math.min(bDist,sDist),125,780)
    local bg=fall(if b>0 then bd else bDist,310,2100)
    local sg=fall(if s>0 then sd else sDist,310,2100)
    local rate=.6+.4*state.speed
    local booster=engine(b,33)
    local ship=engine(s,6)
    local pad=if F.graze or state.wreck then 0 else 1-E(t,-2.36,-.16)
    local climb=gate(t,-1.2,6,38,44)
    local glide=if F.recovery then gate(t,35,46,57,64.31)+gate(t,184,194,217,231.85) else gate(t,27,38,F.hit.S,F.hit.S+2)
    local fly=if root and state.fly then E(root.AssemblyLinearVelocity.Magnitude,5,105) else 0
    local rush=math.max(fly,clamp((climb+glide)*active,0,1)*nearHull)
    local gust=.83+.13*sin(now*1.15)+.09*sin(now*.48+.7)+.04*math.noise(now*.7,1.1)
    -- Lower the entire noise bed, including pad steam and engine hiss.
    -- Only a faint breeze follows the listener far from any hardware.
    local duck=1-.55*clamp(booster*bg+ship*sg,0,1)
    local hiss=.0736*(1-.45*pad)*duck -- v3 static gain x 1.15
    mix(self,"Radio",8.4*hiss,2.31+.068*sin(now*.54),dt,nearHull)
    mix(self,"Static",6.7*hiss,3.31+.091*sin(now*1.89),dt,nearHull)
    mix(self,"Airband",3.76*hiss,1.78+.052*sin(now*1.29+.21),dt,nearHull)
    mix(self,"Wind",(.26+.44*rush)*gust*duck,.72+.52*rush+.05*sin(now*.57),dt)
    mix(self,"Gusts",(.22+.34*rush)*(1.54-.67*gust)*duck,.49+.32*rush+.1*gust,dt)
    local flush=if F.recovery then gate(t,59.53,62,64,68.5)+gate(t,230,231,233,237.76) else 0
    local water=if F.graze then 0 else gate(t,-9.84,-4,1.63,5.23)+flush
    mix(self,"Venting",(.32*pad+active*(.21*water+.52*gate(t,84,86,95,98)))*duck,.94+.33*water,dt,nearPad)
    mix(self,"Water curtain",active*water*.74*duck,.62+.12*gust,dt,nearPad)
    -- Throttle changes pitch and timbre independently of the number of
    -- nozzles. Retain the bass as the outer ring shuts off, soften gas hiss.
    local launch=gate(t,-2.39,-.52,3.8,9)
    local boost=if F.recovery then gate(t,19.98,20.41,27.6,28.18) else 0
    local roar=booster*(1+.33*launch)
    local wobble=.025*math.noise(4.2*clock,3.1)+.017*sin(2.8*clock)
    mix(self,"B23 foundation",roar*1.12,(.41+.21*bp-.061*launch+wobble)*.145*rate,dt,bg)
    mix(self,"B23 roar",roar*1.68,(.7+.38*bp+.095*boost-wobble)*.159*rate,dt,bg)
    mix(self,"B23 body",roar*(.42+.56*bp),(.91+.67*bp+.24*boost+wobble*2)*.224*rate,dt,bg)
    mix(self,"B23 exhaust",roar,(.42+.32*bp+wobble)*rate,dt,bg)
    mix(self,"B23 core",roar,(.95+.56*bp-wobble)*rate,dt,bg)
    mix(self,"B23 shear",roar*.7,(2.4+.81*bp+wobble)*rate,dt,bg)
    mix(self,"B23 jets",booster*(.78+1.43*bp),(.87+.86*bp-wobble)*rate,dt,bg)
    mix(self,"S43 bell",ship*1.96,(.57+.21*sp+wobble)*.137*rate,dt,sg)
    mix(self,"S43 plume",ship*(.8+.73*sp),(1.07+.442*sp-wobble)*.16*rate,dt,sg)
    mix(self,"S43 body",ship,(.318+.173*sp+wobble)*rate,dt,sg)
    mix(self,"S43 exhaust",ship,(.63+.26*sp-wobble)*rate,dt,sg)
    mix(self,"S43 core",ship,(1.16+.38*sp+wobble)*rate,dt,sg)
    mix(self,"S43 shear",ship*.6,(2.15+.683*sp-wobble)*rate,dt,sg)
    mix(self,"S43 turbopumps",ship*(.64+1.27*sp),(1.74+.97*sp+wobble)*rate,dt,sg)
    mix(self,"S43 gas",ship*1.27,(.73+.53*sp)*rate,dt,sg)
    local transport=if F.recovery then gate(t,91,96,108,111)*.42+gate(t,112,117,168,172) else 0
    mix(self,"Crawler",active*transport*.175,(.32+.054*transport+.019*sin(t*3.75))*.28*rate,dt,fall(bDist,170,900))
    mix(self,"Reentry",if F.recovery then active*gate(t,177.5,186,207,214.51)*.193 else 0,(.76+wobble)*.42*rate,dt,sg)
    local rubble,locallyHeard=0,0
    if not F.recovery and playing then
        for _,k in {"B","S"} do
            local h=F.hit[k]
            local pulse=gate(t,h,h+.75,h+1.74,h+7.11)
            rubble+=pulse
            locallyHeard+=pulse*fall(range(listener,F.contact[k]),310,2100)
        end
        for _,ev in F.events do
            if not ev.collapse then continue end
            local pulse=gate(t,ev.time,ev.time+1,ev.time+2.8,ev.time+7.4)
            rubble+=pulse
            locallyHeard+=pulse*fall(range(listener,ev.point),310,2100)
        end
    end
    mix(self,"Aftershock",clamp(rubble,0,1.4)*.34,.117*rate,dt,if rubble>0 then locallyHeard/rubble else 0)
    for _,cue in self.cues do
        local snd=cue.s
        local age=(t-cue.at)*cue.rate
        local gain=0
        if playing and age>=0 and snd.IsLoaded and age<snd.TimeLength then
            local point=cue.origin
            local d=if point=="B" then bDist elseif point=="S" then sDist elseif point then range(listener,point) else padDist
            local localOnly=snd.Name=="Tower scrape" or snd.Name=="Preflow"
            gain=if localOnly then fall(d,155,780) else fall(d,310,2100)
        end
        if gain>0 then
            snd.PlaybackSpeed=cue.rate*state.speed
            snd.Volume=cue.volume*gain
            if not snd.Playing then
                snd:Play() snd.TimePosition=age
            elseif abs(snd.TimePosition-age)>.22 then snd.TimePosition=age end
        elseif snd.Playing then snd:Stop() snd.Volume=0 end
    end
end
return S
