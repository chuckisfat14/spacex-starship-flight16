-- Ground visits and free camera. Coordinates in this table are local east, north, up metres.
local F=require(script.Parent.Flight)
local input=game:GetService("UserInputService")
local V,C=Vector3.new,CFrame.new
local function site(x,y,z) return V(x,z,-y)*3.5 end
local destinations={
    {"Pad 2",V(0,5,199),V(0,244,67),V(477,242,458)},
    {"Starhopper",site(68.8,128.4,-11.7),site(68,169,-5),site(36,120,18)},
    {"Pad 1",site(263.9,84.4,-11.7),site(333,-102,61),site(173,34,83)},
    {"Starbase sign",site(-3095.2,-1566.3,-11.7),site(-3124,-1550,-10),site(-3073,-1594,6)},
    {"Gigabay",site(-2778.7,-1239.1,-11.7),site(-2943,-1260,43),site(-2664,-1462,142)},
    {"Mega Bays",site(-3118.6,-1102.8,-11.7),site(-3045,-1135,31),site(-3234,-992,101)},
    {"Rocket Garden",site(-3197.1,-1248.3,-11.7),site(-3224,-1245,18),site(-3115,-1320,55)},
    {"Starbase Village",site(-2197,-544,-11.7),site(-2244,-511,-8.6),site(-2098,-566,118)},
    {"Massey's",site(-9151,-5049.8,-11.7),site(-9208,-5120,-6),site(-9061,-5271,109)}
}
local Nav={points=destinations}
Nav.__index=Nav
function Nav.new(st,cam,player)
    local self=setmetatable({st=st,cam=cam,player=player,index=1},Nav)
    local pointer,previous
    local function active() return st.walk and st.fly and not st.menu end
    input.InputBegan:Connect(function(i,handled)
        if handled or not active() then return end
        if i.UserInputType==Enum.UserInputType.MouseButton2 or i.UserInputType==Enum.UserInputType.MouseButton1 or i.UserInputType==Enum.UserInputType.Touch then pointer=i previous=input:GetMouseLocation() end
    end)
    input.InputEnded:Connect(function(i)
        if i==pointer or pointer and pointer.UserInputType~=Enum.UserInputType.Touch and i.UserInputType==pointer.UserInputType then pointer=nil end
    end)
    input.InputChanged:Connect(function(i,handled)
        if not active() then return end
        if i.UserInputType==Enum.UserInputType.MouseWheel and not handled then
            self.fov=math.clamp(self.fov-i.Position.Z*4,16,88)
        elseif pointer and (i==pointer or i.UserInputType==Enum.UserInputType.MouseMovement) then
            local pos=input:GetMouseLocation()
            local delta=if i.UserInputType==Enum.UserInputType.Touch or not previous then Vector2.new(i.Delta.X,i.Delta.Y) else pos-previous
            previous=pos
            self.yaw-=delta.X*.0028*(self.fov/60)
            self.pitch=math.clamp(self.pitch-delta.Y*.0028*(self.fov/60),-1.54,1.54)
        end
    end)
    input.WindowFocusReleased:Connect(function() pointer=nil previous=nil end)
    return self
end
function Nav:aim(eye,at)
    local look=(at-eye).Unit
    self.yaw=math.atan2(-look.X,-look.Z)
    self.pitch=math.asin(look.Y)
    self.pos=eye
    self.fov=60
end
function Nav:route()
    local route=table.clone(destinations)
    self.index=1
    local recent=-math.huge
    local function add(row,t)
        table.insert(route,row)
        if t>recent then self.index=#route recent=t end
    end
    if self.st.wreck then
        for _,ev in F.events do
            if ev.time>self.st.t then continue end
            local row
            if ev.collapse then
                row={"Tower wreckage",site(30,-10,1.6),V(0,30,12),V(168,103,160)}
            else
                row={"Tower scrape",site(18,-15,1.6),ev.point,ev.point+V(80,3,56)}
            end
            add(row,ev.time)
        end
        for _,key in {"B","S"} do
            if F.graze or self.st.t<F.hit[key] or F.tower[key] and F.tower[key].collapse then continue end
            local at=F.contact[key]
            local name=if key=="S" then "Ship wreckage" else "Booster wreckage"
            add({name,at+V(-101,5,86),at+V(0,8,0),at+V(-155,118,214)},F.hit[key])
        end
    end
    self.st.route=route
end
function Nav:place(index,fly,here)
    local route=self.st.route or destinations
    self.index=((index-1)%#route)+1
    local spec=route[self.index]
    local ch=self.player.Character
    local root=ch and ch:FindFirstChild("HumanoidRootPart")
    local hum=ch and ch:FindFirstChildOfClass("Humanoid")
    self.st.fly=fly
    self.st.place=spec[1]
    local eye,at=spec[2],spec[3]
    if fly then
        local p=if here and root then root.Position+V(0,6,0) else spec[4]
        if here then at=p+self.cam.CFrame.LookVector*100 end
        self.cam.CameraType=Enum.CameraType.Scriptable
        if root then root.Anchored=true end
        self:aim(p,at)
        self:step(0)
    elseif root and hum then
        ch:PivotTo(CFrame.lookAt(eye,V(at.X,eye.Y,at.Z)))
        root.AssemblyLinearVelocity=V(0,0,0)
        root.AssemblyAngularVelocity=V(0,0,0)
        hum.AutoRotate=true root.Anchored=false
        self.cam.CameraSubject=hum
        self.cam.CameraType=Enum.CameraType.Custom
        self.cam.FieldOfView=70
        local forward=V(at.X-eye.X,0,at.Z-eye.Z).Unit
        local pitch=math.clamp((at-eye).Unit.Y*.72-.14,-.38,.137)
        local dir=forward*math.sqrt(1-pitch*pitch)+V(0,pitch,0)
        local aim=eye+V(0,2.25,0)
        self.cam.CFrame=CFrame.lookAt(aim-dir*11.5,aim)
        self.cam.Focus=C(aim)
    end
end
function Nav:step(dt)
    if not self.st.fly then
        local cam=self.cam
        local p=cam.CFrame.Position
        local lift=F.ground(p.X,p.Z)+.85
        local at=cam.Focus.Position
        if cam.CameraType==Enum.CameraType.Custom and p.Y<lift and (p-at).Magnitude>1.2 and at.Y>lift then
            cam.CFrame=CFrame.lookAt(V(p.X,lift,p.Z),at)
        end
        return
    end
    local move=if self.st.menu or input:GetFocusedTextBox() then Vector3.zero else self.motion or Vector3.zero
    local x,y,z=move.X,move.Y,move.Z
    local rot=CFrame.fromOrientation(self.pitch,self.yaw,0)
    local speed=({12,90,906})[(self.st.cruise or 1)+1]
    local v=rot.RightVector*x+rot.LookVector*z+V(0,y,0)
    self.pos+=v/math.max(1,v.Magnitude)*speed*math.min(dt,.075)
    local p=self.pos
    self.pos=V(math.clamp(p.X,-38380,4340),math.clamp(p.Y,F.ground(p.X,p.Z)+1.16,4500),math.clamp(p.Z,-8580,20620))
    self.cam.CFrame=C(self.pos)*rot
    self.cam.Focus=C(self.pos+rot.LookVector*128)
    self.cam.FieldOfView=self.fov
end
return Nav
