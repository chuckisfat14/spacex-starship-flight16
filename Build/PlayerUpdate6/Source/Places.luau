-- Ground visits and R6 character flight. Coordinates in this table are local east, north, up metres.
local F=require(script.Parent.Flight)
local input=game:GetService("UserInputService")
local gui=game:GetService("GuiService")
local FLIGHT_SPEED=440 -- studs per second, the original Fast setting
local DOUBLE_TAP=.34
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
    local function cancelTap() self.tapTime=nil end
    input.WindowFocusReleased:Connect(function() self.blur=true cancelTap() end)
    input.WindowFocused:Connect(function() self.blur=false end)
    input.TextBoxFocused:Connect(cancelTap)
    gui.MenuOpened:Connect(cancelTap)
    player.CharacterRemoving:Connect(function(ch)
        cancelTap()
        if self.body and self.body.ch==ch then self:leave() end
    end)
    return self
end
function Nav:leave()
    self.tapTime=nil
    local body=self.body
    self.body=nil
    if not body then return end
    body.motor:Destroy()
    body.steer:Destroy()
    body.anchor:Destroy()
    if body.root.Parent then
        body.root.AssemblyLinearVelocity=Vector3.zero
        body.root.AssemblyAngularVelocity=Vector3.zero
    end
    local hum=body.hum
    if hum.Parent and hum.Health>0 then
        hum.AutoRotate=true
        hum.PlatformStand=false
        hum:ChangeState(Enum.HumanoidStateType.Freefall)
    end
end
local function flat(cf)
    local f=cf.LookVector
    local h=V(f.X,0,f.Z)
    return if h.Magnitude>.001 then h.Unit else Vector3.yAxis:Cross(cf.RightVector).Unit
