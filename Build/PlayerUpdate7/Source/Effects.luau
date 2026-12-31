local F=require(script.Parent.Flight)
local exits=require(script.Parent.Nozzles)
local vectoring=require(script.Parent.Vectoring)
local V,C=Vector3.new,CFrame.new
local rgb=Color3.fromRGB
local Nr,NN,NS=NumberRange.new,NumberSequenceKeypoint.new,NumberSequence.new
local CS,CK=ColorSequence.new,ColorSequenceKeypoint.new
local gold=rgb(255,171,80)
local hot=rgb(255,248,226)
local cool=rgb(169,191,250)
local bright=rgb(255,255,254)
local stone=rgb(94,85,77)
local ash=rgb(51,45,44)
local cloud=rgb(254,254,255)
local vapor=rgb(231,239,250)
local gray=rgb(172,169,167)
local function seq(x) return NS({NN(0,x[1]),NN(.18,x[2]),NN(.61,x[3]),NN(1,x[4])}) end
local function gradient(a,b,c) return CS({CK(0,a),CK(.35,b),CK(1,c)}) end
local Effects={}
Effects.__index=Effects
local function point(host,name,cf)
    local a=Instance.new('Attachment') a.Name=name a.CFrame=cf a.Parent=host return a
end
local function glow(host,r,color)
    local lt=Instance.new("PointLight") lt.Range=r lt.Shadows=false lt.Color=color lt.Brightness=0 lt.Parent=host return lt
end
function Effects:texture(obj,key)
    if self.maps then
        local texture=self.maps[key]
        if not texture then
            local im=self.load(key)
            local res,data=game:GetService('AssetService'):CreateDataModelContentAsync(Content.fromObject(im))
            im:Destroy()
            assert(res.Name=="Success",tostring(res))
            texture=data
            self.maps[key]=texture
        end
        obj.TextureContent=texture
    else
        error("Missing embedded effect "..key)
    end
end
function Effects:emitter(a,tex,col,lifetime,speed,spread,acc,drag,size,alpha,emit,brightness)
    local e=Instance.new("ParticleEmitter")
    e.Name=tex
    self:texture(e,tex)
    e.Rate=0 e.EmissionDirection=Enum.NormalId.Top
    e.SpreadAngle=Vector2.new(spread,spread)
    e.Color=col
    e.Lifetime=lifetime e.Speed=speed
    e.Acceleration=acc e.Drag=drag
    e.Rotation=Nr(-180,180) e.RotSpeed=Nr(-42,42)
    e.LightInfluence=if emit>.65 then 0 elseif tex=="steam" then .085 else .23
    e.LightEmission=emit e.Brightness=brightness
    e.Size=seq(size) e.Transparency=seq(alpha)
    e.Parent=a
    table.insert(self.emitters,e)
    return e
end
function Effects:beam(start,exit,tex,color,alpha)
    local b=Instance.new("Beam")
    self:texture(b,tex)
    b.Attachment0=start b.Attachment1=exit
    b.LightEmission=.48 b.Brightness=1.41 b.LightInfluence=0
    b.FaceCamera=true b.TextureMode=Enum.TextureMode.Stretch b.TextureLength=1 b.TextureSpeed=0
    b.Segments=10 b.Color=color b.Transparency=seq(alpha) b.Enabled=false b.Parent=start
    return b
end
function Effects:engine(k,id,datum,m)
    local xyz,r=datum[1],datum[2]
    local sea=k=='B' or id>=4
    local tag=k..'_'..id
    local a=point(m.Origin,tag,C(xyz))
    local b=point(m.Origin,tag..'_Jet',C(xyz-V(0,18,0)))
    local c=point(m.Origin,tag..'_Core',C(xyz-V(0,9,0)))
    local outer=self:beam(a,b,"jet",gradient(cool,rgb(255,228,202),rgb(255,121,70)),{.06,.08,.22,1})
    local core=self:beam(a,c,"core",gradient(bright,hot,gold),{0,0,.04,1})
    core.Brightness=1.92
    -- The soft-edged plume textures start transparent. Bridge the first
    -- few metres at the physical exit even when paused on a scrub frame.
    local throat=Instance.new("Beam")
    throat.Name="Nozzle flow"
    throat.Attachment0=a throat.Attachment1=b
    throat.Segments=12 throat.FaceCamera=true
    throat.LightInfluence=0 throat.LightEmission=.64 throat.Brightness=1.43
    throat.Color=CS(rgb(188,215,255),rgb(255,249,224))
    throat.Transparency=NS({NN(0,.42),NN(.13,.13),NN(.26,.39),NN(.45,1),NN(1,1)})
    throat.Enabled=false throat.Parent=a
    local p=self:emitter(a,"fire",gradient(hot,rgb(255,220,178),rgb(243,150,112)),Nr(.14,.285),Nr(96,149),6,V(0,-7,0),.1,{3.3,4.6,8.8,15},{.09,.24,.57,1},.61,1.2)
    p.EmissionDirection=Enum.NormalId.Bottom
    p.LockedToPart=true
    local head=self:emitter(a,'flare',CS(hot),Nr(.068,.133),Nr(0),0,V(0,0,0),0,{7,9,8,7},{.18,.21,.37,1},.67,1.5)
    head.LockedToPart=true
    table.insert(self.engines,{k=k,id=id,r=r,xyz=xyz,a=a,b=b,c=c,outer=outer,core=core,throat=throat,p=p,head=head,enabled=false,sea=sea})
