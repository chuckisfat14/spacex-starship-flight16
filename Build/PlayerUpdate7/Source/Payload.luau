-- Flight 16 • 24 individual V3 spacecraft. Times below are seconds of the
-- condensed show. Count means the trailing edge has cleared the outer skin.
local asset=game:GetService("AssetService")
local Portable=require(script.Parent.Portable)
local V,C,A,RGB=Vector3.new,CFrame.new,CFrame.Angles,Color3.fromRGB
local Y,Z=Vector3.yAxis,Vector3.zAxis
local sin,cos,clamp=math.sin,math.cos,math.clamp
local m=3.5
local port=35.23
local pitch=.324
local exits={86.42,89.50,92.50,94.40,96.45,98.90,101.10,103.20,105.40,107.15,109.00,110.58,
    111.92,113.30,114.71,116.02,117.38,118.70,120.00,121.30,122.57,123.77,125.00,126.28}
local cameras={[6]=true,[13]=true,[21]=true}
local P={}
P.__index=P
local function ramp(t,a,b)
    local x=clamp((t-a)/(b-a),0,1)
    return x*x*(3-2*x)
end
function P.count(t)
    for i,d in ipairs(exits) do
        if t<d then return i-1 end
    end
    return #exits
end
function P.open(t)
    return ramp(t,80.2,84.4)*(1-ramp(t,126.53,128.93))
end
-- Both the carrier and the photographic bus use the same phase function.
-- A seek into an ejection produces the same stack height and panel extension.
local function travel(age)
    local x=math.max(0,age+.89)
    -- The exit itself stays in sync with the roller and the counter. Once
    -- clear, compress the drift time along with the rest of the mission.
    -- Integral of a smoothstep velocity ramp, ending in uniform separation.
    local c=math.max(0,age-.065)
    local u=math.min(1,c/1.14)
    local drift=1.14*u^3*(1-.5*u)+math.max(0,c-1.14)
    return (6.57/.77)*(if x<.24 then x*x/.48 else x-.12)+31.5*drift
end
local function at(i,t)
    local age=t-exits[i]
    local d=travel(age)
    local a=math.max(age-.07,0)
    local blend=ramp(a,0,2.76)
    local tilt=-.78*blend
    local f=A(tilt,sin(i*3.97)*.029*blend,.24*sin(i+.036*a)*blend)
    local spread=a*ramp(a,0,1.85)
    local across=sin(i*2.32)*spread*5.24
    local along=a*.72+spread*(1.9+4.32*cos(i*2.62))
    return C(m*V(across,port+along,-d))*f,d
end
local function traveller(template,home,name)
    local part=template:Clone()
    part.Name=name or template.Name
    part.CastShadow=false
    part.Parent=home
    return part
end
local function find(vehicle,n)
    for _,obj in vehicle:GetDescendants() do
        if obj:IsA("MeshPart") and obj.Name==n then return obj end
    end
    error("Missing vehicle panel "..n)
