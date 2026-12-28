-- Player-safe sound design. Keep the dry source assets inside the standard
-- client. The continuous beds never follow the timeline or restart on cuts.
local F=require(script.Parent.Flight)
local service=game:GetService("SoundService")
local preload=game:GetService("ContentProvider")
local S={}
S.__index=S
local E,abs,sin,cos=F.ease,math.abs,math.sin,math.cos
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
    comp.Attack=.003 comp.Release=.16 comp.Ratio=8 comp.Threshold=-7
    comp.Parent=group
    local self=setmetatable({muted=mute,group=group,loops={},cues={},assets={},now=0},S)
    -- Each nozzle bank blends sub-bass, body, crackle and gas hiss. Take
    -- independent sustained regions at quiet crossings, excluding the
    -- one-shot attack and the silent decay. None are locked to the beat
    -- of another layer. Natural wind and static are separate recordings
    -- of differently filtered bands so orbit can lose just the wind.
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
    loop("B23 foundation",rumble,1,-9,-17,.101701,1.166689,.34)
    loop("B23 roar",rumble,-2,2,-1,.263537,1.230726,.71)
    loop("B23 breakup",rumble,-8,3,2,.169025,1.345918,.96)
    loop("B23 jets",air,-3,7,6,nil,nil,4.64)
    loop("S43 bell",rumble,-1,-2,-6,.401633,1.193651,.85)
    loop("S43 plume",rumble,-7,3,3,.101701,1.166689,.49)
    loop("S43 turbopumps",air,-12,6,9,nil,nil,1.34)
    loop("S43 gas",vent,0,3,2,.2780045,4.4254195,.986)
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
    local function hit(name,time,file,rate,level,low,mid,high,space)
        local s=sound(self,name,file,low,mid,high)
        table.insert(self.cues,{s=s,at=time,rate=rate,volume=level,space=space})
    end
    local function metal(t,g,p)
        hit("Coupling",t,clank,p,g,6,3,4)
        hit("Latch",t+.14,clank,p*1.38,g*.58,1,3,4)
    end
    for _,ev in F.events do
        local h=ev.time
        metal(h-.019,4.4,.77)
        if ev.collapse then
            hit("Tower impact",h+.24,rumble,.62,.93,1,1,-2)
            metal(h+1.2,3.3,.51)
            hit("Structure",h+2.71,rumble,.88,.48,-2,3,2)
            metal(h+3.8,3.1,.87)
        else
            metal(h+.26,2.4,1.14)
            metal(h+2.93,1.9,.67)
        end
    end
    if F.graze then return end
    hit("Preflow",-9.17,spray,.7,.34,-2,1,1)
    hit("Ignition wave",-2.15,rumble,.76,.38,0,1,-1)
    hit("Clamp release",-.08,rumble,1.06,.21,-4,2,-2)
    hit("Hot stage",F.sep-.08,rumble,1.24,.58,-2,3,3)
    if F.recovery then
        hit("Boostback start",20.32,rumble,.97,.29,0,1,2)
        hit("Booster start",46.77,rumble,.91,.39,0,2,1)
        hit("Insertion",73.12,rumble,1.42,.18,-2,1,-8,true)
        hit("Sonic report",202.51,rumble,.69,.46,2,1,-6)
        hit("Landing start",214.14,rumble,1.18,.33,0,3,3)
        for _,r in {{64.01,4,.78},{83.21,2.8,1.04},{97.48,2.2,.67},{101.15,1.7,.74},
            {108.6,2.1,.92},{116.86,1.7,.73},{122.1,3.4,.83},{123.9,1.9,1.02},
            {232,3.9,.93},{245.97,2.6,.74},{250.13,2.3,1.16}} do metal(r[1],r[2],r[3]) end
    else
        for _,h in {F.hit.B,F.hit.S} do
            hit("Impact",h+.014,rumble,.71,.86,1,0,1)
            hit("Debris",h+.36,rumble,1.41,.39,-3,3,1)
            hit("Rebound",h+.61,rumble,.94,.33,2,1,-3)
        end
    end
end
function S:mute(b)
    self.muted=b
    self.group.Volume=if b then 0 else 1
end
local function mix(self,name,volume,rate,dt)
    local l=self.loops[name]
    local s=l.s
    local a=if volume>l.level then .073 else .137
    local nextLevel=l.level+(volume-l.level)*(1-math.exp(-dt/a))
    if nextLevel<.0008 and volume<.0008 then
        if s.Playing then s:Stop() end
        l.level=0 s.Volume=0
        return
    end
    l.level=nextLevel
    if not s.IsLoaded then return end
    if abs(s.PlaybackSpeed-rate)>.0015 then s.PlaybackSpeed=rate end
    s.Volume=clamp(nextLevel,0,10)
    if not s.Playing then
        s:Play()
        s.TimePosition=l.seed
    end
end
local function engine(load,count,distance,focus,k)
    if load<=0 then return 0 end
    local relative=load/count
    local peak=load/33
    local near=1/(1+(distance/650)^2)
    local gain=(.32+.68*near)*(1-E(distance,1900,5200))
    if focus and focus~=k then gain*=1-.73*E(distance,160,1000) end
    return gain*(.58*relative^.55+.42*peak^.41)