end
local function landingSheets(self,orbit)
    -- Match the UV throat to the nozzle plane with the same normalized
    -- geometry as the orbital jets. The atmospheric texture is independent.
    local plume=orbit.jets[5].flame:Clone()
    plume:ClearAllChildren()
    local tex=require(script.Parent.Portable).image("LandingPlume",script.Parent)
    local surface=game:GetService("AssetService"):CreateSurfaceAppearanceAsync({
        ColorMap=Content.fromObject(tex),EmissiveMask=Content.fromObject(orbit.mask)})
    surface.AlphaMode=Enum.AlphaMode.Transparency surface.EmissiveStrength=1.63
    surface.Parent=plume
    self.landing={}
    self.atmospheric=tex
    for _,e in self.engines do
        if e.k=="S" and e.id>=4 or e.k=="B" and e.id<=13 then
            e.sheet=plume:Clone()
            e.sheet.Name=e.k.." approach "..e.id
            table.insert(self.landing,e)
        end
    end
    plume:Destroy()
end
function Effects:billboards(cam)
    local eye=cam.CFrame.Position
    for _,e in self.landing do
        if not e.sheet.Parent then continue end
        local cf=self.models[e.k].Origin.CFrame*e.axis
        local centre=cf:PointToWorldSpace(e.xyz-V(0,e.half-.36,0))
        local up=cf.UpVector
        local d=up:Cross(eye-centre)
        if d.Magnitude<.001 then d=cf.XVector else d=d.Unit end
        e.sheet.CFrame=CFrame.fromMatrix(centre,d,up)
    end
