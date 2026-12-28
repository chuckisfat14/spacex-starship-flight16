-- Shared breakup geometry. Live dynamics takes over at each release. Authored motion also handles seeks.
local F=require(script.Parent.Flight)
local V,C,A=Vector3.new,CFrame.new,CFrame.Angles
local G=3.5*9.81
local floor=F.floor*3.5
local Debris={}
Debris.__index=Debris
local function unit(rng)
    local theta=rng:NextNumber(-math.pi,math.pi)
    return V(math.cos(theta),0,math.sin(theta))
end
local function batch(members,pivot)
    local members2={}
    for _,x in ipairs(members) do
        if x:IsA("MeshPart") then
            x.Anchored=true x.CanCollide=false x.CanQuery=false x.CanTouch=false
            table.insert(members2,{x,pivot:ToObjectSpace(x.CFrame)})
        end
    end
    return members2
end
local function bodyPos(o,t)
    local at=math.max(t-o.start,0)
    local spin=math.min(at,o.time)
    local y=o.center.Y+spin*o.vy-G*.5*spin^2
    local travel=spin
    if at>o.time then
        local dt=math.min(o.bounce,at-o.time)
        y=o.ground+G*.5*dt*(o.bounce-dt)
        travel+=.35*dt
        local rest=math.max(0,at-o.time-o.bounce)
        travel+=.1*(1-math.exp(-3.1*rest))
        spin+=dt*.55+.12*(1-math.exp(-3*rest))
    end
    local dist=(1-math.exp(-o.drag*travel))/o.drag
    local q=o.center+o.v*dist
    local rot=CFrame.fromAxisAngle(o.axis,o.spin*spin)*o.rot
    local d=o.size
    if at>o.time then rot=rot:Lerp(o.rest,math.clamp((at-o.time)/(o.bounce+.31),0,1)) end
    local bound=(math.abs(rot.RightVector.Y)*d.X+math.abs(rot.UpVector.Y)*d.Y+math.abs(rot.ZVector.Y)*d.Z)*.5
    local base=if o.pad then F.ground(q.X,q.Z) else floor
    -- The four torn quarters of a shell can nest in the wreckage.
    local bottom=base+bound*o.sink
    local groundOffset=base-o.base
    if at>=o.time then y+=groundOffset else y+=groundOffset*math.min(1,(at/math.max(.01,o.time))^6) end
    return C(q.X,math.max(bottom,y),q.Z)*rot
end
function Debris.new(models)
    local folder=Instance.new("Folder") folder.Name="Flight debris" folder.Parent=workspace
    return setmetatable({models=models,folder=folder,sets={}},Debris)