end
function S:step(t,playing,dt,state,b,bp,bd,s,sp,sd)
    dt=clamp(dt,0,.15)
    self.now+=dt
    local now=self.now
    local ground=if state.inOrbit then 0 else 1
    local active=if playing then 1 else 0
    local clock=if state.walk then now else t
    local listener=workspace.CurrentCamera.CFrame.Position
    local nearPad=1-E((listener-Vector3.new(0,218,117.25)).Magnitude/3.5,160,860)
    local rate=.6+.4*state.speed
    local booster=engine(b,33,bd,state.focus,"B")
    local ship=engine(s,6,sd,state.focus,"S")
    local pad=if F.graze or state.wreck then 0 else 1-E(t,-2.36,-.16)
    local climb=gate(t,-1.2,6,38,44)
    local glide=if F.recovery then gate(t,35,46,57,64.31)+gate(t,184,194,217,231.85) else gate(t,27,38,F.hit.S,F.hit.S+2)
    local fly=0
    if state.walk and state.fly then
        local ch=game.Players.LocalPlayer.Character
        local root=ch and ch:FindFirstChild("HumanoidRootPart")
        if root then fly=E(root.AssemblyLinearVelocity.Magnitude,5,105) end
    end
    local rush=math.max(fly,clamp((climb+glide)*active,0,1))
    local gust=.83+.13*sin(now*1.15)+.09*sin(now*.48+.7)+.04*math.noise(now*.7,1.1)
    local hiss=(1-.45*pad)*(if state.inOrbit then .87 else 1)
    mix(self,"Radio",8.4*hiss,2.31+.068*sin(now*.54),dt)
    mix(self,"Static",6.7*hiss,3.31+.091*sin(now*1.89),dt)
    mix(self,"Airband",3.76*hiss,1.78+.052*sin(now*1.29+.21),dt)
    mix(self,"Wind",ground*(3.9+4.5*rush)*gust,.72+.52*rush+.05*sin(now*.57),dt)
    mix(self,"Gusts",ground*(3.8+4.8*rush)*(1.54-.67*gust),.49+.32*rush+.1*gust,dt)
    local flush=if F.recovery then gate(t,59.53,62,64,68.5)+gate(t,230,231,233,237.76) else 0
    local water=if F.graze then 0 else gate(t,-9.84,-4,1.63,5.23)+flush
    mix(self,"Venting",nearPad*ground*(3.1*pad+active*(1.66*water+2.74*gate(t,84,86,95,98))),.94+.33*water,dt)
    mix(self,"Water curtain",nearPad*ground*active*water*4.84,.62+.12*gust,dt)
    -- Throttle changes pitch and timbre independently of the number of
    -- nozzles. Retain the bass as the outer ring shuts off, soften gas hiss.
    local launch=gate(t,-2.39,-.52,3.8,9)
    local boost=if F.recovery then gate(t,19.98,20.41,27.6,28.18) else 0
    local roar=booster*(1+.33*launch)
    local wobble=.025*math.noise(4.2*clock,3.1)+.017*sin(2.8*clock)
    mix(self,"B23 foundation",roar*.39,(.41+.21*bp-.061*launch+wobble)*rate,dt)
    mix(self,"B23 roar",roar*.459,(.7+.38*bp+.095*boost-wobble)*rate,dt)
    mix(self,"B23 breakup",roar*(.158+.202*bp),(.91+.67*bp+.24*boost+wobble*2)*rate,dt)
    mix(self,"B23 jets",booster*(5.7+3.91*bp),(.87+.86*bp-wobble)*rate,dt)
    local vacuum=if state.inOrbit then 1 else 0
    local bell=ship*(1-.15*vacuum)
    mix(self,"S43 bell",bell*.546,(.57+.21*sp+.101*vacuum+wobble)*rate,dt)
    mix(self,"S43 plume",bell*(.24+.207*sp),(1.07+.442*sp+.19*vacuum-wobble)*rate,dt)
    mix(self,"S43 turbopumps",bell*(6.5+3.34*sp),(1.74+.97*sp+wobble)*rate,dt)
    mix(self,"S43 gas",bell*6.1,(.73+.53*sp+.2*vacuum)*rate,dt)
    local transport=if F.recovery then gate(t,91,96,108,111)*.42+gate(t,112,117,168,172) else 0
    mix(self,"Crawler",ground*active*transport*.175,(.32+.054*transport+.019*sin(t*3.75))*rate,dt)
    mix(self,"Reentry",if F.recovery then active*gate(t,177.5,186,207,214.51)*.193 else 0,(.76+wobble)*rate,dt)
    local rubble=0
    if not F.recovery and playing then
        for _,h in {F.hit.B,F.hit.S} do rubble+=gate(t,h,h+.75,h+1.74,h+7.11) end
        for _,ev in F.events do
            if ev.collapse then rubble+=gate(t,ev.time,ev.time+1,ev.time+2.8,ev.time+7.4) end
        end
    end
    mix(self,"Aftershock",clamp(rubble,0,1.4)*.34,.48*rate,dt)
    for _,cue in self.cues do
        local snd=cue.s
        local age=(t-cue.at)*cue.rate
        local allow=playing and (cue.space==true)==state.inOrbit and age>=0 and snd.IsLoaded and age<snd.TimeLength
        if allow then
            snd.PlaybackSpeed=cue.rate*state.speed
            snd.Volume=cue.volume
            if not snd.Playing then
                snd:Play() snd.TimePosition=age
            elseif abs(snd.TimePosition-age)>.22 then snd.TimePosition=age end
        elseif snd.Playing then snd:Stop() end
    end
end
return S