end
function Effects.new(models,loadImage,orbit)
    local self=setmetatable({models=models,emitters={},engines={},jets={},steam={},fumes={},vents={},impact={},load=loadImage,maps=loadImage and {} or nil},Effects)
    local anchor=Instance.new("Part")
    anchor.Name="Atmospherics" anchor.Anchored=true anchor.Transparency=1 anchor.CanCollide=false anchor.CanTouch=false anchor.CanQuery=false
    anchor.CFrame=C(0,0,0) anchor.Size=V(.1,.1,.1) anchor.Parent=workspace
    self.anchor=anchor
    self.catches={}
    self.clouds={}
    for _,k in ipairs({'B','S'}) do
        for id,entry in ipairs(exits[k]) do self:engine(k,id,entry,models[k]) end
        local a=point(models[k].Origin,"Plume",C(0,-7,0))
        local b=point(models[k].Origin,"PlumeEnd",C(0,-245,0))
        local halo=self:beam(a,b,'jet',gradient(rgb(255,246,220),rgb(255,193,145),rgb(255,128,80)),{.12,.13,.24,1})
        local isB=k=='B'
        local tail=self:emitter(a,'fire',gradient(hot,rgb(255,223,181),rgb(255,201,167)),Nr(.1,.34),Nr(145,230),8,V(0,-21,0),.25,if isB then {21,34,49,58} else {12,18,29,39},{.04,.21,.56,1},.47,1.22)
        tail.EmissionDirection=Enum.NormalId.Bottom
        tail.LockedToPart=true
        local wake=self:emitter(a,'steam',gradient(rgb(255,246,227),cloud,vapor),Nr(1.3,2.6),Nr(111,159),9,V(3,-5,-1),1.6,if isB then {18,41,70,99} else {8,17,34,54},{.77,.59,.83,1},.14,1.29)
        wake.EmissionDirection=Enum.NormalId.Bottom
        self.jets[k]={halo=halo,tail=tail,base=a,tip=b,wake=wake,light=glow(a,58,gold)}
        -- The root of the shutdown vapor follows the last active nozzle.
        local socket=point(models[k].Origin,"Landing axis",C(0,-1,0))
        local ember=self:emitter(socket,"fire",gradient(hot,rgb(255,163,79),rgb(210,85,30)),
            Nr(.19,.62),Nr(28,75),28,V(-5,9,-4),.92,{5,12,18,26},{.08,.25,.58,1},.63,1.38)
        ember.EmissionDirection=Enum.NormalId.Bottom
        local bleed=self:emitter(socket,"steam",gradient(bright,cloud,vapor),Nr(.66,2.1),Nr(13,29),46,
            V(-3,5,-3),.51,{6,13,20,27},{.37,.48,.76,1},.09,1.09)
        bleed.EmissionDirection=Enum.NormalId.Bottom
        local residue=point(models[k].Origin,"Shutdown fire",C(0,-38,0))
        local flash=self:beam(socket,residue,"fire",gradient(hot,gold,rgb(241,81,18)),{.09,.25,.53,1})
        local fog={}
        for _,side in {-1,1} do
            local p=point(models[k].Origin,"Hull mist",C(side*14,if isB then 225 else 144,-7)*CFrame.Angles(0,0,-side*1.42))
            table.insert(fog,self:emitter(p,"steam",CS(cloud,vapor),Nr(.78,1.78),Nr(3,12),26,
                V(3,-6,-2),.38,{.47,4.7,8,14},{.24,.48,.71,1},.035,1.02))
        end
        self.catches[k]={a=socket,flash=flash,residue=residue,
            ember=ember,steam=bleed,fog=fog,time=isB and 64 or 232}
    end
    self.shipVents=require(script.Parent.ShipVents).new(self,models.S.Origin)
    landingSheets(self,orbit)
    local trench=C(0,0,117.25)*CFrame.Angles(0,math.rad(-33),0)
    -- Warm spray rolls clear of the two trench mouths on each recovery.
    -- A few larger wisps keep the timing readable on a direct seek.
    for _,side in {-1,1} do
        for j=1,6 do
            local p=point(anchor,"Recovery cloud",C())
            local q=point(anchor,"Windward edge",C())
            local haze=self:beam(p,q,"steam",gradient(bright,cloud,vapor),{.92,.47,.41,.96})
            haze.Brightness=1.32 haze.LightEmission=.11 haze.LightInfluence=.075
            local dz=(j%3-1)*23
            table.insert(self.clouds,{a=p,b=q,sheet=haze,ref=trench,j=j,side=side,dz=dz})
        end
    end
    for _,side in ipairs({-1,1}) do
        for _,z in ipairs({-16,0,16}) do
            local a=point(anchor,'Diverter',trench*C(44*side,-23,z)*CFrame.Angles(0,0,side*-1.3))
            local mist=self:emitter(a,'steam',gradient(bright,cloud,vapor),Nr(3.7,6.1),Nr(43,82),18,V(3,14,4),.57,{17,44,87,128},{.22,.1,.23,1},.08,1.26)
            local blast=self:emitter(a,'dust',gradient(rgb(255,238,213),cloud,rgb(224,230,235)),Nr(4.2,8.7),Nr(108,191),19,V(5,24,-4),.52,{24,53,94,161},{.05,.02,.14,1},.095,1.29)
            local flame=self:emitter(a,'fire',gradient(hot,gold,rgb(255,74,20)),Nr(.28,.51),Nr(107,157),19,V(0,16,0),.1,{14,31,43,66},{0,.035,.47,1},.82,1.9)
            table.insert(self.steam,{mist,blast,flame,glow(a,58,gold)})
        end
        for j=-2,2 do
            local a=point(anchor,'Dust front',trench*C(side*(144+math.abs(j)*8),-2,j*18)*CFrame.Angles(0,0,side*-1.11))
            table.insert(self.fumes,self:emitter(a,'dust',gradient(rgb(255,247,231),rgb(251,249,245),rgb(223,226,229)),Nr(4.5,9.3),Nr(57,138),31,V(-6,7,-3),.56,{17,51,94,142},{.36,.17,.38,1},.07,1.24))
        end
        for _,r in ipairs({{0,22,-15},{side*8,215,-13},{side*10,278,-14},{side*12,343,-8}}) do
            local a=point(anchor,'Condensation',C(r[1],r[2],117.25+r[3])*CFrame.Angles(0,0,-side*1.34))
            local vent=self:emitter(a,'steam',CS(bright,vapor),Nr(.56,1.93),Nr(6,15),23,V(1,-9,1),.55,{.78,4.38,10,17},{.15,.36,.66,1},.04,1.07)
            table.insert(self.vents,vent)
        end
    end
    local a=point(models.B.Origin,'Interstage',C(0,247.1,0))
    self.stage={
        self:emitter(a,'fire',gradient(hot,rgb(255,157,76),rgb(251,98,56)),Nr(.23,.68),Nr(51,114),180,V(0,-14,0),1.23,{12,22,34,49},{0,.09,.45,1},.83,1.95),
        self:emitter(a,'steam',CS(cloud,vapor),Nr(.71,1.66),Nr(25,59),180,V(0,8,0),.83,{8,24,37,55},{.28,.23,.69,1},.06,1.09),
        glow(a,60,gold)
    }
    for _,k in ipairs({'B','S'}) do
        local pos=F.contact[k]
        local fx={parts={},light={},clouds={},last=pos,anchors={}}
        self.impact[k]=fx
        local rng=Random.new(k=='B' and 23 or 43)
        for z=1,9 do
            local ang=z*2.4
            local axle=V(math.sin(ang),0,math.cos(ang))
            local a=point(anchor,'Detonation',C(pos+axle*(z*3)+V(0,6+(z%3)*5,0))*CFrame.Angles(0,ang,-1.1))
            table.insert(fx.anchors,a)
            local puff=self:emitter(a,'fire',gradient(hot,gold,rgb(219,56,12)),Nr(.75,1.81),Nr(18,72),54,V(0,34,0),1.43,{19,51,75,105},{0,.025,.15,1},.39,1.73)
            local smoke=self:emitter(a,'dust',gradient(stone,ash,rgb(83,76,69)),Nr(4.5,7.6),Nr(22,83),52,V(9,21,-3),.62,{21,48,81,126},{.27,.11,.32,1},0,.83)
            local dust=self:emitter(a,'steam',gradient(rgb(204,157,111),rgb(184,151,118),rgb(149,129,108)),Nr(2.8,6.7),Nr(67,158),32,V(5,6,-3),.82,{9,36,68,85},{.13,.22,.39,1},0,1)
            local emb=self:emitter(a,'ember',gradient(hot,gold,rgb(255,82,31)),Nr(.87,3.38),Nr(62,199),117,V(0,-51,0),.13,{2.43,3.28,2.5,0},{.04,.06,.19,1},.88,2.93)
            emb.Orientation=Enum.ParticleOrientation.VelocityParallel emb.Rotation=Nr(0) emb.RotSpeed=Nr(0)
            emb.Squash=NS(-.74)
            local flash=self:emitter(a,'flare',CS(bright,gold),Nr(.21,.44),Nr(0),0,Vector3.zero,0,{50,120,145,173},{0,.06,.64,1},1,3.3)
            local small=self:emitter(a,'fire',gradient(hot,rgb(247,133,26),rgb(178,44,15)),Nr(.52,1.35),Nr(9,24),15,V(0,12,0),.75,{7,18,14,3},{.1,.14,.37,1},.49,1.67)
            table.insert(fx.parts,{time=rng:NextNumber(0,.29),puff=puff,smoke=smoke,dust=dust,emb=emb,flash=flash,small=small,lit=false})
            if z<=4 then table.insert(fx.light,glow(a,60,gold)) end
        end
        local a0=point(anchor,'Blast centre',C(pos+V(0,4,0)))
        table.insert(fx.anchors,a0)
        local surface=Instance.new("Part")
        surface.Name="Ground trace "..k
        surface.Transparency=1 surface.Anchored=true surface.CanCollide=false surface.CanQuery=false surface.CanTouch=false
        surface.Size=V(243,.025,243) surface.Parent=workspace
        local scar=Instance.new("Decal")
        scar.Face=Enum.NormalId.Top
        self:texture(scar,'char')
        scar.Color3=rgb(28,25,21) scar.Transparency=1 scar.Parent=surface
        fx.scar=scar
        fx.wave=self:emitter(a0,'shock',CS(cloud),Nr(.71),Nr(0),0,Vector3.zero,0,{10,69,154,223},{.42,.66,.91,1},.52,1.4)
        fx.wave.Orientation=Enum.ParticleOrientation.FacingCameraWorldUp
    end
    local a=point(anchor,'Impact sparks',C())
    local spark=self:emitter(a,'ember',gradient(bright,gold,rgb(255,92,13)),Nr(.34,1.83),Nr(19,87),134,V(0,-40,0),.26,{1.76,2.42,1.09,.14},{0,.02,.13,1},.85,3.86)
    spark.Orientation=Enum.ParticleOrientation.VelocityParallel
    spark.Squash=NS(-1.04) spark.RotSpeed=Nr(0) spark.Rotation=Nr(0)
    local burst=self:emitter(a,'flare',CS(bright,gold),Nr(.08,.22),Nr(0),0,Vector3.zero,0,{9,22,14,1},{.04,.29,.7,1},1,3.6)
    local shavings=self:emitter(a,'dust',gradient(gray,rgb(122,121,113),stone),Nr(.58,2.12),Nr(5,16),75,V(3,2,-.8),.35,{2,7,10,19},{.34,.51,.74,1},0,.81)
    self.scrape={a=a,spark=spark,burst=burst,smoke=shavings,lt=glow(a,37,gold)}
    self.fall={}
    for j=1,18 do
        local ang=j*2.4
        local x,z=math.sin(ang)*(28+j),math.cos(ang)*(28+j)
        local a=point(anchor,'Falling steel',C(x,F.ground(x,z)+4,z)*CFrame.Angles(0,ang,-.92))
        local dust=self:emitter(a,'dust',gradient(rgb(186,178,160),rgb(122,119,112),rgb(168,162,155)),Nr(2.1,4.6),Nr(16,50),38,V(3,8,-1),.64,{8,26,39,58},{.18,.15,.45,1},0,.93)
        local emb=self:emitter(a,'ember',gradient(hot,gold,rgb(223,93,54)),Nr(.78,2.2),Nr(21,79),83,V(0,-55,0),.12,{1.4,1.8,.78,0},{.05,.23,.52,1},.78,2.6)
        self.fall[j]={dust=dust,emb=emb,lastPos=a.Position}
    end
    self:makeStock()
    return self
