local F=require(script.Parent.Flight)
local Tower=require(script.Parent.Tower)
local R=require(script.Parent.Recovery)
local vectoring=require(script.Parent.Vectoring)
local V,C=Vector3.new,CFrame.new
local Rig={}
Rig.__index=Rig
local function aero(self,key,stem,pivot,axis,sign,kind)
    local m=self.models[key]
    local home=m:GetPivot()
    local row={pivot=C(pivot*3.5),axis=axis.Unit,sign=sign,kind=kind,parts={},last=0}
    for _,o in m:GetDescendants() do
        if o:IsA("MeshPart") and (o.Name==stem or o.Name:sub(1,#stem+1)==stem.."_") then
            table.insert(row.parts,{o,row.pivot:ToObjectSpace(home:ToObjectSpace(o.CFrame))})
        end
    end
    assert(#row.parts>0,stem)
    table.insert(self.aero[key],row)
end
local function steer(self,key,root,t)
    for _,row in self.aero[key] do
        local angle=0
        if F.recovery then
            local flow=R.band(t,28,37,53,62)
            if row.kind=="grid" then
                angle=flow*(6*math.sin(t*.68+row.sign)+3*math.cos(t*1.08))*row.sign
            elseif row.kind=="rudder" then
                angle=flow*8*math.cos(t*.84)
            else
                local loading=R.band(t,191,200,215,220)
                local pitch=if row.kind=="fore" then 19+8*math.cos(t*.74) else 31+9*math.sin(t*.8)
                local trim=6.1*row.sign*math.sin(t*1.13)
                local flip=R.band(t,214,215,216.65,220.25)
                angle=row.sign*((pitch+trim)*loading+(if row.kind=="fore" then 34 else -14)*flip)
            end
        end
        if angle~=0 or row.last~=0 then
            local hinge=root*row.pivot*CFrame.fromAxisAngle(row.axis,math.rad(angle))
            for _,r in row.parts do r[1].CFrame=hinge*r[2] end
        end
        row.last=angle
    end
end
function Rig.new(models)
    local self=setmetatable({models=models,last=-2,links={}},Rig)
    self.aero={S={},B={}}
    self.steering={S=vectoring.collect(models.S,"S"),B=vectoring.collect(models.B,"B")}
    for _,s in {"L","R"} do
        local k=if s=="L" then -1 else 1
        aero(self,"B","B23_Fin_"..s,V(4.69*k,65.46,0),Vector3.xAxis,k,"grid")
        aero(self,"S","S43_ForwardFlap_"..s,V(3.55432*k,45.19,-.90995),V(-.234*k,1,.058),k,"fore")
        aero(self,"S","S43_AftFlap_"..s,V(5.015*k,6.3375,-.07),Vector3.yAxis,k,"aft")
    end
    aero(self,"B","B23_Fin_Rudder",V(0,65.46,4.69),Vector3.zAxis,1,"rudder")
    self.tower=Tower.new(models.T,CFrame.identity,{collisions='exterior'})
    for _,o in models.P:GetDescendants() do
        if not o:IsA("MeshPart") then continue end
        local id=tonumber(o.Name:match("^P2_Release_(%d+)$"))
        if id then
            local q=id*math.pi/10
            table.insert(self.links,{p=o,pivot=o:GetPivot(),axis=V(math.cos(q),0,-math.sin(q)),out=V(math.sin(q),-.81,math.cos(q))*1.12})
        elseif o.Name:find('^P2_Bqd_') then
            table.insert(self.links,{p=o,pivot=o:GetPivot(),out=V(if o.Name:sub(-1)=='R' then 1.4 else -1.4,0,-7.525)})
        end
    end
    assert(#self.links==22,"Incomplete mount")
    self:pose(-10)
    return self
end
-- Exploration happens while playback is frozen. Keep this set out of the physics
-- scene at all other times to avoid contacts with moving, hidden or broken stages.
function Rig:walkVolumes(enabled)
    if not enabled then
        if self.volumes then self.volumes.Parent=nil end
        return
    end
    if not self.volumes then
        self.volumes=Instance.new("Folder")
        self.volumes.Name="Stack colliders"
        self.proxies={}
        local src=require(script.Parent.BodyVolumes)
        for _,key in {"B","S"} do
            local group=Instance.new("Model")
            group.Name=key=="B" and "B23" or "S43"
            for _,row in src[key] do
                local o=Instance.new("Part")
                o.Name=row[1] o.Anchored=true o.Transparency=1
                o.CanTouch=false o.CastShadow=false o.CanCollide=true o.CanQuery=true
                local size=row[3]
                if row[4] then
                    o.Shape=Enum.PartType.Cylinder
                    o.Size=V(size.Y,size.X,size.Z)
                    o.CFrame=C(row[2])*CFrame.Angles(0,0,math.pi*.5)
                else o.CFrame=C(row[2]) o.Size=size end
                o.Parent=group
            end
            group.WorldPivot=CFrame.identity
            self.proxies[key]=group
        end
    end
    for key,group in self.proxies do
        local model=self.models[key]
        group.Parent=if model.Parent then self.volumes else nil
        if model.Parent then group:PivotTo(model:GetPivot()) end
    end
    self.volumes.Parent=workspace
end
function Rig:pose(t)
    local q=math.clamp(t,-1.2,if F.recovery then R.finish else 1.51)
    if q~=self.last or F.mode~=self.mode then
        self.last=q self.mode=F.mode
        local pose=R.towerPose(q)
        local dirty=not self.lastPose
        if not dirty then
            for k,v in pose do if self.lastPose[k]~=v then dirty=true break end end
        end
        if dirty then self.tower:pose(pose) self.lastPose=pose end
        local x,plate=R.mount(q)
        for _,link in self.links do
            if (link.axis and self.lastLock==x) or (not link.axis and self.lastBqd==plate) then continue end
            local home=link.pivot
            if link.axis then
                link.p:PivotTo((home+link.out*math.min(1,4*x))*CFrame.fromAxisAngle(link.axis,math.rad(99)*math.max(0,(x-.25)/.75)))
            else link.p:PivotTo(home+link.out*plate) end
        end
        self.lastLock=x self.lastBqd=plate
    end
    for _,key in ipairs({"B","S"}) do
        local m=self.models[key]
        if not F.visible(key) then
            if m.Parent then m.Parent=nil end
        elseif F.recovery and R.hidden(key,t) then
            -- The orbit renderer positions this same painted hull in a
            -- camera-local frame. Never pivot it through Earth-scale coords.
            -- Clear any landing deflections when seeking backwards.
            local root=m:GetPivot()
            steer(self,key,root,t)
            vectoring.move(self.steering[key],root,t)
            if not m.Parent then m.Parent=workspace end
        elseif t<F.hit[key] then
            local root=F.pose(key,t)
            m:PivotTo(root)
            steer(self,key,root,t)
            vectoring.move(self.steering[key],root,if F.recovery then t else -10)
            if not m.Parent then m.Parent=workspace end
        elseif m.Parent then
            m:PivotTo((F.pose(key,F.hit[key])))
            m.Parent=nil
        end
    end
end
return Rig
