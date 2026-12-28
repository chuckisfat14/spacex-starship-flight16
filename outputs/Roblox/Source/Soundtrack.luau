-- Original project recordings and an offline fallback that uses only built-in Studio sounds.
local F=require(script.Parent.Flight)
local service=game:GetService("SoundService")
local preload=game:GetService("ContentProvider")
local Soundtrack={}
Soundtrack.__index=Soundtrack
local stock={
    Shear="action_jump_land.mp3",Collapse="impact_explosion_03.mp3",Deluge="action_swim.mp3",Ignition="impact_explosion_03.mp3",Ascent="action_falling.ogg",
    HotStage="impact_explosion_03.mp3",Slipstream="action_falling.ogg",Rumble="impact_explosion_03.mp3",Impact="impact_explosion_03.mp3",
    Hoist="action_jump_land.mp3",Truck="action_falling.ogg"
}
function Soundtrack.new(standalone,mute)
    local group=Instance.new("SoundGroup")
    group.Name="Flight 16 mix"
    group.Volume=if mute then 0 else .65
    group.Parent=service
    local comp=Instance.new('CompressorSoundEffect')
    comp.Attack=.012 comp.Release=.23 comp.Ratio=4 comp.Threshold=-10 comp.Parent=group
    local self=setmetatable({muted=mute,group=group,layers={},assets={}},Soundtrack)
    local function cue(name,start,finish,rate,vol,fadeIn,fadeOut,loop,fallbackRate,bus,sourceStart)
        local s=Instance.new('Sound')
        s.Name=name
        s.SoundId=if standalone then 'rbxasset://sounds/'..stock[name] else 'rbxasset://Flight16_Stack/Audio/'..name..'.ogg'
        s.Looped=loop s.PlaybackSpeed=if standalone then fallbackRate else rate
        s.Volume=0 s.SoundGroup=group s.Parent=group
        if standalone then
            local eq=Instance.new("EqualizerSoundEffect")
            eq.LowGain=4 eq.MidGain=-2 eq.HighGain=if name=="Rumble" then -25 else -3
            eq.Parent=s
        end
        table.insert(self.assets,s)
        table.insert(self.layers,{s=s,rate=s.PlaybackSpeed,a=start,b=finish,level=vol,rise=fadeIn,tail=fadeOut,bus=bus,offset=if standalone then 0 else sourceStart or 0})
    end
    for i,ev in ipairs(F.events) do
        local h=ev.time
        if ev.collapse then
            cue("Collapse",h+.24,h+8.84,1,1.5,.012,.73,false,.58)
            cue("Shear",h+1.2,h+4.66,.93,.71,.018,.53,false,.81)
            cue("Shear",h+3.8,h+7.8,.71,.9,.018,.61,false,.75)
            cue("Collapse",h+2.71,h+8.9,1.29,.75,.65,1.61,false,.72)
            cue("Rumble",h+2.5,h+7.42,.81,.39,.71,2.4,true,.42)
        else
            cue("Shear",h-.019,h+3.34,1,1.18,.009,.25,false,.8)
            cue("Shear",h+.26,h+2.66,1.29,.33,.012,.25,false,1.22)
            cue("Shear",h+2.93,h+6.7,.77,.64,.038,.7,false,.64)
            cue("Shear",h+3.13,h+5.5,1.31,.34,.015,.6,false,.9)
        end
    end
    if F.graze then
        cue("Slipstream",F.start,F.finish,.63,.087,.36,1.32,true,.81)
    else
    cue("Slipstream",-10,-2.3,.74,.084,.8,1,true,1.18)
    cue("Deluge",-9.86,4.7,.84,.38,1.1,3,true,.79)
    cue("Ignition",-2.24,.96,1,.74,.018,.65,false,.71)
    cue("Rumble",-2.16,16.93,.86,.32,.94,.67,true,.47)
    cue("Ascent",-1.64,16.84,1,.7,1.05,.52,true,.51)
    cue("Ascent",.12,11.15,.732,.29,.56,2.3,true,.77)
    cue("Slipstream",1,18.6,1.18,.21,3,.9,true,1.5)
    cue("HotStage",17.92,22.82,.93,.92,.01,.6,false,1.3)
    cue("Ignition",17.968,20.74,1.16,.5,.04,.8,false,1.58)
    cue("Ascent",18.2,22.4,1.14,.39,.28,.45,true,.88)
    cue("Rumble",18.04,22.57,.83,.24,.34,.68,true,.58)
    if F.recovery then
        local function metal(start,vol,pitch)
            -- Isolate the steel coupling at the end of the hoist recording.
            cue("Hoist",start-.053,start+1.99,pitch,vol,.012,.64,false,.74,nil,6.817)
        end
        -- Boostback. Run down to free air before the relight.
        cue("Slipstream",21.7,47.7,.85,.16,.81,1.1,true,.83)
        cue("Ascent",20.18,28.34,1.23,.43,.34,.6,true,.76)
        cue("Rumble",20.26,30,.87,.21,.3,1.88,true,.58)
        cue("Slipstream",28,46.9,.58,.051,2.2,2.8,true,.71)
        cue("Rumble",34.7,43.75,.71,.069,3,2,true,.44)
        -- Returning Super Heavy, twelve to three. White steam outlasts the flame.
        cue("Ignition",46.69,49.7,.96,.43,.032,.89,false,.85)
        cue("Ascent",46.85,53.9,.86,.52,.34,.55,true,.61)
        cue("Ascent",53,64.46,1.14,.39,.56,.39,true,.89)
        cue("Rumble",46.95,65.54,.731,.3,.55,1.51,true,.54)
        cue("Slipstream",51,67.2,1.17,.26,2.7,2.71,true,1.18)
        cue("Deluge",59.53,68.6,.89,.24,2,3.74,true,.89)
        cue("Hoist",58.53,65.72,1.28,.35,.18,.33,false,.76)
        metal(64.01,.79,.78)
        cue("Slipstream",64.33,214,.67,.078,4.3,2.01,true,.76)
        -- Seat, offload, rotate onto the lowering stand, then release.
        cue("Hoist",69,86.54,.497,.45,.19,2,false,.53)
        metal(83.21,.53,1.04)
        cue("Deluge",83.8,98.39,.74,.146,1.83,1.9,true,.62)
        cue("Truck",90,106,.91,.29,3,3.6,true,.69)
        cue("Hoist",97.42,101.1,1.22,.32,.09,.91,false,.75)
        cue("Hoist",101.11,108.98,1.096,.41,.21,.69,false,.79)
        cue("Hoist",108.6,119.1,.782,.32,.44,.82,false,.73)
        cue("Hoist",116.86,123.64,1.355,.39,.4,.46,false,.69)
        metal(122.1,.69,.83)
        cue("Hoist",123.88,132.31,1.02,.32,.12,1.36,false,.68)
        cue("Truck",112,131,.81,.244,3.6,1.8,true,.59)
        cue("Truck",128.56,168.15,1.046,.43,2.1,2.4,true,.61)
        cue("Rumble",129.74,166.2,.47,.063,4.37,5.31,true,.41)
        cue("Truck",158,173,.86,.259,4.3,4.17,true,.59)
        -- Contact vibration only in space, with the air returning at entry.
        cue("Rumble",43.88,70.8,.59,.198,.36,2.8,true,.54,"Ship")
        cue("Rumble",43.83,190.99,.376,.025,3.4,6.3,true,.46,"Ship")
        cue("Slipstream",44,190.85,.34,.026,3,9,true,.58,"Ship")
        cue("Rumble",72.9,76.2,.77,.169,.38,1.12,true,.68,"Ship")
        cue("Rumble",161.83,165.93,.69,.185,.38,.8,true,.67,"Ship")
        cue("Slipstream",176.42,191,1.47,.41,4.38,.71,true,1.34,"Ship")
        cue("Rumble",178.15,191,.633,.241,5.07,.78,true,.56,"Ship")
        -- Final pass, center-engine flip, short staggered shutdown and catch.
        cue("Slipstream",190.7,218.3,1.048,.37,.86,3.61,true,1.08)
        cue("Rumble",193.6,214.61,.61,.14,5.1,4,true,.53)
        cue("HotStage",202.5,206.49,.677,.36,.029,1.28,false,.67)
        cue("Ignition",214,217.86,1.18,.52,.033,.73,false,.88)
        cue("Ascent",214.14,224.5,1.13,.397,.39,.61,true,.81)
        cue("Ascent",223.51,232.19,1.21,.315,.54,.41,true,.94)
        cue("Rumble",214,233.56,.826,.219,.66,1.61,true,.48)
        cue("Hoist",226.11,233.77,1.22,.34,.22,.34,false,.67)
        metal(232,.68,.93)
        cue("Deluge",230,237.76,.77,.157,1.94,3.86,true,.67)
        cue("Slipstream",231.7,252,.804,.097,2.1,2.3,true,.81)
        cue("Hoist",237.1,248.42,.789,.362,.21,.93,false,.67)
        cue("Hoist",245.97,250.13,1.2,.28,.14,.94,false,.71)
        metal(250.13,.418,1.19)
    else
    cue("Slipstream",21.73,F.hit.B+.34,.85,.14,1,1.1,true,.83)
    cue("Slipstream",34,F.hit.B+.34,1.32,.4,9.46,.58,true,1.31)
    cue("Slipstream",47.23,F.hit.S+.36,1.09,.39,6.7,.46,true,1.14)
    cue("Slipstream",F.hit.S+3.5,F.finish,.67,.085,3.3,1.2,true,.78)
    cue("Rumble",F.hit.S+6.2,F.finish,.48,.066,1.7,3.2,true,.38)
    for _,h in {F.hit.B,F.hit.S} do
        cue("Impact",h+.014,h+9.24,if h==F.hit.B then .925 else 1,.91,.013,1.02,false,.65)
        cue("HotStage",h+.36,h+4.72,.79,.42,.02,.72,false,1.4)
        cue("Impact",h+.61,h+7.98,1.306,.41,.034,2.16,false,.96)
        cue("Rumble",h+.435,h+6.82,.61,.21,.46,4.66,true,.44)
    end
    end
    end
    task.spawn(function() pcall(function() preload:PreloadAsync(self.assets) end) end)
    return self