end
-- Short luminous paths are attached to actual rotating fragments. Only a
-- portion of shards carry the effect. All emitters are reused between runs.
function Effects:makeStock()
    self.coals={}
    for i=1,12 do
        local a=point(self.anchor,"Hot metal",C())
        local glowFire=self:emitter(a,"fire",gradient(hot,rgb(252,155,43),rgb(214,53,18)),Nr(.32,.93),Nr(3.4,9.8),25,V(4,8,-1),.4,{4.76,6.8,5,.57},{.04,.09,.34,1},.61,1.66)
        local ashCloud=self:emitter(a,"dust",gradient(ash,stone,gray),Nr(1.76,4.58),Nr(3.5,12.5),23,V(4,6,-1.5),.62,{3,6.3,11.3,19},{.23,.34,.71,1},0,.95)
        self.coals[i]={pos=a,flame=glowFire,smoke=ashCloud}
    end
    self.burstPool={} self.flarePool={} self.nextPuff=0
    for i=1,19 do
        local a=point(self.anchor,"Skid",C())
        local dust=self:emitter(a,'dust',gradient(rgb(191,175,147),rgb(154,141,127),rgb(131,120,108)),Nr(.54,1.63),Nr(3,18),74,V(1,3,-1),1.27,{2.68,5.96,10.45,15.74},{.21,.32,.59,1},0,1)
        local spark=self:emitter(a,'ember',CS(hot,gold),Nr(.18,.68),Nr(6,28),89,V(0,-39,0),.52,{1.39,1.51,1,.26},{.13,.14,.29,1},.79,2.62)
        spark.Orientation=Enum.ParticleOrientation.VelocityParallel spark.Squash=NS(-.76)
        self.burstPool[i]={pos=a,dust=dust,spark=spark}
    end
    for i=1,42 do
        local a=point(self.anchor,'Ember A',C(0,-.32,0))
        local b=point(self.anchor,'Ember B',C(0,.32,0))
        local smoke=self:emitter(a,'dust',gradient(rgb(125,104,84),rgb(101,94,90),rgb(146,141,135)),Nr(.4,.95),Nr(.8,3.3),51,V(0,2,0),.44,{1.38,2.92,4.19,5.41},{.34,.42,.68,1},0,.97)
        local trail=Instance.new("Trail")
        trail.Name="Metal streak"
        trail.Attachment0=a trail.Attachment1=b trail.FaceCamera=true
        trail.Color=gradient(hot,gold,rgb(233,88,28))
        trail.LightEmission=.87 trail.LightInfluence=0
        trail.Lifetime=.25 trail.MinLength=.08
        trail.WidthScale=seq({1,.67,.38,0})
        trail.Transparency=seq({.09,.23,.52,1})
        trail.Enabled=false trail.Parent=self.anchor
        self.flarePool[i]={trail=trail,a=a,b=b,smoke=smoke,busy=false}
    end
