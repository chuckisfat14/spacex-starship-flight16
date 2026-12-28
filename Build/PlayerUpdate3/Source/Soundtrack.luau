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
local rumble="impact_explosion_03.mp3"
local air="action_falling.ogg"
local spray="impact_water.mp3"
local vent="action_swim.mp3"
local clank="action_jump_land.mp3"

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
    -- Each nozzle bank blends sub-bass, body, crackle and gas hiss. Take
    -- independent sustained regions at quiet crossings, excluding the
    -- one-shot attack and the silent decay. Keep the midrange strong for
    -- laptop speakers without amplifying the low end of every layer.
    local function loop(name,file,lo,mid,hi,a,b,start)
        local s=sound(self,name,file,lo,mid,hi)
        s.Looped=true
        if a then
            s.PlaybackRegionsEnabled=true
            s.PlaybackRegion=NumberRange.new(a,b)
            s.LoopRegion=s.PlaybackRegion
        end
        self.loops[name]={s=s,seed=start or 0,level=0}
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
    loop("B23 foundation",rumble,0,-8,-17,.101701,1.166689,.34)
    loop("B23 roar",rumble,-4,5,1,.263537,1.230726,.71)
    loop("B23 breakup",rumble,-10,4,1,.169025,1.345918,.96)
    loop("B23 jets",air,-3,4,1,nil,nil,4.64)
    loop("S43 bell",rumble,-2,2,-5,.401633,1.193651,.85)
    loop("S43 plume",rumble,-7,5,2,.101701,1.166689,.49)
    loop("S43 turbopumps",air,-12,4,3,nil,nil,1.34)
    loop("S43 gas",vent,0,2,-1,.2780045,4.4254195,.986)
    loop("Crawler",rumble,-1,-12,-21,.357098,.892041,.58)
    loop("Reentry",rumble,-5,-3,-8,.263537,1.230726,.532)
    loop("Aftershock",rumble,0,-4,-8,.169025,1.345918,.452)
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
    local function metal(t,g,p,origin)
        hit("Coupling",t,clank,p,g,6,3,4,origin)
        hit("Latch",t+.14,clank,p*1.38,g*.58,1,3,4,origin)
    end
    for _,ev in F.events do
        local h=ev.time
        metal(h-.019,4.4,.77,ev.point)
        if ev.collapse then
            hit("Tower impact",h+.24,rumble,.62,.93,1,1,-2,ev.point)
            metal(h+1.2,3.3,.51,ev.point)
            hit("Structure",h+2.71,rumble,.88,.48,-2,3,2,ev.point)
            metal(h+3.8,3.1,.87,ev.point)
        else
            metal(h+.26,2.4,1.14,ev.point)
            metal(h+2.93,1.9,.67,ev.point)
        end
    end
    if F.graze then return end
    hit("Preflow",-9.17,spray,.7,.34,-2,1,1)
    hit("Ignition wave",-2.15,rumble,.76,.92,0,3,0,"B")
    hit("Clamp release",-.08,rumble,1.06,.42,-4,2,-2)
    hit("Hot stage",F.sep-.08,rumble,1.24,.92,-2,3,3,"S")
    if F.recovery then
        hit("Boostback start",20.32,rumble,.97,.65,0,1,2,"B")
        hit("Booster start",46.77,rumble,.91,.82,0,2,1,"B")
        hit("Sonic report",202.51,rumble,.69,.46,2,1,-6,"S")
        hit("Landing start",214.14,rumble,1.18,.72,0,3,3,"S")
        for _,r in {{64.01,4,.78},{83.21,2.8,1.04},{97.48,2.2,.67},{101.15,1.7,.74},
            {108.6,2.1,.92},{116.86,1.7,.73},{122.1,3.4,.83},{123.9,1.9,1.02},
            {232,3.9,.93},{245.97,2.6,.74},{250.13,2.3,1.16}} do
            metal(r[1],r[2],r[3],if r[1]<200 then "B" else "S")
        end
    else
        for _,k in {"B","S"} do
            local h,origin=F.hit[k],F.contact[k]
            hit("Impact",h+.014,rumble,.71,.86,1,0,1,origin)
            hit("Debris",h+.36,rumble,1.41,.39,-3,3,1,origin)
            hit("Rebound",h+.61,rumble,.94,.33,2,1,-3,origin)
        end
    end
end
function S:mute(b)
    self.muted=b
    self.group.Volume=if b or self.vacuum then 0 else 1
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
        s:Play()
        s.TimePosition=l.seed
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
            self.group.Volume=0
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
    local hiss=.064*(1-.45*pad)*duck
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
    mix(self,"B23 foundation",roar*1.12,(.41+.21*bp-.061*launch+wobble)*rate,dt,bg)
    mix(self,"B23 roar",roar*1.68,(.7+.38*bp+.095*boost-wobble)*rate,dt,bg)
    mix(self,"B23 breakup",roar*(.42+.56*bp),(.91+.67*bp+.24*boost+wobble*2)*rate,dt,bg)
    mix(self,"B23 jets",booster*(.78+1.43*bp),(.87+.86*bp-wobble)*rate,dt,bg)
    mix(self,"S43 bell",ship*1.96,(.57+.21*sp+wobble)*rate,dt,sg)
    mix(self,"S43 plume",ship*(.8+.73*sp),(1.07+.442*sp-wobble)*rate,dt,sg)
    mix(self,"S43 turbopumps",ship*(.64+1.27*sp),(1.74+.97*sp+wobble)*rate,dt,sg)
    mix(self,"S43 gas",ship*1.27,(.73+.53*sp)*rate,dt,sg)
    local transport=if F.recovery then gate(t,91,96,108,111)*.42+gate(t,112,117,168,172) else 0
    mix(self,"Crawler",active*transport*.175,(.32+.054*transport+.019*sin(t*3.75))*rate,dt,fall(bDist,170,900))
    mix(self,"Reentry",if F.recovery then active*gate(t,177.5,186,207,214.51)*.193 else 0,(.76+wobble)*rate,dt,sg)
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
    mix(self,"Aftershock",clamp(rubble,0,1.4)*.34,.48*rate,dt,if rubble>0 then locallyHeard/rubble else 0)
    for _,cue in self.cues do
        local snd=cue.s
        local age=(t-cue.at)*cue.rate
        local gain=0
        if playing and age>=0 and snd.IsLoaded and age<snd.TimeLength then
            local point=cue.origin
            local d=if point=="B" then bDist elseif point=="S" then sDist elseif point then range(listener,point) else padDist
            local localOnly=snd.Name=="Coupling" or snd.Name=="Latch" or snd.Name=="Preflow"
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