end
function P.new(vehicle,root,source)
    local pack=script.Parent.MissionDetails
    local templates=Portable.model("OrbitParts","Orbital kit",Vector3.zero,function() end,1,pack)
    local metal=find(source,"S43_B20_Payload")
    local closed=find(source,"S43_PayloadDoor")
    local door=traveller(closed,vehicle)
    local self=setmetatable({root=root,door=door,localDoor=vehicle:GetPivot():ToObjectSpace(door.CFrame),
        closed=closed,metal=metal,units={},images={},kit=templates},P)
    local options={}
    for prop,n in {ColorMap="BaseColor",NormalMap="Normal",RoughnessMap="Roughness",MetalnessMap="Metallic"} do
        local im=Portable.image("V3_"..n,pack)
        table.insert(self.images,im)
        options[prop]=Content.fromObject(im)
    end
    local surface=asset:CreateSurfaceAppearanceAsync(options)
    surface.Name="V3 satellite"
    local map={}
    for _,v in templates:GetDescendants() do
        if v:IsA("MeshPart") then
            map[v.Name]=v
            if v.Name~="S43OpenRing" then surface:Clone().Parent=v end
        end
    end
    local ring=map.S43OpenRing
    local steel=metal:FindFirstChildOfClass("SurfaceAppearance")
    if steel then steel:Clone().Parent=ring end
    ring.Color=metal.Color ring.Material=metal.Material
    ring.CFrame=vehicle:GetPivot()*ring.CFrame
    ring.Parent=vehicle
    self.rack=traveller(map.Dispenser,nil)
    self.rack.CFrame=vehicle:GetPivot()*map.Dispenser.CFrame
    self.rack.Parent=vehicle
    self.bar=traveller(map.FeedBar,nil)
    self.cap=traveller(map.Follower,nil)
    self.map=map
    self.travel=Instance.new("Folder")
    self.travel.Name="Starlink V3 • deployed and stowed"
    self.lights={}
    for i=1,2 do
        local v=Instance.new("Attachment")
        v.Name="Dispenser task light"
        v.CFrame=self.rack.CFrame:ToObjectSpace(vehicle:GetPivot()*C((i==1 and -3.16 or 3.16)*m,(port+.3)*m,-1.87*m))
        v.Parent=self.rack
        local l=Instance.new("PointLight")
        l.Color=RGB(246,228,202) l.Range=18 l.Brightness=1.17 l.Enabled=false l.Parent=v
        self.lights[i]=l
    end
    for i=1,#exits do
        local group=Instance.new("Model")
        group.Name=string.format("Starlink_V3_%02d",i)
        group:SetAttribute("Sequence",i)
        group:SetAttribute("ClearanceTime",exits[i])
        local item={group=group,bus=traveller(map.V3Bus,group),wings={}}
        if cameras[i] then item.imager=traveller(map.V3Imager,group) end
        for k=1,2 do item.wings[k]=traveller(map.V3Blanket,nil,if k==1 then "Array L" else "Array R") end
        self.units[i]=item
    end
    return self
end
function P:showBay(on)
    self.closed.LocalTransparencyModifier=if on then 1 else 0
    self.metal.LocalTransparencyModifier=if on then 1 else 0