end
function Effects:join(e,index,velocity)
    if F.graze then return end
    if e.small then
        if index%19~=1 then return end
    elseif index%10~=1 then return end
    for _,q in self.flarePool do
        if q.busy then continue end
        q.busy=true e.fx=q
        local r=e.root
        local w=if e.small then .34 else .63
        local offset=if e.small then Vector3.zero else r.Size*V(.19,.12,.03)
        q.a.Position=offset-V(0,w,0)
        q.b.Position=offset+V(0,w,0)
        q.a.Parent=r q.b.Parent=r
        q.trail.Parent=r
        q.trail:Clear()
        q.trail.Enabled=not e.tower or e.small
        q.smoke.Rate=if e.small then 35 else 51
        return
    end
end
function Effects:leave(e)
    if not e.fx then return end
    local q=e.fx e.fx=nil
    q.trail.Enabled=false q.trail:Clear()
    q.smoke.Rate=0
    q.a.Parent=self.anchor q.b.Parent=self.anchor q.trail.Parent=self.anchor
    q.busy=false
end
function Effects:shower(e,age,v,w)
    if e.fx then
        if age>.43 then e.fx.trail.Enabled=false end
        if age>(if e.small then .79 else 1.13) then e.fx.smoke.Rate=0 end
        if age>2.13 then self:leave(e) end
    end
    local drop=e.prior or v.Y
    e.prior=v.Y
    if e.rebound or age<.12 or drop> -19 or v.Y< -5 then return end
    e.rebound=true
    if e.small and not e.trace then return end
    local p=e.root
    local y=p.Position.Y
    if y>68 then return end
    local c=p.CFrame
    local d=p.Size
    local h=.5*(math.abs(c.RightVector.Y)*d.X+math.abs(c.UpVector.Y)*d.Y+math.abs(c.ZVector.Y)*d.Z)
    self.nextPuff=self.nextPuff%#self.burstPool+1
    local q=self.burstPool[self.nextPuff]
    q.pos.Position=p.Position+V(0,.68-h,0)
    q.dust:Emit(if e.small then 2 else 4)
    if e.tower or drop< -52 then q.spark:Emit(if e.small then 3 else 7) end
