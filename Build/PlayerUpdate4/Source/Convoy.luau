--!optimize 2
-- A paired self-propelled modular transporter. Only eight source meshes are
-- decoded. Wheels and vehicles share mesh content, with independent steering.
local rs=script.Parent
local R=require(rs.Recovery)
local Portable=require(rs.Portable)
local PBR=require(rs.pbr)
local V,C,A,RGB=Vector3.new,CFrame.new,CFrame.Angles,Color3.fromRGB
local K,Y=3.5,Vector3.yAxis
local white,warm,amber,red,blue,green=RGB(215,232,255),RGB(255,223,181),RGB(255,162,48),RGB(255,43,31),RGB(34,102,255),RGB(56,245,169)
local Convoy={}
Convoy.__index=Convoy
local function group(parent,name)
    local m=Instance.new("Model")
    m.Name=name m.WorldPivot=CFrame.identity m.Parent=parent
    return m
end
local function bar(parent,name,p,size,color)
    local o=Instance.new("Part")
    o.Name=name o.Anchored=true o.CanQuery=false o.CanCollide=false o.CanTouch=false
    o.Size=size*K o.CFrame=C(p*K) o.Color=color o.Material=Enum.Material.Metal
    o.Parent=parent
    return o
end
local function lamp(parent,p,size,color,range,bright,dir,angle)
    local o=bar(parent,"Lens",p,size,color)
    o.Material=Enum.Material.Neon o.CastShadow=false
    local f
    if range then
        f=Instance.new(if dir then "SpotLight" else "PointLight")
        f.Range=math.min(range*K,60) f.Color=color f.Brightness=(bright or 2)*.225
        if dir then
            o.CFrame=CFrame.lookAt(p*K,(p+dir)*K,if math.abs(dir.Unit.Y)>.99 then Vector3.zAxis else Y)
            f.Angle=angle or 76
        end
        f.Parent=o
    end
    return o,f
end
local function flash(self,parent,p,size,color,seq,range,gain,period)
    local o,f=lamp(parent,p,size,color,range,gain)
    table.insert(self.blinks,{o,f,seq,gain,period or .81})
end
local function escort(self,name,police,offset)
    local m=group(self.all,name)
    local rig=group(m,"Coachwork")
    local body=self.stock.Escorts[police and "Patrol" or "Pilot"]:Clone()
    body.Parent=rig
    local tyres={}
    for _,dz in {-1.792,1.902} do
        local axle=self.stock["Wheel sets"].Pickup_Axle:Clone()
        axle.Parent=m
        table.insert(tyres,{axle,dz})
    end
    for _,k in {-1,1} do
        lamp(rig,V(.83*k,1.062,2.878),V(.31,.152,.047),white,16.9,6,V(.06*k,-.143,1),51)
        lamp(rig,V(.912*k,1.058,-2.875),V(.142,.169,.046),red,3.1,1.3)
        flash(self,rig,V(.48*k,2.118,0),V(.46,.128,.291),if not police then amber elseif k==1 then red else blue,
            if k==1 then .05 else .55,9.45,6.2,if police then .83 else 1.23)
        if police then flash(self,rig,V(.398*k,.98,2.9),V(.146,.068,.041),if k==1 then blue else red,
            if k==1 then .05 else .55,3.75,2.5,.83) end
    end
    table.insert(self.escorts,{m=m,rig=rig,tyres=tyres,offset=offset})
end
local function placeEscort(row,s,t)
    local off=row.offset
    local d=s+off
    local p,a,slope
    if off<0 and (t<129 or d<18) then
        -- The roadblock vehicle waits parallel to the outer guardrail.
        -- Let the rear axle bank clear before merging behind the load.
        local u=if t<=129 then 0 else math.clamp((s-13)/27,0,1)
        local dir=A(0,R.roadYaw,0)
        local start=R.track(0)+dir:VectorToWorldSpace(V(6.531,0,-3.935))
        local stop,heading=R.track(18)
        local t2,t3=u*u,u*u*u
        local v=A(0,heading,0).ZVector*27
        p=start:Lerp(stop,3*t2-2*t3)+v*(t3-t2)
        local motion=(stop-start)*(6-6*u)+v*(3*u-2)
        a=R.roadYaw+(math.atan2(motion.X,motion.Z)-R.roadYaw)*R.ease(u,0,.19)
        slope=0
        d=(p-start).Magnitude-(stop-start).Magnitude+18
    elseif d>4247 then
        -- The two leading pickups fan into the open service yard instead of
        -- carrying straight on through the bay door.
        p,a=R.track(4247,2)
        local u=d-4247
        local length=if off>28 then 33.4 else 24.2
        local z=math.min(u,length)
        local k=R.ease(z,0,13)
        p+=V(.79*z+2.2*k,0,.66*z-6.8*k)
        a+=(1.31-a)*k
        slope=0 d=4247+z
    else
        p,a,slope=R.track(d,1.9)
    end
    local cf=C(p*K)*A(0,a,0)*A(-slope,0,0)
    row.rig:PivotTo(cf)
    for _,ax in row.tyres do ax[1]:PivotTo(cf*C(0,.427*K,ax[2]*K)*A(d/.427,0,0)) end