end
function P:step(pose,t)
    local x=P.open(t)
    local opened=ramp(x,0,.33)
    local lift=ramp(x,.2,1)
    -- First tip the top edge behind the skin, then slide the curved door up.
    self.door.CFrame=pose*C(0,m*1.173*lift,m*(.232*opened+.042*lift))*self.localDoor*A(.245*opened-.233*lift,0,0)
    local busy=t>80.17 and t<129
    for _,v in self.lights do v.Enabled=busy end
    local show=t>80.14 and t<exits[#exits]+6.5
    if not show then
        if self.travel.Parent then self.travel.Parent=nil end
        return
    end
    if not self.travel.Parent then self.travel.Parent=self.root end
    local down,feed=0,0
    local count=P.count(t)
    for _,time in exits do
        local age=t-time
        down+=ramp(age,-.22,.035)
        if age>=-.89 and age<-.23 then
            feed=math.min(3.6,travel(age))*(1-ramp(age,-.405,-.23))
        end
    end
    self.travel:SetAttribute("Deployed",count)
    self.cap.Parent=if busy then self.travel else nil
    self.bar.Parent=if busy then self.travel else nil
    self.cap.CFrame=pose*C(0,(port+math.max(0,(23-down)*pitch)+.239)*m,0)*self.map.Follower.CFrame
    self.bar.CFrame=pose*C(0,port*m,-feed*m)*self.map.FeedBar.CFrame
    for i,item in self.units do
        local age=t-exits[i]
        if age>=6.5 then item.group.Parent=nil continue end
        if not item.group.Parent then item.group.Parent=self.travel end
        local base
        if age<-.89 then
            base=pose*C(0,m*(port+(i-1-down)*pitch),0)
        else
            base=pose*at(i,t)
        end
        local fade=ramp(age,4.9,6.5)
        item.bus.CFrame=base*self.map.V3Bus.CFrame
        item.bus.Transparency=fade
        if item.imager then
            item.imager.CFrame=base*self.map.V3Imager.CFrame
            item.imager.Transparency=fade
        end
        -- The flexible blankets leave their side canisters only after the
        -- folded spacecraft is tens of metres from the aperture.
        local u=ramp(age,1.16,3.6)
        for k,wing in item.wings do
            if u<=.001 then
                if wing.Parent then wing.Parent=nil end
            else
                local side=if k==1 then -1 else 1
                local length=19*u
                local bp=self.map.V3Blanket.Size
                wing.Size=V(length*m,bp.Y,bp.Z)
                wing.CFrame=base*C(side*2.85*m,0,0)*A(0,if k==1 then math.pi else 0,0)
                    *A(0,0,.088*(1-u))*C(.5*length*m,-.002*m,-.011*m)
                wing.Transparency=fade
                if not wing.Parent then wing.Parent=item.group end
            end
        end
    end
end
function P:camera(pose,t,size)
    local eye,aim,up,fov
    -- Coordinates in vehicle metres. The leeward aperture faces local -Z.
    if t<87.78 then
        local x=ramp(t,80,87.8)
        eye=V(8.16-2.65*x,39.47+.46*x,-13.29-4*x)
        aim=V(0,port,-3.65-5.13*ramp(t,85.48,87.78))
        up=Y fov=44
    elseif t<90.85 then
        local q=at(1,t).Position/m
        local d=ramp(t,87.78,90.05)
        eye=q+V(7+8*d,9+26*d,-10-18*d)
        aim=q+V(0,0,1.43*d)
        up=-Z fov=45
    elseif t<94.25 then
        local d=ramp(t,90.85,94.25)
        eye=V(56,104-21*d,-69-31*d)
        aim=V(0,33,-48)
        up=-Z fov=63
    elseif t<98.86 then
        eye=V(2.55,35.64,-2.95)
        aim=V(-1.52,35.8,-1.4)
        up=Y fov=62
    elseif t>=119.74 and t<124.1 then
        eye=V(.14,35.62,-3.873)
        aim=V(.7,35.52,-1.86)
        up=Y fov=79
    elseif t<103.44 then
        -- Reverse view just beyond the trailing edge of the sixth spacecraft.
        local q=at(6,t)
        eye=q:PointToWorldSpace(V(-.66,.058,2.172)*m)/m
        aim=V(0,34.5-7.7*ramp(t,98.86,103.44),-2)
        up=Y fov=69
    elseif t<113.1 then
        local u=ramp(t,103.44,113.1)
        eye=V(-41+18*u,91,-90-12*u)
        aim=V(0,38,-52)
        up=-Z fov=56
    elseif t<116.18 then
        local q=at(13,t).Position/m
        local d=ramp(t,113.1,115.55)
        eye=q+V(-4-11*d,9.12+24*d,-9.65-21*d)
        aim=q
        up=-Z fov=46
    elseif t<119.74 then
        local d=ramp(t,116.18,119.74)
        eye=V(-87,48+19*d,-90)
        aim=V(0,38,-64)
        up=-Z fov=63
    elseif t<129.62 then
        local d=ramp(t,124.1,129.62)
        eye=V(-11.24+4.71*d,40.85,-13.6+1.12*d)
        aim=V(0,port,-5.76+2*d)
        up=Y fov=45
    else
        local d=ramp(t,129.62,134.7)
        eye=V(63,49-17*d,-68)
        aim=V(0,27,-20-9*d)
        up=-Z fov=58
    end
    local lens=pose:PointToWorldSpace(eye*m)
    local look=pose:PointToWorldSpace(aim*m)
    local vertical=pose:VectorToWorldSpace(up)
    local aspect=size.X/math.max(size.Y,1)
    return CFrame.lookAt(lens,look,vertical),look,math.clamp(fov*math.max(1,1.44/aspect),32,96)
end
return P