end
-- Limited to six warm spots per ground strike, each centred on a stopped piece.
function Effects:rest(e)
    if e.small or e.tower or e.source.pad then return end
    local p=e.root.Position
    local key=e.source.stage
    if not key or ((p-F.contact[key])*V(1,0,1)).Magnitude>173 then return end
    local i0=if key=="S" then 7 else 1
    for i=i0,i0+5 do
        local q=self.coals[i]
        if not q.key then
            q.key=key
            q.pos.Position=p+V(0,.47,0)
            return
        end
        if (q.pos.Position-p).Magnitude<38 then return end
    end
end
function Effects:pause(value,speed)
    if self.paused==value and self.speed==speed then return end
    self.paused=value self.speed=speed
    for _,e in self.emitters do e.TimeScale=if value then 0 else speed end
    for _,q in self.flarePool do q.trail.Lifetime=.25/speed end
end
function Effects:reset(t)
    self.delugeSeek=if t and not F.graze and t>-2.18 and t<9 then t else nil
    for _,e in self.emitters do e:Clear() end
    self.scrape.did=false
    for _,q in self.coals do q.key=nil q.flame.Rate=0 q.smoke.Rate=0 end
    for _,row in self.fall do row.did=false end
    for k,fx in self.impact do
        local p=F.contact[k]
        local offset=p-fx.last
        for _,a in fx.anchors do a.CFrame+=offset end
        fx.last=p
        fx.scar.Parent.CFrame=C(p+V(0,.135,0))
        fx.scar.Transparency=1
        local age=(t or F.start)-F.hit[k]
        fx.did=age>.74
        for _,x in fx.parts do x.lit=age>1.77 end
    end