end
function Nav:lift(ch,root,hum)
    root.Anchored=false
    hum.Sit=false
    hum.Jump=false
    hum.AutoRotate=false
    hum.PlatformStand=true
    local mount=Instance.new("Attachment")
    mount.Name="FlyCentre"
    mount.Parent=root
    local drive=Instance.new("LinearVelocity")
    drive.Name="FlyVelocity"
    drive.Attachment0=mount
    drive.RelativeTo=Enum.ActuatorRelativeTo.World
    drive.VelocityConstraintMode=Enum.VelocityConstraintMode.Vector
    drive.VectorVelocity=Vector3.zero
    drive.ForceLimitsEnabled=false
    drive.Parent=root
    local aim=Instance.new("AlignOrientation")
    aim.Name="FlyUpright"
    aim.Mode=Enum.OrientationAlignmentMode.OneAttachment
    aim.Attachment0=mount
    aim.CFrame=CFrame.lookAt(Vector3.zero,flat(self.cam.CFrame))
    aim.MaxTorque=math.huge
    aim.Responsiveness=30
    aim.MaxAngularVelocity=14
    aim.Parent=root
    self.body={ch=ch,root=root,hum=hum,anchor=mount,motor=drive,steer=aim}
    -- A cinematic or elevator may have held the character anchored.
    local own=script.Parent:FindFirstChild("RiderOwnership")
    if own then own:FireServer(false) end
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
function Nav:place(index,fly)
    local route=self.st.route or destinations
    self.index=((index-1)%#route)+1
    local spec=route[self.index]
    local ch=self.player.Character
    local root=ch and ch:FindFirstChild("HumanoidRootPart")
    local hum=ch and ch:FindFirstChildOfClass("Humanoid")
    self:leave()
    self.st.fly=fly
    self.st.place=spec[1]
    if not root or not hum or hum.Health<=0 then return end
    local cam=self.cam
    local eye,at=if fly then spec[4] else spec[2],spec[3]
    local dir=V(at.X-eye.X,0,at.Z-eye.Z).Unit
    root.Anchored=false
    ch:PivotTo(CFrame.lookAt(eye,eye+dir))
    root.AssemblyLinearVelocity=Vector3.zero
    root.AssemblyAngularVelocity=Vector3.zero
    hum.AutoRotate=true
    -- Keep the platform camera for orbit, zoom, first person and touch.
    cam.CameraSubject=hum
    cam.CameraType=Enum.CameraType.Custom
    cam.FieldOfView=70
    local pitch=if fly then (at-eye).Unit.Y else math.clamp((at-eye).Unit.Y*.72-.14,-.38,.137)
    local ray=dir*math.sqrt(1-pitch*pitch)+V(0,pitch,0)
    local aim=eye+V(0,2.25,0)
    cam.CFrame=CFrame.lookAt(aim-ray*11.5,aim)
    cam.Focus=C(aim)
    if fly then self:lift(ch,root,hum) end
end
-- A single press remains a normal jump on foot. Only a second, distinct
-- press changes the flight constraints. Never reposition the avatar or camera.
function Nav:jumpTap(device)
    local ch=self.player.Character
    local root=ch and ch:FindFirstChild("HumanoidRootPart")
    local hum=ch and ch:FindFirstChildOfClass("Humanoid")
    if not self.st.walk or self.st.riderWaiting or self.st.rider or self.blur
        or gui.MenuIsOpen or input:GetFocusedTextBox() or not root or root.Anchored
        or not hum or hum.Health<=0 then
        self.tapTime=nil
        return false
    end
    local now=os.clock()
    if self.tapTime and self.tapDevice==device and now-self.tapTime<=DOUBLE_TAP then
        self.tapTime=nil
        if self.st.fly then
            self:leave()
            self.st.fly=false
        else
            root.AssemblyLinearVelocity=Vector3.zero
            root.AssemblyAngularVelocity=Vector3.zero
            self:lift(ch,root,hum)
            self.st.fly=true
        end
        return true
    end
    self.tapTime=now
    self.tapDevice=device
    return false
end
local function down(key)
    return if input:IsKeyDown(key) then 1 else 0
end
local keys=Enum.KeyCode
function Nav:step(dt)
    local cam=self.cam
    local p=cam.CFrame.Position
    local lift=F.ground(p.X,p.Z)+.85
    local at=cam.Focus.Position
    if cam.CameraType==Enum.CameraType.Custom and p.Y<lift and (p-at).Magnitude>1.2 and at.Y>lift then
        cam.CFrame=CFrame.lookAt(V(p.X,lift,p.Z),at)
    end
    local b=self.body
    if not (self.st.fly and b and b.root.Parent and b.hum.Health>0) then return end
    local forward=cam.CFrame.LookVector
    local right=cam.CFrame.RightVector
    local yaw=flat(cam.CFrame)
    -- Places is nonmodal. Stop thrust for chat and the Roblox system menu only.
    local blocked=self.blur or gui.MenuIsOpen or input:GetFocusedTextBox()~=nil
    local v=Vector3.zero
    if not blocked then
        local x=down(keys.D)-down(keys.A)
        local z=down(keys.W)-down(keys.S)
        if x==0 and z==0 and not input.KeyboardEnabled then
            -- Native touch thumbstick input is already rotated around the
            -- vertical axis. Project it back onto the camera's pitched basis.
            local stick=b.hum.MoveDirection
            x=stick:Dot(yaw:Cross(Vector3.yAxis))
            z=stick:Dot(yaw)
        end
        v=forward*z+right*x
    end
    local old=b.motor.VectorVelocity
    local goal=if v.Magnitude>.05 then v.Unit*FLIGHT_SPEED else Vector3.zero
    local vel=if blocked then Vector3.zero else old:Lerp(goal,1-math.exp(-math.min(dt,.1)*(if v.Magnitude<.01 then 22 else 11)))
    if vel.Magnitude<.08 then vel=Vector3.zero end
    -- Stay inside the surveyed play area. Stop at its edges without
    -- teleporting the body each frame or carrying momentum back to Walk.
    local pos=b.root.Position
    local floor=F.ground(pos.X,pos.Z)+3.1
    local function limit(a,u,lo,hi)
        return math.clamp(u,math.min(0,(lo-a)*9),math.max(0,(hi-a)*9))
    end
    b.motor.VectorVelocity=V(limit(pos.X,vel.X,-38380,4340),limit(pos.Y,vel.Y,floor,4500),limit(pos.Z,vel.Z,-8580,20620))
    b.steer.CFrame=CFrame.lookAt(Vector3.zero,yaw)
end
return Nav