end
function Debris:create(k)
    local seed=if k=="S" then 43016 else 23016
    local rng=Random.new(seed)
    local function rand(a,b) return rng:NextNumber(a,b) end
    local debris=Instance.new("Folder")
    debris.Name=if k=="B" then "Booster impact" else "Ship impact"
    local stock=self.models[k.."F"]:GetChildren()
    table.sort(stock,function(a,b)return a.Name<b.Name end)
    local pieces={}
    local blast=F.contact[k]
    local root,_,velocity=F.pose(k,F.hit[k])
    local sideways=Vector3.new(velocity.X,0,velocity.Z)
    local drift=sideways.Magnitude>0 and sideways.Unit or Vector3.xAxis
    local pad=F.tower[k] and F.tower[k].collapse or false
    local base=pad and F.ground(blast.X,blast.Z) or floor
    local function make(parts,cf,size,heavy,delay,panel)
        local dir=unit(rng)
        local v=dir*rand(30,heavy and 94 or 183)+drift*(heavy and 33 or 53)
        if pad then v*=.66 end
        local pos=cf.Position
        local min=math.min(size.X,size.Y,size.Z)
        local sink=if panel then .81 elseif heavy then .94 else .98
        local gr=base+min*.5*sink
        local vy=if heavy then rand(38,84)-math.max(0,pos.Y-base)*.91 else rand(31,158)
        if pad then vy=if heavy then math.max(-240,vy) else rand(-66,103) end
        local fall=(vy+math.sqrt(vy*vy+2*G*math.max(0,pos.Y-gr)))/G
        local rest=A(0,rand(-math.pi,math.pi),0)
        if min==size.Z then rest*=A(math.pi*.5,0,0) elseif min==size.X then rest*=A(0,0,math.pi*.5) end
        if rand(0,1)<.5 then rest*=A(math.pi,0,0) end
        if panel then rest*=A(rand(-.09,.09),0,rand(-.09,.09)) end
        table.insert(pieces,{stage=k,members=parts,heavy=heavy,panel=panel,center=pos,size=size,ground=gr,base=base,pad=pad,sink=sink,rot=cf.Rotation,start=delay,v=v,vy=vy,
            time=fall,bounce=math.clamp((fall*G-vy)*rand(.24,.53)/G,.2,1.5),axis=(unit(rng)+V(0,rand(-.86,.86),0)).Unit,
            spin=rand(1.6,heavy and 4.81 or 14.41),drag=if heavy then .23 else .29,rest=rest})
    end
    local owners,panels=0,0
    local delta=root*self.models[k]:GetPivot():Inverse()
    local sections=self.models[k]:GetChildren()
    table.sort(sections,function(a,b)return a.Name<b.Name end)
    for _,folder in sections do
        if not folder:IsA("Folder") then continue end
        local m=Instance.new("Model")
        m.Name=folder.Name
        local cone=folder.Name:match("^S43_N0[1-4]_")
        local barrel=folder.Name:match("^S43_B%d%d_") or folder.Name:match("^B23_Tank_") or cone
        local sheet=folder:FindFirstChild(folder.Name)
        if barrel and sheet and (cone or owners%11~=0) then
            local y=self.models[k]:GetPivot():PointToObjectSpace(sheet.Position).Y
            local h=sheet.Size.Y
            local tilt=if k=="S" then 0 else rand(-1.24,1.24)
            for sector=0,3 do
                local mat
                if k=="B" then mat=if h>16 then "U" elseif h>10 then "L" else "H"
                else mat=if sector==0 or sector==3 then "C" else "S" end
                local f=self.models.RF['Skin_'..mat..'_'..rng:NextInteger(0,3)]:Clone()
                local angle=(sector+.5)*math.pi*.5+tilt
                local shrink=if cone then math.clamp(sheet.Size.X/31.5,.7,1) else 1
                if cone then f.Size*=V(shrink,1,shrink) end
                local cf=root*C(0,y,0)*A(0,angle,0)*C(0,0,15.23*shrink)
                f.CFrame=cf
                local c=rand(.66,.99)
                f.Color=Color3.new(c,c*.98,c*.96)
                f.Name=folder.Name.."_Quarter"..(sector+1)
                f.Parent=m
                make({{f,CFrame.identity}},cf,f.Size,true,rand(.02,.12),true)
                panels+=1
            end
            m.Parent=debris owners+=1
            continue
        end
        for _,p in folder:GetChildren() do
            if p:IsA("MeshPart") then
                local a=p:Clone()
                a.CFrame=delta*p.CFrame a.Parent=m
                if not m.PrimaryPart then m.PrimaryPart=a end
            end
        end
        if #m:GetChildren()==0 then m:Destroy() continue end
        if barrel or folder.Name:match("^S43_N0") or folder.Name:match("HotStage$") or folder.Name:match("_Skirt$") then
            local center=m:GetBoundingBox()
            local squash=V(rand(.51,.84),rand(.69,.96),rand(1.06,1.25))
            for _,p in m:GetChildren() do
                local rel=center:ToObjectSpace(p.CFrame)
                p.CFrame=center*C(rel.Position*squash)*rel.Rotation
                p.Size*=squash
            end
        end
        local cf,size=m:GetBoundingBox()
        local group=batch(m:GetChildren(),cf)
        m.Parent=debris
        make(group,cf,size,true,math.clamp(math.abs(cf.Position.Y-blast.Y)*.00081,0,.15))
        owners+=1
    end
    local count=if k=="B" then 384 else 360
    for i=1,count do
        local index=rng:NextInteger(1,12)+(if i%9==0 then 0 elseif i%3==0 then 12 else 24)
        local p=stock[index]:Clone()
        p.Name=p.Name..'_'..i
        local cf=C(blast+unit(rng)*rand(0,23)+V(0,rand(2,23),0))*A(rand(-3,3),rand(-3,3),rand(-3,3))
        p.Size*=rand(.68,1.42)
        p.CFrame=cf p.CastShadow=i%3==0
        p.Parent=debris
        make({{p,CFrame.identity}},cf,p.Size,false,rand(0,.26))
    end
    self.sets[k]={items=pieces,folder=debris,owners=owners,count=count,panels=panels}
end
function Debris:clear()
    for _,set in self.sets do set.folder:Destroy() end
    self.sets={}
end
function Debris:prepare()
    self:clear()
    if F.recovery or F.graze then return end
    for _,k in ipairs({"B","S"}) do self:create(k) end
end
function Debris:step(t)
    for _,k in ipairs({"B","S"}) do
        local age=t-F.hit[k]
        if age<0 then
            if self.sets[k] and self.sets[k].folder.Parent then
                self.sets[k].folder.Parent=nil self.sets[k].last=nil
            end
            continue
        end
        if not self.sets[k] then self:create(k) end
        local set=self.sets[k]
        if not set.folder.Parent then
            set.folder.Parent=self.folder
            print("F16 impact",k,set.owners,"assemblies",set.count,"fragments",set.panels,"torn skins")
        end
        if set.last and (set.last==age or (age>13 and set.last>=13) or (set.last>=.27 and age>=.27 and self.dynamics and self.dynamics:enabled(F.hit[k]))) then continue end
        set.last=age
        local items,poses={},{}
        for i,o in set.items do
            if not o.heavy then
                local future=age<o.start
                if future~=o.waiting then
                    o.members[1][1].Transparency=if future then 1 else 0
                    o.waiting=future
                end
                if future then continue end
            end
            if self.dynamics and self.dynamics:stage(k,o,i,t) then continue end
            local point=bodyPos(o,age)
            for _,row in o.members do
                items[#items+1]=row[1] poses[#poses+1]=point*row[2]
            end
        end
        if #items>0 then workspace:BulkMoveTo(items,poses,Enum.BulkMoveMode.FireCFrameChanged) end
    end
end
return Debris