end
local function recoveryFX(self,t)
    local ease=F.ease
    local function window(a,b,c,d)
        if not F.recovery then return 0 end
        return ease(t,a,b)*(1-ease(t,c,d))
    end
    for k,q in self.catches do
        local b=k=="B"
        local age=t-q.time
        local gain=if b then window(46.85,47.43,63.91,64.26) else window(214.13,214.58,231.81,232.09)
        local shift
        if b then
            shift=(exits.B[2][1]+exits.B[3][1])*.5*ease(t,61.7,62.06)
        else
            local offset=(exits.S[5][1]+exits.S[6][1])*.5
            shift=offset*ease(t,223.85,224.3)+(exits.S[5][1]-offset)*ease(t,230.78,231.1)
        end
        q.a.Position=shift-V(0,2,0)
        local burst=window(q.time-.13,q.time+.14,q.time+.42,q.time+1.28)
        q.flash.Enabled=burst>.01
        if q.flash.Enabled then
            q.residue.Position=shift+V(-9*age,-17-45*burst,-7*age)
            q.flash.Width0=17*burst q.flash.Width1=33*burst
        end
        q.ember.Rate=burst*(b and 41 or 31)
        q.steam.Rate=23*window(q.time-.21,q.time+.23,q.time+1.08,q.time+3.98)
        local vent=if b then window(62.6,63.8,64.2,65.46)+window(82.3,85.1,96.2,99.15) else window(231.3,232.8,233.3,235.83)+window(248,250,252,254)
        for i,v in q.fog do v.Rate=vent*(if i==1 then 4 else 9) end
        if gain>0 or burst>0 then
            self.jets[k].light.Brightness=6.86*gain+3.7*burst
        end
    end
    local b=t<150
    local age=if b then t-59.42 else t-227.6
    local impact=window(59.38,60.82,64.15,66.6)+.59*window(227.88,229.98,232,234.65)
    for i,q in self.clouds do
        local a=age-(q.j-1)*.97
        local strength=if F.recovery and a>0 then ease(a,0,1.09)*(1-ease(a,3.72,7.53)) else 0
        -- Reconstruct the older banks of steam after a seek. Fade back
        -- to physical emitters as the new particles fill the diverters.
        local early=self.delugeSeek and t-self.delugeSeek<3.6
        if early then
            a=t+2.2-(q.j-1)*.85
            strength=ease(a,0,.87)*(1-ease(a,5.12,9.5))*(1-ease(t-self.delugeSeek,.25,3.6))
        end
        q.sheet.Enabled=strength>.003
        if not q.sheet.Enabled then continue end
        local scale=if early then 1.37 elseif b then 1 else .73
        local x=q.side*(78+(1-math.exp(-a*.46))*129)*scale
        local width=(39+26*a)*scale
        local y=math.max(-22,(if early then 21.4 else 14.8)*a-23)+math.sin(q.j*8.1)*8
        local z=q.dz+a*(5.4+2.5*math.sin(i))
        q.a.Position=q.ref:PointToWorldSpace(V(x-width*.72,y,z))
        q.b.Position=q.ref:PointToWorldSpace(V(x+width*.73,y+22,z-3))
        q.sheet.Transparency=seq({.98,1-.55*strength,1-.49*strength,.99})
        q.sheet.Width0=width*1.14 q.sheet.Width1=width*1.46
    end
    return impact
