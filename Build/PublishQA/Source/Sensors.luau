--!optimize 2
-- Ideal virtual instruments at each vehicle centre. Sample the trajectory,
-- not the compressed on-screen clock or the detached orbital render frame.
local F=require(script.Parent.Flight)
local R=require(script.Parent.Recovery)
local Field=require(script.Parent.Magnetic)
local V,C,Y=Vector3.new,CFrame.new,Vector3.yAxis
local mu=3.986004418e14
local Sensors={}
Sensors.__index=Sensors
local function position0(k,t)
    local root,centre,v,p=F.pose(k,t)
    if k=="S" and t>=5 and t<F.meco and not F.graze then
        -- At the top of a pitching stack the centre moves faster than the
        -- booster datum. Differentiate the same flight-path angle as Flight.
        local side=.165*(t-5)^2
        local climb=4.6*t+.105*t*t
        local w=(climb*.33*(t-5)-side*(4.6+.21*t))/(side*side+climb*climb)
        local pitch=math.atan2(side,climb)
        v+=F.bearing:VectorToWorldSpace(V(math.cos(pitch),-math.sin(pitch),0))*(62.20*w)
    end
    return p,centre.Rotation,v,root
end
local function timeScale(k,t,vel)
    if not F.recovery then return 1 end
    if k=="S" and R.hidden(k,t) then
        local _,h=R.space(t)
        -- Match the local circular speed during coast. Blend in and out at
        -- the two camera transitions without changing the reported position.
        local orbitSpeed=math.sqrt(mu/(R.radius+h*1000))
        local speed=1190+(orbitSpeed-1190)*R.ease(t,44,68)
        speed+=(1071-speed)*R.ease(t,163,191)
        return math.max(1,vel.Magnitude/speed)
    elseif k=="B" and t>=129 and t<R.away then
        local _,rate=R.station(t)
        return math.sqrt(1+(rate/1.65)^2)
    end
    return 1
end
local function state(k,t)
    local p,rot,vel,root=position0(k,t)
    local scale=timeScale(k,t,vel)
    return p,rot,vel/scale,scale,root
end
function Sensors.altitudeSpeed(k,t)
    local p,_,vel,_,root=state(k,t)
    local altitude=root.Position.Y/3.5-F.floor
    if F.recovery and k=="S" and R.hidden(k,t) then
        local phase,h=R.space(t)
        altitude=h*1000-root.UpVector:Dot((p-R.base+Y*R.radius).Unit)*26.05-F.floor
    end
    return altitude,vel.Magnitude
end
function Sensors.read(k,t)
    if not F.visible(k) then return nil end
    local online=t<F.hit[k]
    local q=math.min(t,F.hit[k])
    local pos,rotation,vel,scale,root=state(k,q)
    local step=math.min(.038,.015+.005*scale)
    local _,rot1,v1,s1=state(k,q-step)
    local _,rot2,v2,s2=state(k,q+step)
    local dt=(step/3)*(s1+4*scale+s2)
    local axis,angle=rot1:ToObjectSpace(rot2):ToAxisAngle()
    local angular=rotation:VectorToObjectSpace(rot1:VectorToWorldSpace(axis))*(math.deg(angle)/dt)
    local radial=pos-R.base+Y*R.radius
    local gravity=-radial.Unit*(mu/radial:Dot(radial))
    local accel=(v2-v1)/dt
    local magnet=Field.at(pos)
    local alt=pos.Y-F.floor
    if F.recovery and k=="S" and R.hidden(k,t) then
        local _,h=R.space(q)
        alt=h*1000-F.floor
    end
    return {PositionM=pos,VelocityMps=vel,AltitudeM=alt,SpanM=pos.Magnitude,SpeedMps=vel.Magnitude,
        GyroDegS=angular,AccelMps2=rotation:VectorToObjectSpace(accel-gravity),
        FieldUT=rotation:VectorToObjectSpace(magnet),FieldWorldUT=magnet,
        Attitude=rotation,BodyY=rotation.UpVector,GravityMps2=gravity,OriginM=root.Position/3.5,
        KinematicMps2=accel,Online=online,TimeScale=scale}
end
function Sensors.new(play)
    local tree=Instance.new("Folder")
    tree.Name="Telemetry"
    tree:SetAttribute("Reference","Tower 2 at apron height")
    tree:SetAttribute("Axes","X east | Y up | Z south")
    tree:SetAttribute("SensorFrame","Body XYZ | +Y nose")
    tree:SetAttribute("StudsPerMetre",F.k)
    tree.Parent=play
    local self=setmetatable({folder=tree,items={},last=-1e6,values={}},Sensors)
    for k,label in {B="B23",S="S43"} do
        local item=Instance.new("Folder")
        item.Name=label item.Parent=tree self.items[k]=item
    end
    return self
end
function Sensors:step(t,force)
    if not force and math.abs(t-self.last)<.054 and os.clock()-(self.sent or 0)<.10 then return end
    if not force and self.last==t then return end
    self.last=t self.sent=os.clock()
    for k,item in self.items do
        local v=Sensors.read(k,t)
        self.values[k]=v
        if v then
            for name,sample in v do
                if not v.Online and name~="Online" and name~="PositionM" and name~="OriginM" and name~="SpanM" then
                    item:SetAttribute(name,nil)
                else item:SetAttribute(name,sample) end
            end
        else
            for name in item:GetAttributes() do item:SetAttribute(name,nil) end
            item:SetAttribute("Online",false)
        end
    end
    self.folder:SetAttribute("Time",t)
end
return Sensors
