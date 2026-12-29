-- Client-side, like the stage trajectories. Physics runs in a local frame
-- fixed to the hardpoint. Whole-world jumps at orbit entry and exit never
-- enter the constraint solver. Only the visible avatar changes coordinates.
local players=game:GetService("Players")
local run=game:GetService("RunService")
local input=game:GetService("UserInputService")
local player=players.LocalPlayer
local F=require(script.Parent.Flight)
local Rider={}
Rider.__index=Rider
local V,C=Vector3.new,CFrame.new
local X,Y,Z=Vector3.xAxis,Vector3.yAxis,Vector3.zAxis
local zero=Vector3.zero
local rgb=Color3.fromRGB
local clamp,sin,cos=math.clamp,math.sin,math.cos
local metal=Enum.Material.Metal
local grid=Enum.Material.DiamondPlate
local dark=rgb(34,45,55)
local iron=rgb(64,79,89)
local zinc=rgb(151,165,170)
local white=rgb(232,240,239)
local amber=rgb(193,148,59)
local steel=rgb(126,149,155)
local startY,topY=35,282.8
local feet=6.2
local lineLength=7.6
local bodyOrder={"Torso","Head","Left Arm","Right Arm","Left Leg","Right Leg"}
local function ease(n)
    local v=clamp(n,0,1)
    return v*v*(3-2*v)
end
local function ramp(t,a,b) return ease((t-a)/(b-a)) end
local function mount(dir,y,mountRadius)
    return CFrame.fromMatrix(dir*mountRadius+Y*y,Y:Cross(dir),Y,dir)
end
local stages={
    -- Leave room under the rider for the transporter's walkway, guard
    -- rails and lamps once B23 is seated in the cradle.
    B={short="B23",name="Super Heavy",deck=startY,
       seat=mount(Z,startY+feet-12.95,15.76)},
    S={short="S43",name="Starship",deck=topY,
       seat=mount(V(.6,0,.8),topY+feet-266,15.824)}
}
local function claim(free)
    local remote=script.Parent:FindFirstChild("RiderOwnership")
    if remote then remote:FireServer(free==true) end
end

local function make(name,parent,props)
    local obj=Instance.new(name)
    if props then
        for k,v in props do obj[k]=v end
    end
    obj.Parent=parent
    return obj
end
local function part(parent,name,cf,size,color,mat,solid)
    local p=Instance.new("Part")
    p.Name=name
    p.Size=size
    p.CFrame=cf
    p.Color=color
    p.Material=mat or metal
    p.Anchored=true
    p.CanCollide=solid==true
    p.CanTouch=false
    p.CanQuery=solid==true
    p.CastShadow=solid==true
    p.TopSurface=Enum.SurfaceType.Smooth
    p.BottomSurface=Enum.SurfaceType.Smooth
    p.Parent=parent
    return p
end
local function fasten(parent,cf,name)
    return make("Attachment",parent,{CFrame=cf,Name=name})
end
local function boardPrompt(on,action,object,reach,callback)
    local prompt=make("ProximityPrompt",on,{
        Name="Board",Style=Enum.ProximityPromptStyle.Default,KeyboardKeyCode=Enum.KeyCode.E,GamepadKeyCode=Enum.KeyCode.ButtonX,
        ClickablePrompt=true,RequiresLineOfSight=false,HoldDuration=.38,
        MaxActivationDistance=reach,ObjectText=object,ActionText=action
    })
    prompt.Triggered:Connect(function(p)
        if p==player then callback() end
    end)
    return prompt
end
-- Temporary walk-up scaffold. Walkable floors have one smooth collision
-- plane per flight and separate stair treads, so avatars do not snag.
local function span(parent,name,a,b,width,height,color,mat,solid,lower)
    local d=b-a
    local middle=(a+b)*.5
    local cf=CFrame.lookAt(middle,b,if math.abs(d.Unit.Y)>.97 then X else Y)
    if lower then cf*=C(0,-height*.5,0) end
    return part(parent,name,cf,V(width,height,d.Magnitude+.036),color,mat,solid)
end
local function support(parent,a,b,w,color)
    return span(parent,"Bracing",a,b,w,w,color or iron)
end
local function rail(parent,a,b,col)
    local color=col or amber
    local n=math.max(1,math.ceil((b-a).Magnitude/10))
    span(parent,"Kick plate",a+Y*.213,b+Y*.213,.142,.534,iron)
    span(parent,"Knee rail",a+Y*1.672,b+Y*1.672,.126,.126,zinc)
    span(parent,"Handrail",a+Y*3.318,b+Y*3.318,.156,.156,color)
    local guard=span(parent,"Fall arrest",a+Y*1.741,b+Y*1.741,.226,3.98,dark,metal,true)
    guard.Transparency=1
    guard.CastShadow=false
    for j=0,n do
        local p=a:Lerp(b,j/n)
        part(parent,"Stanchion",C(p+Y*1.498),V(.206,3.667,.206),zinc)
    end
end
local function bridge(parent,a,b,width,color,steps)
    local side=(b-a):Cross(Y).Unit
    local floor=span(parent,"Catwalk",a,b,width,.653,iron,grid,true,true)
    if steps then
        for i=1,steps do
            local p=a:Lerp(b,(i-1)/steps)
            local q=a:Lerp(b,i/steps)
            -- The stair collision surface passes through each tread centre.
            local h=(p.Y+q.Y)*.5
            span(parent,"Tread",p+Y*(h-p.Y),q+Y*(h-q.Y),width-.14,.155,
                if i==1 or i==steps then color else zinc,grid,false,true)
        end
    end
    for _,s in {-1,1} do
        local delta=side*s*(width*.5-.105)
        rail(parent,a+delta,b+delta,color)
        local k=delta-Y*.814
        span(parent,"Stringer",a+k,b+k,.29,.805,dark)
    end
    return floor
end
local function floor(parent,x1,x2,z1,z2,y)
    return part(parent,"Landing",C((x1+x2)*.5,y-.393,(z1+z2)*.5),
        V(x2-x1+.042,.786,z2-z1+.042),iron,grid,true)
end
local function arrow(parent,x,y,z,dx,dz,color)
    local d=V(dx,0,dz).Unit
    local s=d:Cross(Y)
    local p=V(x,y+.068,z)
    for _,side in {-1,1} do
        span(parent,"Route",p-d*.951+s*1.473*side,p+d*.613,.437,.062,color,Enum.Material.SmoothPlastic)
    end