end
function Effects:step(t)
    local ease=F.ease
    for _,e in ipairs(self.engines) do
        local f=F.thrust(e.k,e.id,t)
        if F.recovery and e.k=="S" and t>=44 and t<191 then f=0 end
        e.axis=if F.recovery and f>.005 then vectoring.pose(e.k,e.id,t) else CFrame.identity
        if e.sheet then
            local approach=F.recovery and f>.005 and (e.k=="B" and t>46 or e.k=="S" and t>=214)
            local p=e.sheet
            if approach then
                local flicker=1+.124*math.noise(t*21,e.id,.714)
                local power=math.sqrt(f)
                local length=(if e.k=="B" then 406 else 263)*power*flicker
                local width=(if e.k=="B" then 26 else 30)*(.7+.3*power)
                p.Transparency=math.clamp(1-.915*power,.049,.98)
                p.Size=V(width,length,.041)
                e.half=length*.5
                if not p.Parent then p.Parent=self.anchor end
                f*=.47
            elseif p.Parent then p.Parent=nil end
        end
        local lit=f>.005
        if lit~=e.enabled then
            e.outer.Enabled=lit e.core.Enabled=lit e.throat.Enabled=lit e.enabled=lit
            if not lit then e.head.Rate=0 e.p.Rate=0 e.head:Clear() e.p:Clear() end
        end
        if not lit then continue end
        local v=.91+.11*math.noise(t*27,e.id,8)
        local len=e.r*(if e.sea then 33 else 23)*f*v
        e.a.CFrame=e.axis*C(e.xyz)
        e.b.CFrame=e.axis*C(e.xyz-V(0,len,0))
        e.c.CFrame=e.axis*C(e.xyz-V(0,len*.61,0))
        e.outer.Width0=e.r*5.95*f e.outer.Width1=e.r*9*f
        e.core.Width0=e.r*6.98*f e.core.Width1=e.r*7.65*f
        e.throat.Width0=e.r*1.87*math.sqrt(f)
        e.throat.Width1=e.r*3.3*math.sqrt(f)
        e.head.Rate=34*f e.p.Rate=18*f
    end
    for k,q in self.jets do
        local f=F.thrust(k,if k=="B" then 12 else 1,t)
        if F.recovery and (k=="S" and t>=44 or k=="B" and t>45) then f=0 end
        q.halo.Enabled=f>.008
        if f>0 then
            local width=k=="B" and 63 or 39
            local len=(k=="B" and 249 or 159)*(.95+.15*math.noise(t*19,8))*f
            local turn=if k=="B" and F.recovery then vectoring.pose(k,2,t).Rotation else CFrame.identity
            -- The halo follows the visible inner plume bundle, including
            -- the additional fixed nozzles during the short all-engine burn.
            local mix=turn
            if k=="B" and F.recovery and t>=F.sep then
                local outer=F.thrust(k,14,t)*20
                local inner=F.thrust(k,12,t)*10
                local steering=turn:Lerp(vectoring.pose(k,12,t).Rotation,inner/(3+inner))
                mix=CFrame.identity:Lerp(steering,(3+inner)/(3+inner+outer))
            end
            q.base.CFrame=mix*C(0,-7,0)
            q.tip.CFrame=mix*C(0,-len-10,0)
            q.halo.Width0=width*f q.halo.Width1=width*1.06*f
        end
        q.light.Brightness=5.7*f
        q.tail.Rate=f*29
        q.wake.Rate=f*(if k=="B" then 33*(1-ease(t,3,10)) else 3)
    end
    local ignition=ease(t,-2.2,-.41)*(1-ease(t,3.39,6.43))
    local water=ease(t,-10,-7.96)*(1-ease(t,4,8))
    self.shipVents:step(t)
    local mist=recoveryFX(self,t)
    for _,e in self.steam do
        e[1].Rate=water*12+mist*21
        e[2].Rate=ignition*22
        e[3].Rate=ignition*15*(1-ease(t,.8,3.5))
        e[4].Brightness=ignition*7.2+mist*2.6
    end
    for _,v in self.fumes do v.Rate=ignition*8 end
    for _,v in self.vents do v.Rate=12*(1-ease(t,-1.1,.17)) end
    local h=t-F.sep
    self.stage[1].Rate=if h>-.14 and h<.46 then 132 else 0
    self.stage[2].Rate=if h>-.14 and h<.52 then 62 else 0
    self.stage[3].Brightness=9*ease(h,-.16,0)*(1-ease(h,.25,.77))
    for key,fx in self.impact do
        local dt=t-F.hit[key]
        local tower=F.tower[key]
        fx.scar.Transparency=if dt>0 and not tower then 1-.89*ease(dt,0,.37) else 1
        if dt>=0 and not fx.did then fx.wave:Emit(1) fx.did=true end
        for _,lt in fx.light do lt.Brightness=if dt>=0 then 9*math.exp(-dt*.74) else 0 end
        for _,chunk in fx.parts do
            local age=dt-chunk.time
            if age>=0 and not chunk.lit then
                chunk.lit=true
                chunk.flash:Emit(2) chunk.puff:Emit(16) chunk.smoke:Emit(10) chunk.dust:Emit(17) chunk.emb:Emit(43)
            end
            chunk.smoke.Rate=if age>=.27 and age<(tower and 1.48 or 5.3) then (if tower then 1 else 3*(1-ease(age,1.45,5.3))) else 0
            chunk.small.Rate=if not tower and age>=.29 and age<10 then 6*(1-ease(age,4,10)) else 0
        end
    end
    for i,q in self.coals do
        if not q.key then continue end
        local age=t-F.hit[q.key]
        local level=(.67+.32*math.noise(t*5,i,0))*(1-ease(age,12,18))
        q.flame.Rate=21*level
        q.smoke.Rate=6*level
    end
    local ev=F.events[1]
    local q=self.scrape
    local dt=if ev then t-ev.time else -1
    q.lt.Brightness=if dt>=0 then 8.5*math.exp(-dt*8) else 0
    if dt>=0 and not q.did then
        q.did=true
        q.a.Position=ev.point
        if dt<.42 then
            q.burst:Emit(2) q.spark:Emit(if ev.collapse then 122 else 59) q.smoke:Emit(17)
        end
    end
    q.spark.Rate=if dt>0 and dt<.28 then 82 else 0
    for j,row in self.fall do
        local age=dt-(if ev and ev.collapse then 1.05+j*.202 else 2.91+j*.081)
        local allowed=ev and (ev.collapse or j==3 or j==8)
        if allowed and age>=0 and not row.did then
            row.did=true
            if age<.64 then
                if not ev.collapse then
                    local p=ev.point
                    row.dust.Parent.Position=V(p.X+(j-5)*1.43,F.ground(p.X,p.Z)+1.64,p.Z+4)
                end
                row.dust:Emit(if ev.collapse then 10 else 2)
                row.emb:Emit(if ev.collapse then 18 else 6)
            end
        end
        if dt<0 and row.lastPos then row.dust.Parent.Position=row.lastPos end
    end
end
return Effects