end
function Convoy.new(progress)
    local reserve=rs:WaitForChild("GroundStock")
    local stock=Portable.model("Fleet","Transport library",Vector3.zero,progress,3,reserve)
    local painted,count=PBR.paint({stock},function(path) return Portable.image(path,reserve.Maps) end)
    assert(count==painted and count==8,"Transport surface library incomplete")
    local all=group(nil,"Flight 16 convoy")
    local self=setmetatable({all=all,stock=stock,axles={},posts={},escorts={},blinks={}},Convoy)
    local body=group(all,"B23 transport stand")
    self.uplighting={}
    for _,obj in stock.Carrier:GetChildren() do obj:Clone().Parent=body end
    self.ring=body
    self.trucks={}
    for _,k in {-1,1} do
        local rig=group(all,k==-1 and "West SPMT" or "East SPMT")
        local module=stock.Platform[k==-1 and "SPMT_West" or "SPMT_East"]:Clone()
        module.Parent=rig
        table.insert(self.trucks,rig)
        for i=1,12 do
            local axle=stock["Wheel sets"].SPMT_Axle:Clone()
            axle.Name=string.format("Steerable axle %02d",i)
            axle.Parent=all
            local dz=(i-6.5)*1.26
            local x=k*3.42
            table.insert(self.axles,{axle,dz,x})
            if i%2==1 then
                lamp(rig,V(4.985*k,1.268,dz),V(.063,.069,.138),amber)
            end
        end
        for _,l in {-1,1} do
            local z=4.33*l
            local x=3.38*k
            bar(rig,"Lifting head",V(x,1.618,z),V(1.48,.143,1.064),RGB(55,64,77))
            local rod=bar(all,"Level compensator",Vector3.zero,V(.69,.5,.83),RGB(141,151,167))
            table.insert(self.posts,{rod,x,z})
            lamp(rig,V(4.45*k,1.26,8.198*l),V(.362,.158,.052),if l==1 then white else red,12.4,4.5,V(.095*k,-.34,l),85)
            flash(self,rig,V(4.61*k,2.415,7.89*l),V(.142,.144,.133),amber,k*.23,5,2.8)
        end
    end
    for i=0,7 do
        local a=math.pi*i/4
        local u=V(math.sin(a),0,math.cos(a))
        local _,f=lamp(body,u*5.66+Y*5.95,V(.503,.113,.05),white,17.1,7,V(0,1,0)-u*.197,76)
        table.insert(self.uplighting,f)
        lamp(body,u*6.18+Y*5.25,V(.205,.078,.047),warm,10.8,2.75,u*.68-Y,102)
        if i%2==0 then
            local go=lamp(body,u*5.638+Y*7.85,V(.46,.261,.114),green,6,2.1)
            table.insert(self.blinks,{go,go:FindFirstChildOfClass("PointLight"),0,2.1,0})
        end
    end
    escort(self,"Road escort",true,37)
    escort(self,"Pilot truck",false,19)
    escort(self,"Rear escort",true,-22)
    self.all:SetAttribute("SPMTs",2)
    self.all:SetAttribute("AxleLines",24)
    self.all:SetAttribute("Escorts",3)
    return self
end
function Convoy:step(t,enabled)
    if not enabled or t<84 then
        if self.all.Parent then self.all.Parent=nil end
        return
    end
    if not self.all.Parent then self.all.Parent=workspace end
    for _,q in self.blinks do
        local on
        if q[5]==0 then on=t>=122 and t<130 else
            local u=(t/q[5]+q[3])%1
            on=t<170 and (u<.104 or u>.165 and u<.268)
        end
        if on~=q[6] then
            q[1].Transparency=if on then 0 else 1
            if q[2] then q[2].Enabled=on end
            q[6]=on
        end
    end
    local p,a,slope,s,rate=R.convoy(t)
    local d=(workspace.CurrentCamera.CFrame.Position-p*K).Magnitude
    local f=math.clamp((d-295)/352,0,1)
    local bright=1.575*(1-.88*f*f*(3-2*f))
    if not self.bright or math.abs(self.bright-bright)>.009 then
        for _,src in self.uplighting do src.Brightness=bright end
        self.bright=bright
    end
    if self.all:GetAttribute("Loaded")~=(t>=122) then self.all:SetAttribute("Loaded",t>=122) end
    if self.last==s and self.outbound==(t>=129) then return end
    self.last=s self.outbound=t>=129
    local level=R.loadHeight(s)
    local top=C((p+Y*level)*K)*A(0,a,0)
    local base=C(p*K)*A(0,a,0)*A(-slope,0,0)
    self.ring:PivotTo(top)
    for _,m in self.trucks do m:PivotTo(base) end
    for _,post in self.posts do
        local height=math.max(.19,1.992+level-1.65-post[3]*math.sin(slope))
        post[1].Size=V(.714,height,.879)*K
        post[1].CFrame=top*C(post[2]*K,(1.992-height*.5)*K,post[3]*K)
    end
    for _,row in self.axles do
        local wheel,yaw=R.track(s+row[2],2.3)
        local pos=(base*C(row[3]*K,0,row[2]*K)).Position
        local spin=(s+row[3]*math.sin(yaw-a))/.473
        row[1]:PivotTo(C(pos.X,(wheel.Y+.473)*K,pos.Z)*A(0,yaw,0)*A(spin,0,0))
    end
    for _,row in self.escorts do placeEscort(row,s,t) end
    self.all:SetAttribute("Metres",s)
    self.all:SetAttribute("Arrived",t>=R.away)
end
return Convoy