end
function Soundtrack:mute(b)
    self.muted=b self.group.Volume=if b then 0 else .65
end
function Soundtrack:step(t,playing,speed,state)
    local inSpace=state and state.inOrbit
    local target=if inSpace then 1 else 0
    local now=os.clock()
    if not self.last or not playing or math.abs(t-self.t)>.51 then self.space=target end
    local mix=self.space+(target-self.space)*math.min(1,8*(now-(self.last or now)))
    self.t=t self.last=now self.space=mix
    for _,x in self.layers do
        local s=x.s
        local factor=if x.bus=="Ship" then mix else 1-mix
        local active=t>=x.a and t<x.b and s.IsLoaded and s.TimeLength>0 and factor>.0005
        if active then
            local position=(t-x.a)*x.rate+x.offset
            local rate=x.rate*(speed or 1)
            if math.abs(s.PlaybackSpeed-rate)>.0001 then s.PlaybackSpeed=rate end
            if s.Looped then position%=s.TimeLength else active=position<s.TimeLength end
            if active and playing then
                local level=F.ease(t,x.a,x.a+x.rise)*(1-F.ease(t,x.b-x.tail,x.b))
                s.Volume=level*x.level*factor
                if not s.Playing or math.abs(position-s.TimePosition)>.21 then
                    if not s.Playing then s:Play() end
                    s.TimePosition=position
                end
                continue
            end
        end
        if s.Playing then s:Stop() end
    end
end
return Soundtrack