end
local function sign(parent,at,normal,rows,col,width)
    -- Flat, non-emissive printed plates mounted at handrail height.
    local cf=CFrame.lookAt(at,at+normal)
    local h=.231+#rows*.604
    local panel=part(parent,"Deck marker",cf,V(width*.662,h,.094),rgb(45,54,58),metal)
    local face=make("SurfaceGui",panel,{
        Name="Stencil",Face=Enum.NormalId.Front,SizingMode=Enum.SurfaceGuiSizingMode.PixelsPerStud,
        PixelsPerStud=62,LightInfluence=.49,MaxDistance=88
    })
    for i,t in rows do
        local prop=(i-1)/#rows
        make("TextLabel",face,{
            AnchorPoint=Vector2.new(0,.5),Position=UDim2.fromScale(.048,prop+.5/#rows),
            Size=UDim2.fromScale(.904,.757/#rows),BackgroundTransparency=1,Text=t,
            TextColor3=white,Font=Enum.Font.GothamBold,TextScaled=true
        })
    end
    return panel
end
local function railSign(parent,foot,normal,rows,col,width)
    local mid=foot+Y*2.534
    support(parent,foot,mid-Y*.56,.123)
    return sign(parent,mid+normal.Unit*.142,normal,rows,col,width)
end
local function scaffold(parent)
    -- Both paths start on the south apron at the existing Pad 2 foot spawn.
    bridge(parent,V(0,.081,192.5),V(0,startY,154.5),11,amber,43)
    floor(parent,-5.5,5.5,134.69,154.5,startY)
    rail(parent,V(-5.394,startY,134.74),V(-5.394,startY,154.5))
    rail(parent,V(5.394,startY,134.74),V(5.394,startY,144.5))
    rail(parent,V(-5.394,startY,134.74),V(5.394,startY,134.74))
    for _,p in {V(-5.192,startY,152.1),V(5.192,startY,152.1),V(-5.192,startY,139),V(5.192,startY,139)} do
        support(parent,p,V(p.X,10,p.Z),.556)
    end
    railSign(parent,V(-5.32,startY,141.67),V(.47,0,1),{"B23","BOOSTER"},amber,6.96)
    railSign(parent,V(9.45,startY,144.64),V(-.32,0,1),{"S43   →","TOWER  02"},steel,7.26)
    arrow(parent,0,startY,146.2,0,-1,amber)
    arrow(parent,4.2,startY,149.5,1,0,steel)
    bridge(parent,V(5.5,startY,149.5),V(33.5,startY,149.5),10,steel)
    floor(parent,33.5,43.5,144.5,154.5,startY)
    rail(parent,V(33.5,startY,154.39),V(43.39,startY,154.39),steel)
    rail(parent,V(43.39,startY,144.5),V(43.39,startY,154.39),steel)
    arrow(parent,38.5,startY,149.5,0,-1,steel)
    bridge(parent,V(38.5,startY,144.5),V(38.5,startY,24),10,steel)
    for _,z in {149.5,116,82,46} do
        local y=startY
        local foot=if z==149.5 then -42 elseif z==116 then 9.83 else 0
        for _,s in {-1,1} do
            local x=38.5+s*4.55
            support(parent,V(x,y-.366,z),V(x,foot,z),.757)
            support(parent,V(x,foot,z),V(77-x,y-.53,z),.335)
        end
    end
    -- Tower service scaffold. 12 bays at 5.9 metres each. The stair
    -- flights run on opposite edges and have 10-stud turning landings.
    local stairs=make("Folder",parent,{Name="Tower 2 ascent"})
    local rise=(topY-startY)/24
    for _,x in {34.14,51.86,63.86} do
        for _,z in if x>60 then {14.2,23.8} else {-14.8,23.8} do
            support(stairs,V(x,0,z),V(x,topY+5.1,z),.615,zinc)
        end
    end
    for i=0,12 do
        local y=startY+i*2*rise
        floor(stairs,34,52,14,24,y)
        rail(stairs,V(34.105,y,14),V(34.105,y,24),steel)
        if i~=0 and i~=12 then
            rail(stairs,V(51.895,y,14),V(51.895,y,24),steel)
            rail(stairs,V(34,y,23.895),V(52,y,23.895),steel)
            arrow(stairs,43,y,19,-1,0,steel)
        end
        if i==0 then
            rail(stairs,V(43,y,23.895),V(52,y,23.895),steel)
            rail(stairs,V(43,y,14.08),V(52,y,14.08),steel)
            railSign(stairs,V(34.15,y,15.8),V(.661,0,1),{"STAIRS","12  LEVELS"},steel,7.4)
            railSign(stairs,V(51.73,y,14.12),V(-.48,0,1),{"LIFT  →","S43"},steel,7.4)
        elseif i==12 then
            rail(stairs,V(34,y,23.895),V(43,y,23.895),steel)
            rail(stairs,V(34,y,14.08),V(43,y,14.08),steel)
            arrow(stairs,47.5,y,19,0,1,steel)
            railSign(stairs,V(39.3,y,23.89),V(.8,0,-1),{"S43","GANGWAY"},steel,6.4)
            break
        end
        bridge(stairs,V(38.5,y,14),V(38.5,y+rise,-5),9,steel,13)
        local half=y+rise
        floor(stairs,34,52,-15,-5,half)
        rail(stairs,V(34,half,-14.895),V(52,half,-14.895),steel)
        for _,x in {34.105,51.895} do rail(stairs,V(x,half,-15),V(x,half,-5),steel) end
        arrow(stairs,43,half,-10,1,0,steel)
        sign(stairs,V(43,half+2,-14.678),Z,{string.format("%02d  /  12   →",i+1)},steel,6.96)
        bridge(stairs,V(47.5,half,-5),V(47.5,half+rise,14),9,steel,13)
        for _,side in {-1,1} do
            local z=if side<0 then -14.856 else 23.855
            local yy=if side<0 then half else y
            if side<0 and i==11 then continue end
            if side>0 and i==0 then continue end
            support(stairs,V(34.3,yy,z),V(51.84,yy+rise*2,z),.311)
        end
        -- Tie the access frame into the east face of the tower.
        support(stairs,V(34.05,y,-4.37),V(24.82,y,-4.37),.497)
        support(stairs,V(34.05,y,-4.37),V(24.82,y-7.58,-4.37),.322)
    end
    -- Upper catwalk projects beneath the parked catch carriage on the
    -- opposite side from the quick disconnect, clear of both Ship flaps.
    bridge(parent,V(47.5,topY,24),V(47.5,topY,129.25),9,steel)
    floor(parent,42.5,52,129.25,139.25,topY)
    rail(parent,V(51.896,topY,129.25),V(51.896,topY,139.25),steel)
    rail(parent,V(42.5,topY,139.145),V(52,topY,139.145),steel)
    arrow(parent,47.5,topY,134.25,-1,0,steel)
    bridge(parent,V(42.5,topY,134.25),V(10.49,topY,134.25),10,steel)
    rail(parent,V(10.599,topY,129.25),V(10.599,topY,139.25),steel)
    for _,s in {-1,1} do
        local x=47.5+s*4.234
        support(parent,V(x,topY-5.67,24),V(x,topY-5.67,134),.37)
        for i=0,9 do
            local z=24+i*11
            support(parent,V(x,topY-.54,z),V(x,topY-5.67,z+5.5),.28)
            support(parent,V(x,topY-.54,z+11),V(x,topY-5.67,z+5.5),.28)
        end
        support(parent,V(x,topY-58,24),V(x,topY-5.67,86),.842)
        support(parent,V(x,topY-5.67,134),V(x,topY-.54,134),.37)
    end
    railSign(parent,V(24,topY,129.47),V(.5,0,1),{"S43","BOARDING"},steel,8.66)
end

local function placeGate(lift)
    local up=lift.up
    lift.gates[1].Parent=if lift.time or up then lift.group else nil
    lift.gates[2].Parent=if lift.time or not up then lift.group else nil
    lift.prompt.ActionText=if up then "Return to pad" else "Ride lift"
    lift.prompt.Enabled=not lift.time
end
local function elevator(self,parent)
    local cage=make("Model",parent,{Name="Service lift"})
    local lift={group=parent,cage=cage,up=false,gates={}}
    for i,y in {startY,topY} do
        local gate=make("Folder",parent,{Name="Gate "..i})
        rail(gate,V(51.91,y,14),V(51.91,y,24),amber)
        lift.gates[i]=gate
    end
    local p=floor(cage,-6,6,-5,5,0)
    p.PivotOffset=C(0,.393,0)
    cage.PrimaryPart=p
    for _,s in {-1,1} do
        rail(cage,V(-5.98,0,4.87*s),V(5.83,0,4.87*s),amber)
        support(cage,V(5.84,0,4.528*s),V(5.84,7.13,4.528*s),.298)
    end
    rail(cage,V(5.83,0,-5),V(5.83,0,5),amber)
    sign(cage,V(5.731,4.68,0),-X,{"02   /   LIFT"},steel,6.84)
    support(cage,V(5.84,7.13,-4.528),V(5.84,7.13,4.528),.354)
    local box=part(cage,"Lift controls",C(3.918,2.889,0),V(.764,1.68,1.428),dark)
    support(cage,V(3.918,0,0),V(3.918,2.71,0),.315)
    part(cage,"Call button",C(3.50,2.889,0),V(.1,.44,.44),amber,Enum.Material.SmoothPlastic)
    lift.prompt=boardPrompt(box,"Ride lift","Tower 2  /  S43",9.25,function()
        if not self:canBoard() or lift.time then return end
        local ch=player.Character
        local root=ch and ch:FindFirstChild("HumanoidRootPart")
        if not root or (root.Position-box.Position).Magnitude>9.58 then return end
        lift.time=0
        lift.ch=ch
        root.Anchored=true
        root.AssemblyLinearVelocity=zero
        root.AssemblyAngularVelocity=zero
        ch.Humanoid.AutoRotate=false
        placeGate(lift)
    end)
    cage:PivotTo(C(58,startY,19))
    placeGate(lift)
    return lift
end
function Rider:liftStep(dt)
    local lift=self.lift
    if not lift then return end
    if not lift.time then
        if lift.up and not self:gantryOpen() then
            lift.up=false
            lift.cage:PivotTo(C(58,startY,19))
            placeGate(lift)
        end
        return
    end
    local ch=player.Character
    local root=ch and ch:FindFirstChild("HumanoidRootPart")
    if not root or ch~=lift.ch or not self:atPad() then
        lift.time=nil
        lift.ch=nil
        lift.up=false
        lift.cage:PivotTo(C(58,startY,19))
        placeGate(lift)
        return
    end
    lift.time=math.min(5.8,lift.time+math.min(.1,dt))
    local progress=ease(lift.time/5.8)
    local y=startY+(topY-startY)*(if lift.up then 1-progress else progress)
    lift.cage:PivotTo(C(58,y,19))
    local stand=V(57.2,y+3.072,19)
    ch:PivotTo(CFrame.lookAt(stand,stand-X))
    if lift.time>=5.8 then
        lift.time=nil
        lift.up=not lift.up
        lift.ch=nil
        ch.Humanoid.AutoRotate=true
        root.Anchored=false
        claim()
        root.AssemblyLinearVelocity=zero
        placeGate(lift)
        -- Give an arriving player a clear view of the open gangway.
        local aim=if lift.up then V(46.74,y+2.86,27.246) else V(40.67,y+3.1,22.3)
        local cam=workspace.CurrentCamera
        local eye=stand+(stand-aim).Unit*8.64+Y*2.286
        cam.CFrame=CFrame.lookAt(eye,stand+Y*.478)
        cam.Focus=C(stand+Y*.478)
    end
end
-- The gantry belongs to the prelaunch scene. Flying only disables the
-- on-foot interactions. The Places selection is not the avatar's position.
function Rider:gantryOpen()
    local s=self.st
    return s.walk and not s.wreck and s.t<0
end
function Rider:atPad()
    return self:gantryOpen() and not self.st.fly
end
function Rider:canBoard()
    return self:atPad() and not self.st.menu and not self.ride
end
function Rider:build()
    local group=make("Folder",nil,{Name="Temporary boarding gantry"})
    self.group=group
    self.docks={}
    scaffold(group)
    self.lift=elevator(self,group)
    for kind,d in stages do
        local home=self.models[kind]:GetPivot()*d.seat
        local anchor=fasten(self.models[kind].PrimaryPart,d.seat,"Rope endpoint")
        local prompt=boardPrompt(anchor,"Attach",d.short.."  /  "..d.name,9.98,function()
            if self.ride then
                if self.ride.kind==kind and self.st.riderWaiting and not self.st.menu then self:detach() end
            else
                self:attach(kind)
            end
        end)
        self.docks[kind]={prompt=prompt,home=home,anchor=anchor}
    end
end

-- A local, single-player performance. The player's actual humanoid and
-- Motor6Ds remain the source of the motion. The anchored drawing copy has
-- the player’s clothing and accessories. It displays the solved poses at the
-- same hardpoint on the normal or orbit model without imparting velocity.
local function bodyRig(ch)
    local h=ch and ch:FindFirstChildOfClass("Humanoid")
    if not h or h.RigType~=Enum.HumanoidRigType.R6 or h.Health<=0 then return end
    local root=ch:FindFirstChild("HumanoidRootPart")
    local torso=ch:FindFirstChild("Torso")
    if not root or not torso then return end
    local rootJoint=root:FindFirstChild("RootJoint")
    if not rootJoint or not rootJoint:IsA("Motor6D") then return end
    local bodies={}
    for i,name in bodyOrder do
        local p=ch:FindFirstChild(name)
        if not p then return end
        bodies[i]=p
    end
    local motors={}
    for _,name in {"Neck","Left Shoulder","Right Shoulder","Left Hip","Right Hip"} do
        local m=torso:FindFirstChild(name)
        if not m or not m:IsA("Motor6D") or m.Part0~=torso or not m.Part1 then return end
        table.insert(motors,m)
    end
    return {ch=ch,hum=h,root=root,torso=torso,rootJoint=rootJoint,bodies=bodies,motors=motors}
end
local function stash(r)
    local h=r.hum
    r.was={WalkSpeed=h.WalkSpeed,JumpPower=h.JumpPower,JumpHeight=h.JumpHeight,
        AutoRotate=true,RequiresNeck=h.RequiresNeck,PlatformStand=h.PlatformStand,
        EvaluateStateMachine=h.EvaluateStateMachine}
    r.saved={}
    for _,p in r.ch:GetDescendants() do
        if p:IsA("BasePart") then
            r.saved[p]={p.Transparency,p.CanCollide,p.LocalTransparencyModifier}
        end
    end
    h.RequiresNeck=false
    h.WalkSpeed=0
    h.JumpPower=0
    h.JumpHeight=0
    h.AutoRotate=false
    h.Jump=false
    h:Move(zero,false)
    h.PlatformStand=true
    h:ChangeState(Enum.HumanoidStateType.Physics)
    h.EvaluateStateMachine=false
end
local function drawRig(r)
    -- Preserve the player's complete avatar. Clothing, body meshes, face
    -- decals and each equipped accessory come from this actual character.
    local old=r.ch.Archivable
    r.ch.Archivable=true
    local display=r.ch:Clone()
    r.ch.Archivable=old
    assert(display,"R6 avatar unavailable")
    display.Name="Tethered R6"
    local humanoid=display:FindFirstChildOfClass("Humanoid")
    if humanoid then
        humanoid.RequiresNeck=false
        humanoid.EvaluateStateMachine=false
        humanoid.DisplayDistanceType=Enum.HumanoidDisplayDistanceType.None
    end
    local sources,parts,offsets,frames={},{},{},{}
    local function add(p,b,offset)
        p.Anchored=true
        p.CanCollide=false
        p.CanQuery=false
        p.CanTouch=false
        p.LocalTransparencyModifier=0
        table.insert(sources,b)
        table.insert(parts,p)
        table.insert(offsets,offset)
    end
    local driver={}
    for _,v in display:GetChildren() do
        if v:IsA("Tool") then v:Destroy() end
    end
    for i,b in r.bodies do
        local copy=display[bodyOrder[i]]
        add(copy,b,CFrame.identity)
        driver[copy]=b
    end
    add(display.HumanoidRootPart,r.torso,CFrame.identity)
    for _,p in display:GetDescendants() do
        if not p:IsA("BasePart") or driver[p] or p==display.HumanoidRootPart then continue end
        local accessory=p:FindFirstAncestorOfClass("Accessory") or p:FindFirstAncestorOfClass("Hat")
        local handle=accessory and accessory:FindFirstChild("Handle") or p
        local weld=handle:FindFirstChild("AccessoryWeld")
        local owner=weld and (driver[weld.Part0] and weld.Part0 or weld.Part1)
        if not owner or not driver[owner] then
            for _,a in handle:GetChildren() do
                if not a:IsA("Attachment") then continue end
                for node in driver do
                    if node:FindFirstChild(a.Name) then owner=node break end
                end
                if owner and driver[owner] then break end
            end
        end
        if not owner or not driver[owner] then owner=display.Head end
        add(p,driver[owner],owner.CFrame:ToObjectSpace(p.CFrame))
    end
    for _,v in display:GetDescendants() do
        if v:IsA("LuaSourceContainer") or v:IsA("JointInstance") or v:IsA("WeldConstraint")
            or v:IsA("Sound") or v:IsA("AudioPlayer")
            or v:IsA("Constraint") or v:IsA("Animator") or v:IsA("Tool") then v:Destroy() end
    end
    for p in r.saved do p.Transparency=1 end
    local clip=fasten(parts[1],C(0,.276,-.507),"Tether")
    local hardpoint=r.anchor
    -- Both ends are attachments on existing parts. No solid mount,
    -- decoration, illuminated detail or extra ledge is added to the ship.
    local web=make("Beam",display,{
        Name="Rope",Attachment0=hardpoint,Attachment1=clip,Segments=26,
        Width0=.168,Width1=.168,FaceCamera=true,LightEmission=0,
        LightInfluence=0,Transparency=NumberSequence.new(0),
        Color=ColorSequence.new(rgb(0,0,0))
    })
    local fill=fasten(parts[1],C(0,2.1,2.4),"Rider fill")
    make("PointLight",fill,{Color=rgb(201,223,238),Range=8.3,Brightness=.436,Shadows=false})
    r.sources,r.parts,r.offsets,r.frames=sources,parts,offsets,frames
    r.display=display
    r.eye,r.clip,r.web=hardpoint,clip,web
end
local function endpoint(r,p,cf,name)
    local a=fasten(p,cf,name)
    table.insert(r.attachments,a)
    return a
end
local function angular(r,p,at,axis)
    return endpoint(r,p,CFrame.fromMatrix(at,axis,X),"R6 socket")
end
local function sockets(r)
    -- A local wall stands in for the cylindrical skin near the harness.
    -- Keep the solve near the server's last known character position, in
    -- the clear air south of both docks and above the highest pad obstacle.
    -- The scaffold and walk colliders have already been removed by launch.
    local well=make("Folder",workspace,{Name="R6 frame"})
    r.well=well
    local base=V(if r.kind=="S" then 12.75 else 0,r.spec.deck+19,166)
    r.base=base
    local gap=if r.kind=="B" then .648 else .075
    local wall=part(well,"Hull",C(base-Z*(1-gap)),V(26,28,2),dark,metal,true)
    wall.Transparency=1
    wall.CastShadow=false
    wall.CustomPhysicalProperties=PhysicalProperties.new(1,.17,.036)
    local pin=fasten(wall,C(0,0,1-gap),"Pin")
    r.attachments={}
    r.forces={}
    r.sockets={}
    r.pairs={}
    local chest=endpoint(r,r.torso,C(0,.276,-.507),"Tether")
    r.rope=make("RopeConstraint",well,{
        Name="Safety line",Attachment0=pin,Attachment1=chest,Length=lineLength,
        Thickness=.168,Color=BrickColor.new("Really black"),Restitution=.045,Visible=false,Enabled=false
    })
    for i,p in r.bodies do
        local massPoint=endpoint(r,p,CFrame.identity,"Mass centre")
        r.forces[i]=make("VectorForce",well,{
            Name="Apparent weight",Attachment0=massPoint,ApplyAtCenterOfMass=true,
            RelativeTo=Enum.ActuatorRelativeTo.World,Enabled=false
        })
    end
    for i,m in r.motors do
        local neck=i==1
        local arm=i==2 or i==3
        local axis=if neck then Y else -Y
        -- Move hip centres inward to the middle of the thighs. Unlike
        -- animation pivots these socket centres remain load bearing.
        local a,b=m.C0.Position,m.C1.Position
        if not arm and not neck then
            a-=X*b.X
            b-=X*b.X
        end
        local cone=if neck then 32 elseif arm then 119 else 68
        local twist=if neck then 49 elseif arm then 90 else 37
        local d=make("BallSocketConstraint",well,{
            Name=m.Name,Attachment0=angular(r,m.Part0,a,axis),
            Attachment1=angular(r,m.Part1,b,axis),Enabled=false,
            LimitsEnabled=true,UpperAngle=cone,TwistLimitsEnabled=true,
            TwistLowerAngle=-twist,TwistUpperAngle=twist,Restitution=.026,
            MaxFrictionTorque=if neck then .46 elseif arm then .076 else .165
        })
        table.insert(r.sockets,d)
        table.insert(r.pairs,make("NoCollisionConstraint",well,{Name=m.Name,Part0=m.Part0,Part1=m.Part1}))
    end
    -- Side-by-side block legs have a shared planar edge at rest.
    table.insert(r.pairs,make("NoCollisionConstraint",well,{Name="Thighs",Part0=r.bodies[5],Part1=r.bodies[6]}))
end
-- If Studio suspends an assembly during a network ownership change, move
-- the same constraints onto six private, local body shapes. The R6 wearer
-- still has disabled motors and follows those solved poses, limb for limb.
local function transfer(r,bodies)
    local dest={}
    for i,p in r.bodies do dest[p]=bodies[i] end
    for _,a in r.attachments do a.Parent=dest[a.Parent] end
    for _,pair in r.pairs do
        pair.Part0=dest[pair.Part0]
        pair.Part1=dest[pair.Part1]
    end
    r.drivers=if bodies==r.original then nil else dest
    r.bodies=bodies
    r.torso=bodies[1]
end
local function localSolve(r)
    local shapes={}
    r.original=r.bodies
    r.root.Anchored=true
    for i,p in r.original do
        local clone=part(r.well,p.Name,p.CFrame,p.Size,dark,Enum.Material.Plastic,true)
        clone.Transparency=1
        clone.CastShadow=false
        clone.CustomPhysicalProperties=p.CurrentPhysicalProperties
        p.CanCollide=false
        if i~=1 then p.Anchored=true end
        shapes[i]=clone
    end
    transfer(r,shapes)
    for i,p in shapes do
        p.Anchored=false
        p.AssemblyLinearVelocity=V(if i%2==0 then 3.5 else .1,-1.86,1.46)
        p.AssemblyAngularVelocity=V(.435,.167,i*.185)
    end
end
local function syncBodies(r)
    if not r.original then return end
    r.root.CFrame=r.torso.CFrame
    for i=2,6 do r.original[i].CFrame=r.bodies[i].CFrame end
end
local function releaseLocal(r)
    if not r.original then return end
    local shapes=r.bodies
    transfer(r,r.original)
    r.original=nil
    for _,p in shapes do p:Destroy() end
end
local function setFrozen(r,locked)
    if r.locked==locked then return end
    r.locked=locked
    if locked then
        local saved={}
        for i,p in r.bodies do
            saved[i]={p.AssemblyLinearVelocity,p.AssemblyAngularVelocity}
        end
        r.motion=saved
        r.root.Anchored=true
        for i=if r.original then 1 else 2,6 do r.bodies[i].Anchored=true end
    else
        for i=if r.original then 1 else 2,6 do r.bodies[i].Anchored=false end
        if not r.original then r.root.Anchored=false end
        for i,p in r.bodies do
            local m=r.motion and r.motion[i]
            p.AssemblyLinearVelocity=if m then m[1] else zero
            p.AssemblyAngularVelocity=if m then m[2] else zero
        end
        r.motion=nil
    end
end
local function stand(r)
    if r.ragdoll then claim(false) end
    r.ragdoll=false
    r.locked=false
    r.motion=nil
    r.rope.Enabled=false
    for _,socket in r.sockets do socket.Enabled=false end
    for _,force in r.forces do force.Enabled=false end
    releaseLocal(r)
    r.root.Anchored=true
    r.root.CanCollide=false
    r.root.AssemblyLinearVelocity=zero
    r.root.AssemblyAngularVelocity=zero
    r.rootJoint.Transform=CFrame.identity
    for _,m in r.motors do m.Enabled=false end
    local home=C(r.base+V(0,3-feet,4.67))
    r.root.CFrame=home
    r.torso.CFrame=home
    for _,p in r.bodies do
        p.CanCollide=false
        p.Anchored=false
        p.AssemblyLinearVelocity=zero
        p.AssemblyAngularVelocity=zero
    end
    for _,m in r.motors do
        m.Transform=CFrame.identity
        m.Part1.CFrame=home*m.C0*m.C1:Inverse()
        m.Enabled=true
    end
    r.ch:PivotTo(home)
end
local function release(r)
    r.ragdoll=true
    r.locked=true
    for _,m in r.motors do m.Enabled=false end
    for _,p in r.bodies do p.CanCollide=true end
    for _,q in r.sockets do q.Enabled=true end
    for _,force in r.forces do force.Enabled=true end
    r.rope.Enabled=true
    setFrozen(r,false)
    claim(true)
    r.still=0
    r.previous=r.torso.Position
    -- The first shake releases the boots and leaves each limb free.
    for i,p in r.bodies do
        local sign=if i%2==0 then 1 else -1
        p.AssemblyLinearVelocity=V(1.8+sign*1.7,-1.86,1.46)
        p.AssemblyAngularVelocity=V(sign*.515,.485,sign*.594)
    end
end
local function forces(r,t,speed,dt)
    local ship=r.kind=="S"
    local rec=r.rec
    local vacuum=if ship then ramp(t,rec.orbitIn-3,rec.orbitIn+1)*(1-ramp(t,rec.orbitOut-15,rec.orbitOut-2)) else 0
    local impulse=if vacuum>0 then rec.thrust("S",5,t) else 0
    local space=vacuum*(1-impulse)
    local catch=if ship then rec.shipCatch else rec.boostCatch
    local descent=ramp(t,catch-33,catch-18)*(1-ramp(t,catch-6,catch+.05))
    local thrust=ramp(t,-1.6,.5)*(1-ramp(t,F.meco-1,F.meco+.18))
    local sep=math.exp(-((t-F.sep)^2)*2.68)
    local burn=math.exp(-((t-(catch-5.5))^2)*.071)
    local breeze=.14+(thrust*.82+descent*1.2+.5*burn+sep*1.28)
    local dtSample=.109
    local cf,_,vel=F.pose(r.kind,t)
    local _,_,before=F.pose(r.kind,t-dtSample)
    -- Convert trajectory acceleration from m/s². The production timing
    -- compresses long coast segments, so limit the stage frame's peak g.
    local reaction=(cf*r.spec.seat):VectorToObjectSpace((before-vel)*(3.5/dtSample)-Y*34.335)
    if reaction.Magnitude>132 then reaction=reaction.Unit*132 end
    local air=V(18.7*sin(t*2.996)+7.2*sin(t*7.818),-5.46,18.86+7.653*sin(4.215*t))*breeze
    local free=V(1.166*sin(t*.43),1.15*cos(t*.38),.91+1.116*sin(t*.46))
    -- The accelerated orbital backdrop is a time-lapse. Derivatives of
    -- that lap would swamp the physical constraints. Use the actual burn
    -- envelope instead, with unpowered limbs floating between relights.
    local coil=V(1.615*sin(t*2.314),-34.26,7.477+2.35*cos(t*3.118))
    local weight=(reaction+air):Lerp(free:Lerp(coil,impulse),vacuum)
    local damping=(.796+.227*breeze)*(1-space)+.077*space
    if t>catch+.34 then damping+=.68 end
    local ratio=speed/(r.speed or speed)
    r.speed=speed
    for i,p in r.bodies do
        local velNow=p.AssemblyLinearVelocity*ratio
        if velNow.Magnitude>48*speed then velNow=velNow.Unit*48*speed end
        if ratio~=1 or p.AssemblyLinearVelocity.Magnitude>48*speed then p.AssemblyLinearVelocity=velNow end
        local a=p.AssemblyAngularVelocity*ratio
        local loss=math.exp(-math.min(.08,dt)*speed*(.193+.356*(1-space)))
        p.AssemblyAngularVelocity=if a.Magnitude>13.4*speed then a.Unit*13.4*speed else a*loss
        local side=if i%2==0 then 1 else -1
        local fan=V(sin(t*4.628+i*1.73)*7.35+side*3.4,2.894*sin(t*6.292+i),5.86*cos(t*5.184+i))
        local flutter=fan*(if i<=2 then .098 else 1)*((1-space)*breeze+space*.063)
        local f=(weight+flutter)*speed^2-velNow*damping*speed+Y*workspace.Gravity
        local mass=p.AssemblyMass
        if mass<math.huge then r.forces[i].Force=f*mass end
    end
end
function Rider:simulate(dt)
    local r=self.ride
    if not r then return end
    if r.ch~=player.Character or not r.root.Parent or r.hum.Health<=0 then
        self:cancel()
        return
    end
    local s,t=self.st,self.st.t
    r.hum.Jump=false
    r.hum:Move(zero,false)
    if not r.ragdoll then release(r) end
    local freeze=not s.walk and (s.pause or s.menu or s.ended)
    setFrozen(r,freeze==true)
    if freeze then return end
    if not r.original then
        local moving=r.torso.AssemblyLinearVelocity.Magnitude>.082
        local stuck=(r.previous-r.torso.Position).Magnitude<.00002
        r.still=if moving and stuck then r.still+math.min(.07,dt) else 0
        r.previous=r.torso.Position
        if r.still>.116 then localSolve(r) end
    end
    if (r.torso.Position-r.base).Magnitude>13.55 then
        -- A network ownership hand-off or a teleport from a test command
        -- can invalidate the local frame. Re-seat once at the hardpoint.
        r.corrections+=1
        stand(r)
        release(r)
    end
    forces(r,t,if s.riderWaiting then 1 else s.speed or 1,dt)
end

local function drawing(r,home,t)
    syncBodies(r)
    local frame=home*C(-r.base)
    for i,source in r.sources do
        local body=if r.drivers then r.drivers[source] else source
        r.frames[i]=frame*body.CFrame*r.offsets[i]
    end
    if not r.display.Parent then r.display.Parent=workspace end
    workspace:BulkMoveTo(r.parts,r.frames,Enum.BulkMoveMode.FireCFrameChanged)
    local d=r.clip.WorldPosition-r.eye.WorldPosition
    local len=d.Magnitude
    local loose=math.sqrt(math.max(0,lineLength^2-len^2))*.345
    local free=if r.kind=="S" then ramp(t,r.rec.orbitIn-2,r.rec.orbitIn+8)*(1-ramp(t,r.rec.orbitOut-12,r.rec.orbitOut)) else 0
    if free>0 then free*=1-r.rec.thrust("S",5,t) end
    local bend=home:VectorToWorldSpace(V(free*.64*sin(t*.686),-1+free*(1+.456*cos(t*.644)),.318+free*.576))*loose
    local start=d*.335+bend
    local finish=d*.335-bend
    if start.Magnitude>.002 then r.eye.Axis=r.eye.Parent.CFrame:VectorToObjectSpace(start.Unit) end
    if finish.Magnitude>.002 then r.clip.Axis=r.clip.Parent.CFrame:VectorToObjectSpace(finish.Unit) end
    r.web.CurveSize0=start.Magnitude
    r.web.CurveSize1=finish.Magnitude
    return len
end
local function riderView(self,r,home,orbit,dt)
    local t=self.st.t
    local cam=workspace.CurrentCamera
    local body=r.torso.Position-r.base
    local held=not self.st.walk and (self.st.pause or self.st.menu or self.st.ended)
    local alpha=if held then 0 else 1-math.exp(-dt*7.274)
    r.target=if r.target and math.abs(t-r.last)<.51 then r.target:Lerp(body,alpha) else body
    r.last=t
    -- A camera locked to the stage keeps the local rider and the rope
    -- endpoint at constant scale through the origin swap. The tile face points
    -- towards Earth while in orbit. Looking back across the curved skin
    -- lets the horizon pass behind the player without obscuring them.
    local lift=ramp(t,-.39,1.833)
    local space=if r.kind=="S" then ramp(t,r.rec.orbitIn-8,r.rec.orbitIn+7)*(1-ramp(t,r.rec.orbitOut-7,r.rec.orbitOut+6)) else 0
    local touchdown=if r.kind=="S" then r.rec.shipCatch else r.rec.boostCatch
    local settle=ramp(t,touchdown-13,touchdown+2)
    local start=1-ramp(t,-9.93,-4.58)
    local drift=clamp((t+10)*.021,0,1)
    local yaw=.626-.349*space+.165*start+drift*.055*sin(t*.21)
    local pitch=.205+.131*(1-lift)+.092*settle
    if orbit then
        -- Keep the limb clear of the hull silhouette during the roll to
        -- retrograde. Use physical zenith before the near-Earth lens
        -- correction. The hardpoint anchors both camera frames.
        local normal=home:VectorToObjectSpace(-Y)
        local dip=(self.orbit.dip or math.acos(6371/(6371+(self.orbit.altitude or 275))))-math.rad(13.5)
        local horizontal=math.max(.1,math.sqrt(normal.X^2+normal.Z^2)*cos(pitch))
        local ratio=(sin(dip)+normal.Y*sin(pitch))/horizontal
        local view=-math.atan2(normal.X,normal.Z)-math.asin(clamp(ratio,-1,1))
        local lock=ramp(t,r.rec.orbitIn,r.rec.orbitIn+4.75)*(1-ramp(t,r.rec.orbitOut-6,r.rec.orbitOut))
        yaw+=(clamp(view,.116,1.194)-yaw)*lock
    end
    yaw+=r.yaw
    pitch+=r.pitch
    local distance=(15.906+2.212*lift+1.634*settle+1.95*start+2.816*space)*r.zoom
    local ratio=cam.ViewportSize.X/math.max(cam.ViewportSize.Y,1)
    distance*=clamp(.903/math.max(ratio,.44),1,1.88)
    -- Engine response is shared with the other camera modes.
    local target=r.target*.693+V(0,-.435,0)
    local pos=target+V(cos(yaw)*cos(pitch),sin(pitch),sin(yaw)*cos(pitch))*distance
    pos=V(pos.X,pos.Y,math.max(1.658,pos.Z))
    local now=home*CFrame.lookAt(pos,target)
    cam.CameraType=Enum.CameraType.Scriptable
    cam.CFrame=now
    cam.Focus=C(home:PointToWorldSpace(target))
    cam.FieldOfView=53.8+4.436*lift+1.115*space
    if orbit then
        self.orbit:refresh(cam)
    else
        self.director.haze(now.Position.Y)
        if r.kind=="S" and self.orbit and self.orbit.backdrop then self.orbit:backdrop(cam,t) end
    end
end
function Rider:attach(kind)
    if not self:canBoard() or self.lift.time then return end
    local d=self.docks[kind]
    local r=bodyRig(player.Character)
    if not d or not r then return end
    local delta=r.root.Position-d.home.Position
    if delta.Magnitude>10.55 or delta.Y < -5.68 or delta.Y>1.8 then return end
    -- Keep the player in Walk until they choose Launch. The rope and
    -- body solver are already active, even with the mission clock stopped.
    self.st.riderWaiting=true
    self.st.cam=0
    r.kind=kind
    r.anchor=d.anchor
    r.host=self.models[kind].PrimaryPart
    r.spec=stages[kind]
    r.yaw,r.pitch,r.zoom=0,0,1
    r.rec=require(script.Parent.Recovery)
    r.corrections=0
    self.group.Parent=nil
    self.ride=r
    self.st.rider=kind
    stash(r)
    drawRig(r)
    sockets(r)
    stand(r)
    release(r)
    self.marker:SetAttribute("RiderStage",kind)
    self.marker:SetAttribute("RiderRig","R6")
    self:step(0)
end
function Rider:beginLaunch()
    if not self.ride or not self.st.riderWaiting or self.ride.ch~=player.Character then return false end
    self.st.riderWaiting=nil
    self.docks[self.ride.kind].prompt.Enabled=false
    return true
end
function Rider:detach()
    if not self.ride or not self.st.riderWaiting then return end
    self:cancel(true)
end
function Rider:cancel(returnToDeck)
    local r=self.ride
    if not r then return end
    self.ride=nil
    r.anchor.Parent=r.host
    r.anchor.CFrame=r.spec.seat
    self.st.rider=nil
    self.st.riderWaiting=nil
    self.pointer=nil
    if r.root.Parent and r.ch==player.Character and r.hum.Health>0 and r.well then
        stand(r)
        for p,saved in r.saved do
            if p.Parent then
                p.Transparency=saved[1]
                p.CanCollide=saved[2]
                p.LocalTransparencyModifier=saved[3]
            end
        end
        local h=r.hum
        for k,v in r.was do h[k]=v end
        h:ChangeState(Enum.HumanoidStateType.GettingUp)
        r.root.Anchored=true
        if returnToDeck and self:atPad() then
            self.group.Parent=workspace
            local standAt=self.docks[r.kind].home*C(0,3.24-feet,4.67)
            r.ch:PivotTo(standAt)
            r.root.AssemblyLinearVelocity=zero
            r.root.AssemblyAngularVelocity=zero
            r.root.Anchored=false
            h.AutoRotate=true
            claim(false)
            local cam=workspace.CurrentCamera
            local aim=standAt.Position+Y*1.15
            cam.CameraSubject=h
            cam.CameraType=Enum.CameraType.Custom
            cam.FieldOfView=70
            cam.CFrame=CFrame.lookAt(aim+standAt.ZVector*9.75+Y*1.37,aim)
            cam.Focus=C(aim)
        else
            r.ch:PivotTo(C(-7,-15,2))
        end
    end
    if r.attachments then for _,a in r.attachments do a:Destroy() end end
    if r.well then r.well:Destroy() end
    if r.display then r.display:Destroy() end
    for _,n in {"RiderStage","RiderRig","RiderSockets","RiderLength","RiderFrame","RiderCorrections","RiderState","RiderSolver","RiderWaiting"} do
        self.marker:SetAttribute(n,nil)
    end
end
function Rider:active()
    return self.ride and self.ride.kind
end
function Rider:step(dt)
    dt=math.min(.1,dt or 0)
    local s=self.st
    local open=self:gantryOpen()
    local walk=open and not s.fly
    local onFoot=s.walk and not s.fly
    if onFoot and not self.onFoot then claim() end
    self.onFoot=onFoot
    if open and not self.group then self:build() end
    if self.group then
        local parent=if open and not self.ride then workspace else nil
        if parent~=self.group.Parent then self.group.Parent=parent end
        self:liftStep(dt)
        for kind,d in self.docks do
            local waiting=s.riderWaiting and self.ride and self.ride.kind==kind
            -- Physics lives in a private frame south of the dock. Give only
            -- the wearer access to the native release action from that frame.
            d.prompt.MaxActivationDistance=if waiting then 64 else 9.98
            d.prompt.ActionText=if waiting then "Detach" else "Attach"
            d.prompt.Enabled=walk and not s.menu and (not self.ride or waiting==true)
        end
        self.lift.prompt.Enabled=walk and not s.menu and not self.lift.time and not self.ride
    end
    local r=self.ride
    if not r then return end
    if (s.walk and (not s.riderWaiting or not walk)) or r.ch~=player.Character or not r.root.Parent then
        self:cancel()
        return
    end
    local t=s.t
    local orbit=r.kind=="S" and self.orbit and self.orbit:root()
    local host=if orbit and self.orbit.vehicle then self.orbit.vehicle.PrimaryPart else r.host
    if r.anchor.Parent~=host then r.anchor.Parent=host end
    local root=orbit or self.models[r.kind]:GetPivot()
    local home=root*r.spec.seat
    local len=drawing(r,home,t)
    if s.cam==0 then riderView(self,r,home,orbit,dt) end
    if run:IsStudio() then
        self.marker:SetAttribute("RiderWaiting",s.riderWaiting==true)
        self.marker:SetAttribute("RiderFrame",if orbit then "Orbit" else "Pad")
        self.marker:SetAttribute("RiderLength",len)
        self.marker:SetAttribute("RiderSockets",if r.ragdoll then #r.sockets else 0)
        self.marker:SetAttribute("RiderSolver",if r.original then "Local" else "Character")
        self.marker:SetAttribute("RiderCorrections",r.corrections)
        self.marker:SetAttribute("RiderState",if r.ragdoll then "Ragdoll" else "Clipped")
    end
end
-- Roblox's Animate script owns normal R6 movement. Only the tether uses
-- physical ball joints, and detaching returns the original avatar to play.
function Rider.new(st,models,marker,onLaunch,orbit)
    local self=setmetatable({
        st=st,models=models,marker=marker,launch=onLaunch,orbit=orbit,
        director=require(script.Parent.Director)
    },Rider)
    run.PreSimulation:Connect(function(dt) self:simulate(dt) end)
    player.CharacterRemoving:Connect(function(ch)
        if self.ride and self.ride.ch==ch then self:cancel() end
    end)
    local function canPan()
        return self.ride and st.cam==0 and (st.walk or not st.menu) and not input:GetFocusedTextBox()
    end
    input.InputBegan:Connect(function(i,handled)
        if not canPan() or handled then return end
        local mode=i.UserInputType
        if mode==Enum.UserInputType.MouseButton2 or mode==Enum.UserInputType.Touch then self.pointer=i end
    end)
    input.InputEnded:Connect(function(i)
        if self.pointer==i or i.UserInputType==Enum.UserInputType.MouseButton2 then self.pointer=nil end
    end)
    input.InputChanged:Connect(function(i,handled)
        if not canPan() then return end
        local r=self.ride
        if i.UserInputType==Enum.UserInputType.MouseWheel and not handled then
            r.zoom=clamp(r.zoom-.086*i.Position.Z,.716,1.89)
        elseif self.pointer and (i==self.pointer or i.UserInputType==Enum.UserInputType.MouseMovement) then
            r.yaw=clamp(r.yaw-i.Delta.X*.0066,-.241,1.88)
            r.pitch=clamp(r.pitch+i.Delta.Y*.0066,-.989,1.048)
        end
    end)
    if run:IsStudio() then
        local ev=make("BindableEvent",marker,{Name="RiderTest"})
        ev.Event:Connect(function(kind,placeOnly)
            if not self:canBoard() then return end
            if not self.group then self:build() end
            local ch=player.Character
            local d=self.docks[kind]
            if not d or not ch or not ch.PrimaryPart then return end
            local pose=d.home*C(0,3.242-feet,4.67)
            ch:PivotTo(pose)
            ch.PrimaryPart.AssemblyLinearVelocity=zero
            ch.PrimaryPart.AssemblyAngularVelocity=zero
            if not placeOnly then
                self:attach(kind)
            else
                local cam=workspace.CurrentCamera
                local aim=pose.Position+Y*1.15
                cam.CameraSubject=ch.Humanoid
                cam.CameraType=Enum.CameraType.Custom
                cam.CFrame=CFrame.lookAt(aim+pose.ZVector*9.75+Y*1.37,aim)
                cam.Focus=C(aim)
            end
        end)
    end
    return self
end
return Rider
