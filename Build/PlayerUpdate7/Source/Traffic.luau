--!optimize 2
-- Client-side traffic. Road dimensions and cross sections use the town's metre frame.
-- Each car faces local -Z. Culling, scrubbing or pausing never integrates physics.
local Traffic={}
Traffic.__index=Traffic
local routes=require(script.Parent.TrafficLanes)
local recovery=require(script.Parent.Recovery)
local assets=game:GetService("AssetService")
local player=game:GetService("Players").LocalPlayer
local V,C,A,RGB=Vector3.new,CFrame.new,CFrame.Angles,Color3.fromRGB
local K=3.5
local black,trim,glass,alloy=RGB(20,23,29),RGB(43,49,59),RGB(30,48,64),RGB(157,165,172)
local colors={RGB(227,231,235),RGB(39,71,128),RGB(161,24,31),RGB(83,91,102),RGB(154,161,170),RGB(40,44,52)}
-- Lengthwise stations (z, half-width, belt line, top, canopy half-width).
local sedan={
    {-2.36,.635,.49,.57,.59},{-2.29,.793,.61,.67,.68},
    {-2.05,.898,.68,.746,.77},{-1.53,.931,.762,.823,.805},
    {-1.045,.91,.811,.903,.798},{-.39,.893,.852,1.358,.722},
    {-.077,.888,.86,1.436,.69},{.362,.89,.869,1.441,.69},
    {.757,.903,.882,1.38,.684},{1.36,.933,.918,1.166,.703},
    {1.787,.92,.945,1.044,.76},{2.14,.852,.936,.997,.777},
    {2.33,.773,.847,.954,.746},{2.36,.687,.54,.845,.655},
}
local truck={
    {-2.866,.901,.826,.975,.875},{-2.61,.997,.99,1.104,.947},
    {-1.91,1.038,1.057,1.24,.97},{-.69,1.04,1.142,1.889,.84},
    {.36,1.038,1.191,1.72,.871},{1.84,1.04,1.243,1.482,.937},
    {2.798,1.013,1.278,1.328,.97},{2.865,.968,.749,1.257,.94},
}
local function bodyMesh(pickup,paint)
    -- Make and freeze a small shared mesh for each paint finish, no uploaded asset IDs.
    local mesh=assert(assets:CreateEditableMesh())
    local lo,hi=V(10,10,10),V(-10,-10,-10)
    local function vert(x,y,z)
        local v=V(x,y,z)*K
        lo=lo:Min(v) hi=hi:Max(v)
        return mesh:AddVertex(v)
    end
    local palette={}
    local function face(a,b,c,color)
        local id=palette[color]
        if not id then id=mesh:AddColor(color,1) palette[color]=id end
        local f=mesh:AddTriangle(a,b,c)
        mesh:SetFaceColors(f,{id,id,id})
    end
    local shape=if pickup then truck else sedan
    local last
    for i,section in shape do
        local z,w,y,h,r=table.unpack(section)
        local bottom=if pickup then .344 else .202
        local inset=if pickup then .045 else .068
        local lip=math.min(h-y,.066)
        local ring={
            vert(w-.102,bottom,z),vert(w,bottom+.12,z),vert(w,y,z),
            vert(w-inset,y+lip*.48,z),vert(r,h-lip*.52,z),vert(r*.88,h,z),
            vert(-r*.88,h,z),vert(-r,h-lip*.52,z),vert(-w+inset,y+lip*.48,z),
            vert(-w,y,z),vert(-w,bottom+.12,z),vert(-w+.102,bottom,z)
        }
        if last then
            local windows=if pickup then i>=4 and i<=6 else i>=6 and i<=11
            for j=1,#ring do
                local k=j%#ring+1
                local col=paint
                if j==12 or (pickup and (j==1 or j==11)) then col=black
                elseif windows then
                    if j==4 or j==8 then col=glass
                    elseif j==6 then
                        col=if pickup and i>=5 then trim else glass
                    elseif (j==5 or j==7) and (not pickup or i==4) then col=black end
                end
                face(last[j],last[k],ring[k],col)
                face(last[j],ring[k],ring[j],col)
            end
        end
        if i==1 or i==#shape then
            local center=vert(0,(y+bottom)*.5,z)
            for j=1,#ring do
                local a,b=ring[j],ring[j%#ring+1]
                if i==1 then face(center,b,a,paint) else face(center,a,b,paint) end
            end
        end
        last=ring
    end
    -- Roblox preserves the authoring origin when freezing the mesh. Center the
    -- vertices first so the part's bounds and the rendered shell agree.
    local center=(hi+lo)*.5
    for _,id in mesh:GetVertices() do
        mesh:SetPosition(id,mesh:GetPosition(id)-center)
    end
    local status,data=assets:CreateDataModelContentAsync(Content.fromObject(mesh))
    mesh:Destroy()
    assert(status.Name=="Success")
    local part=assets:CreateMeshPartAsync(data,{CollisionFidelity=Enum.CollisionFidelity.Box})
    part.Size=hi-lo
    part.CFrame=C(center)
    return part
end

-- Continuous contact surfaces for the avatar. Keep the spinning spokes, lamps
-- and mirrored body mesh out of physics, including on the low-memory fallback.
local function hull(model,pickup,sculpted)
    local folder=Instance.new("Folder")
    folder.Name="Collision"
    folder.Parent=model
    local function section(name,width,bottom,top,front,back,slope)
        local p=Instance.new(if slope then "WedgePart" else "Part")
        p.Name=name
        p.Anchored=true
        p.CanCollide=false p.CanQuery=false p.CanTouch=false
        p.Transparency=1 p.CastShadow=false
        p.CustomPhysicalProperties=PhysicalProperties.new(.7,.55,0,1,100)
        p.Size=V(width,top-bottom,back-front)*K
        p.CFrame=C(0,(top+bottom)*K*.5,(back+front)*K*.5)
        if slope=="rear" then p.CFrame*=A(0,math.pi,0) end
        p.Parent=folder
    end
    if not sculpted then
        local half=if pickup then 2.865 else 2.36
        section("Body",if pickup then 2 else 1.80,.20,.856,-half,half)
        section("Cabin",1.56,.856,1.387,-.77,1.09)
        section("Windshield",1.54,.856,1.387,-1.5,-.77,"front")
        section("Rear",1.54,.856,1.387,1.09,1.82,"rear")
    elseif pickup then
        section("Body",2.07,.265,1.075,-2.855,2.855)
        section("Belt",1.96,1.075,1.26,-1.91,2.82)
        section("Windshield",1.76,1.26,1.889,-1.91,-.69,"front")
        section("Roof",1.76,1.26,1.889,-.69,2.85,"rear")
    else
        section("Body",1.82,.18,.75,-2.34,2.34)
        section("Belt",1.69,.75,.943,-1.04,2.32)
        section("Windshield",1.49,.943,1.426,-1.04,-.24,"front")
        section("Roof",1.40,.943,1.426,-.24,.72)
        section("Rear",1.48,.943,1.426,.72,2.02,"rear")
    end
end

local function car(style)
    local model=Instance.new("Model")
    model.WorldPivot=CFrame.identity
    local pickup=style==5
    local color=colors[style]
    local function add(p,name,col)
        p.Anchored=true p.CanCollide=false p.CanTouch=false p.CanQuery=false
        p.Name=name p.Color=col p.Material=Enum.Material.SmoothPlastic
        p.CastShadow=name=="Body" or name=="Canopy"
        p.Parent=model
        return p
    end
    local function part(name,col,x,y,z,w,h,d,rotation)
        local p=Instance.new("Part")
        p.Size=V(w,h,d)*K
        p.CFrame=C(x*K,y*K,z*K)*(rotation or CFrame.identity)
        return add(p,name,col)
    end
    local ok,body=pcall(bodyMesh,pickup,color)
    local half=if pickup then 2.865 else 2.36
    if ok then
        add(body,"Body",Color3.new(1,1,1)).Reflectance=.018
    else
        -- Preserve the street scene if the device has no editable mesh budget left.
        part("Body",color,0,.554,0,if pickup then 2 else 1.8,.605,half*2)
        part("Canopy",glass,0,1.112,.16,1.566,.55,1.86)
        part("Glass",glass,0,1.027,-1.05,1.55,.301,.924,A(-.584,0,0))
        part("Glass",glass,0,1.027,1.363,1.55,.301,.924,A(.584,0,0))
    end
    model:SetAttribute("Sculpted",ok)
    hull(model,pickup,ok)
    local radius=if pickup then .408 else .347
    local axle=if pickup then 1.933 else 1.447
    local track=if pickup then .983 else .868
    model:SetAttribute("Radius",radius*K)
    for s=-1,1,2 do
        part("Sill",trim,s*track,if pickup then .365 else .253,0,.092,.11,axle*2)
        part("Pillar",black,s*(if pickup then .938 else .766),if pickup then 1.448 else 1.149,.198,.038,if pickup then .544 else .548,.074,A(0,0,s*(if pickup then .229 else .252)))
        part("Mirror",black,s*(track+.093),if pickup then 1.19 else .925,-.863,.227,.106,.238,A(0,s*.28,0))
        for side=-1,1,2 do
            local function wheel(name,col,pos,w,d)
                local p=part(name,col,s*pos,radius,side*axle,w,d,d)
                p.Shape=Enum.PartType.Cylinder
                return p
            end
            wheel("Tyre",black,track,.231,2*radius)
            wheel("Rim",if pickup then trim else alloy,track+.115,.026,radius*1.49)
            wheel("Hub",trim,track+.13,.02,radius*1.208)
            -- Flush door handles and soft wheel-arch trim.
            part("Handle",trim,s*(if pickup then 1.038 else .897),if pickup then 1.033 else .798,side*.529+.364,.024,.034,.178)
            if pickup then
                part("Arch",black,s*1.032,.842,side*axle,.119,.119,.597)
                for r=-1,1,2 do
                    part("Arch",black,s*1.032,.642,side*axle+r*.394,.114,.489,.131,A(-r*.503,0,0))
                end
            end
        end
    end
    for d=-1,1,2 do
        local axleModel=Instance.new("Model")
        axleModel.Name=if d==1 then "Rear" else "Front"
        axleModel.WorldPivot=C(0,radius*K,d*axle*K)
        for s=-1,1,2 do
            for n=0,2 do
                local p=part("Spoke",if pickup then alloy else RGB(201,207,211),s*(track+.142),radius,d*axle,.022,radius*1.26,.055,A(n*math.pi/3,0,0))
                p.Parent=axleModel
            end
        end
        axleModel.Parent=model
    end
    local function light(name,x,y,z,w,h,d,yaw)
        local front=name=="Headlamp"
        local p=part(name,if front then RGB(163,184,196) else RGB(107,13,18),x,y,z,w,h,d,A(0,yaw,0))
        if front then
            local base=Instance.new("Attachment")
            base.CFrame=A(-.12,-yaw,0)*C(0,0,-.38)
            base.Parent=p
            local beam=Instance.new("SpotLight")
            beam.Face=Enum.NormalId.Front beam.Shadows=false beam.Angle=56
            beam.Color=RGB(228,240,255) beam.Range=59 beam.Brightness=if pickup then 3.1 else 1.71
            beam.Enabled=false beam.Parent=base
        end
    end
    if pickup then
        light("Headlamp",0,.904,-half,1.838,.057,.045,0)
        light("Tail",0,1.185,half,1.951,.061,.048,0)
    else
        for s=-1,1,2 do
            light("Headlamp",s*.614,.604,-2.319,.43,.075,.057,-s*.24)
            light("Dayline",s*.812,.647,-2.188,.227,.04,.049,-s*1.215)
            light("Tail",s*.58,.795,2.349,.414,.097,.047,s*.143)
            light("Tail",s*.775,.813,2.25,.202,.079,.063,s*1.182)
        end
    end
    part("Front lip",trim,0,if pickup then .467 else .321,-half,1.323,.111,.056)
    part("Diffuser",trim,0,if pickup then .48 else .291,half,1.392,.101,.047)
    part("Plate",RGB(219,217,207),0,if pickup then .767 else .581,half+.01,.327,.155,.026)
    return model
end

-- Distance tables avoid frame-rate dependent motion. Slow for the tight corners
-- of the village and production yards and ease out on the following straight.
local function build(spec)
    local p,dist,time={},{0},{0}
    for i=1,#spec.points,2 do
        local v=V(spec.points[i],spec.y,-spec.points[i+1])
        if #p>0 then table.insert(dist,dist[#p]+(v-p[#p]).Magnitude) end
        table.insert(p,v)
    end
    local len=dist[#dist]
    local function find(t,d)
        local a,b=1,#t
        while b-a>1 do
            local mid=math.floor((a+b)*.5)
            if t[mid]>d then b=mid else a=mid end
        end
        return a,(d-t[a])/(t[b]-t[a])
    end
    local function sample(d)
        local i,u=find(dist,if spec.loop then d%len else math.clamp(d,0,len))
        return p[i]:Lerp(p[i+1],u)
    end
    local function pace(d)
        if not spec.loop then return spec.speed end
        local v=sample(d)
        local dot=(v-sample(d-8)).Unit:Dot((sample(d+8)-v).Unit)
        return spec.speed*(.46+.54*math.clamp((dot-.27)/.73,0,1)^3)
    end
    -- Resample the straight sections too, for a short braking distance near turns.
    local steps=math.ceil(len/(if spec.loop then 1.4 else 28))
    local stride=len/steps
    for j=1,steps do time[j+1]=time[j]+stride/pace((j-.5)*stride) end
    local duration=time[#time]
    return function(t)
        local j,u=find(time,t%duration)
        local d=(j-1+u)*stride
        local endFade=if spec.loop then 1 else math.clamp(math.min(d,len-d)/67,0,1)
        return sample(d)*K,d,endFade,stride*K/(time[j+1]-time[j])
    end,duration,function(d)
        return (sample(d+1.75)-sample(d-1.75)).Unit
    end
end
local function lamps(row,on,near)
    if on~=row.lit then
        for _,p in row.lights do
            p.Material=if on then Enum.Material.Neon else Enum.Material.SmoothPlastic
            if p.Name=="Tail" then
                p.Color=if on then RGB(255,37,22) else RGB(107,13,18)
            else
                p.Color=if on then RGB(237,249,255) else RGB(163,184,196)
            end
        end
        row.lit=on
    end
    local beam=on and near
    if row.beam~=beam then
        for _,b in row.beams do b.Enabled=beam end
        row.beam=beam
    end
end
function Traffic.new()
    local self=setmetatable({folder=Instance.new("Folder"),cars={},clock=0},Traffic)
    self.folder.Name="StarbaseTraffic"
    local prototypes={}
    for style=1,#colors do prototypes[style]=car(style) end
    for k,spec in routes do
        local sample,duration,heading=build(spec)
        for j=1,spec.count do
            local style=(j+2*k-1)%#colors+1
            local m=prototypes[style]:Clone()
            m.Name=string.format("%s_%02d_%s",spec.name,j,if style==5 then "Cybertruck" else "Model3")
            local row={m=m,radius=m:GetAttribute("Radius"),lights={},beams={},parts={},axles={},
                solids=m.Collision:GetChildren(),solid=false,half=m.Collision.Body.Size*.5,lag=0,
                sample=sample,heading=heading,offset=(j-1+spec.seed+.113*math.sin(j*4+k))*duration/spec.count}
            for _,v in m:GetDescendants() do
                if v:IsA("BasePart") then
                    if v.Parent==m.Collision then continue end
                    table.insert(row.parts,v)
                    if v.Name=="Headlamp" or v.Name=="Tail" or v.Name=="Dayline" then table.insert(row.lights,v) end
                elseif v:IsA("SpotLight") then table.insert(row.beams,v)
                elseif v:IsA("Model") then table.insert(row.axles,{v,v:GetPivot()}) end
            end
            table.insert(self.cars,row)
        end
    end
    for _,v in prototypes do v:Destroy() end
    self.folder:SetAttribute("Fleet",#self.cars)
    return self
end
-- PivotTo controls the route, while velocity tells the solver how to push
-- or carry a character. Use the lane speed so seeks and wraps cannot fling them.
local function contact(row,enabled,velocity)
    if not enabled then row.lag=0 end
    if row.solid~=enabled then
        for _,p in row.solids do
            p.CanCollide=enabled
            p.CanQuery=enabled
            if not enabled then p.AssemblyLinearVelocity=Vector3.zero end
        end
        row.solid=enabled
    end
    if enabled then
        for _,p in row.solids do p.AssemblyLinearVelocity=velocity end
    end
end
-- A highway car can advance farther than the depth of an R6 torso between
-- physics steps. Limit the bumper's first penetration, then let the solver
-- push the avatar and ease the car back to its timed position. Never move
-- the player directly or obstruct a character already riding on the hood.
local function meetBumper(row,cf,root,speed,dt)
    local lag=math.max(0,row.lag-speed*.25*dt)
    local rel=cf:PointToObjectSpace(root.Position)
    local half=row.half
    local overlap=half.Z+.4+rel.Z
    if row.solid and overlap>lag and overlap<6 and math.abs(rel.X)<half.X+.2
        and rel.Y>0 and rel.Y<half.Y*2+1.4 then
        local prev=row.m:GetPivot():PointToObjectSpace(root.Position)
        if prev.Z<=-half.Z then lag=overlap end
    end
    row.lag=lag
    return if lag>0 then cf*C(0,0,lag) else cf
end
function Traffic:step(st,dt,cam,night,recovering)
    -- Removing this one folder also removes every projected light. The timeline
    -- is authoritative even on the first frame of a seek into the convoy scene.
    local fade=1
    if st.walk then
        self.clock+=math.min(dt,1/15)
    elseif recovering then
        local t=st.t
        fade=math.clamp(math.max((recovery.boostCatch-t)/5,(t-recovery.away-3)/4),0,1)
    end
    if fade<=0 or st.inOrbit then
        if self.folder.Parent then
            for _,row in self.cars do contact(row,false) end
            self.folder.Parent=nil
        end
        return
    end
    local clock=if st.walk then self.clock else st.t
    local eye=cam.CFrame.Position
    local character=st.walk and not st.rider and player.Character
    local root=character and character:FindFirstChild("HumanoidRootPart")
    local on=night>.25
    for _,row in self.cars do
        local car=row.m
        local pos,d,opacity,speed=row.sample(clock+row.offset)
        local range=(pos-eye).Magnitude/K
        if range>925 or opacity<=0 then
            contact(row,false)
            if car.Parent then car.Parent=nil end
        else
            local alpha=1-math.min(fade,opacity,math.clamp((925-range)/165,0,1))
            if row.alpha~=alpha then
                for _,p in row.parts do p.LocalTransparencyModifier=alpha end
                row.alpha=alpha
            end
            lamps(row,on,range<175 and alpha<.5)
            local near=root and alpha<.5 and (pos-root.Position).Magnitude<80*K
            if not near then contact(row,false) end
            if near or not car.Parent or math.abs(clock-row.last)>=(if range>330 then .08 elseif range>135 then .035 else .0001) then
                local cf=CFrame.lookAlong(pos,row.heading(d))
                if near and not st.fly then cf=meetBumper(row,cf,root,speed,dt) end
                car:PivotTo(cf)
                if near then contact(row,true,cf.LookVector*speed) end
                if range<83 then
                    local spin=A(-d*K/row.radius,0,0)
                    for _,axle in row.axles do axle[1]:PivotTo(cf*axle[2]*spin) end
                end
                row.last=clock
                if not car.Parent then car.Parent=self.folder end
            end
        end
    end
    if not self.folder.Parent then self.folder.Parent=workspace end
end
return Traffic

