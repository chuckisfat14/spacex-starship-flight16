-- Local unanchored debris. Physics only runs while this viewer's film is playing.
-- Direct seeks into a past impact use its deterministic reconstruction.
local F=require(script.Parent.Flight)
local throwTower=require(script.Parent.TowerScatter)
local Dynamics={}
Dynamics.__index=Dynamics
local V,C=Vector3.new,CFrame.new
local exp,max,min,abs,rad=math.exp,math.max,math.min,math.abs,math.rad
local up=Vector3.yAxis
local flat=V(1,0,1)
local g=F.k*9.81
local shard=PhysicalProperties.new(1.45,.49,.36,65,65)
local heavy=PhysicalProperties.new(2.8,.59,.22,65,65)
local member=PhysicalProperties.new(2.4,.67,.135,65,65)
local function safe(q,fallback)
    return if q.Magnitude>.001 then q.Unit else fallback
end
local function body(size,pose,name,home)
    local root=Instance.new('Part')
    root.Name=name root.Anchored=true root.Transparency=1
    root.CanTouch=false root.CanQuery=false root.CanCollide=false root.CastShadow=false
    root.Size=size root.CFrame=pose root.RootPriority=127
    root.Parent=home
    return root
end
local function pin(root,part)
    local j=Instance.new('WeldConstraint')
    j.Part0=root j.Part1=part j.Parent=root
    part.Massless=true
    part.Anchored=false
end
local function throwStage(key,o,index)
    local initial=F.contact[key]
    local traj=select(3,F.pose(key,F.hit[key]))
    local rng=Random.new(41+index*337+(key=="B" and 672 or 193))
    local function u(a,b) return rng:NextNumber(a,b) end
    local theta=u(-math.pi,math.pi)
    local dir=V(math.sin(theta),0,math.cos(theta))
    local side=safe(traj*flat,Vector3.xAxis)
    local radius=(o.center-initial)*flat
    local cascade=safe(radius,dir)
    local radial=safe(dir+(.22+.36*math.min(1,radius.Magnitude/150))*cascade,dir)
    local v,vy,spin
    if o.heavy then
        local hit=math.exp(-math.abs(o.center.Y-initial.Y)/155)
        local scatter=if o.panel then u(47,144) else u(30,105)
        if index%8==0 then scatter*=1.36 end
        if o.pad then
            v=radial*scatter*.62+side*u(4,28)
            vy=u(-93,42)+u(-18,12)
        else
            v=radial*scatter*(.71+.39*hit)+side*u(4,55)
            vy=u(11,111)*hit-(1-hit)*u(63,171)
            if index%6==1 then vy+=u(19,40) end
        end
        spin=u(1.3,if o.panel then 8.1 else 5.9)
    else
        local impulse=u(.21,1)
        local loft=u(.14,1.42)
        local speed=u(94,274)*(.48+.65*impulse)
        if index%9==0 then speed*=1.33 end
        v=radial*(18+speed*math.cos(loft))+side*u(-9,55)
        vy=math.min(u(127,167),speed*math.sin(loft)+u(0,31))
        if o.pad then
            vy=if index%5==0 then u(23,82) else u(-124,53)
            v*=.84
        end
        spin=u(5.9,27.9)
    end
    local axis=safe(o.axis+V(u(-1,1),u(-1.5,1.5),u(-1,1))+up:Cross(dir)*.59,dir)
    return v+up*vy,axis*spin
end
function Dynamics.new(marker)
    local live=Instance.new("Folder")
    live.Name="Active fragments" live.Parent=workspace
    local floor=body(V(1910,63,1910),C(185,-13.048*3.5-31.57,146),"Backup grade",live)
    floor.CanCollide=true
    local self=setmetatable({marker=marker,folder=live,mode="Live",speedFactor=1,released={},records={},current={},initialGravity=workspace.Gravity},Dynamics)
    self:reset(-10)
    return self
end
function Dynamics:reset(t)
    for _,e in self.records do
        if self.fx then self.fx:leave(e) end
        local p=e.root
        if p.Parent then
            p.Anchored=true
            if e.direct then
                p.CollisionGroup="Default"
                p.CanCollide=false p.CanQuery=false p.CustomPhysicalProperties=nil
            else
                for _,m in e.parts do
                    m.Anchored=true m.Massless=false
                end
                p:Destroy()
            end
        end
    end
    table.clear(self.records) table.clear(self.released) table.clear(self.current)
    self.follow=nil
    self.since=t self.sample=t self.paused=false self.liveTower=0 self.towerCount=0
    self.maxRise=0 self.maxDist=0 self.peak=0 self.speed=0 self.loss=0 self.sleeping=0 self.limited=0
    workspace.Gravity=self.initialGravity
    for k in self.folder:GetAttributes() do self.folder:SetAttribute(k,nil) end
    self.marker:SetAttribute("DebrisMode",self.mode)
end
function Dynamics:enabled(t)
    return self.mode~="Authored" and self.since<=t+.006 and workspace:GetAttribute("ContactGroups")
end
-- Express physics in the viewer's real seconds and damping in scene seconds.
function Dynamics:setSpeed(value)
    if self.speedFactor==value then return end
    local ratio=value/self.speedFactor
    self.speedFactor=value
    if self.paused or #self.current==0 then return end
    workspace.Gravity=g*value*value
    for _,e in self.current do
        local p=e.root
        if p.Parent then
            p.AssemblyLinearVelocity*=ratio
            p.AssemblyAngularVelocity*=ratio
        end
    end
end
function Dynamics:spawn(o,begin,cf,vel,spin,size,parts,small,tower)
    if self.released[o] then return end
    local root
    local usePart=small and #parts==1 and math.min(size.X,size.Y,size.Z)>.14
    if usePart then
        root=parts[1] root.CFrame=cf
    else
        local ratio=if small then 1 elseif tower then .626 else .79
        local box=(size*ratio):Max(if small then V(.2,.2,.2) else V(.37,.37,.37))
        root=body(box,cf,if small then "Chip" elseif tower then "Girder" else "Structure",self.folder)
        for _,p in parts do pin(root,p) end
    end
    root.CustomPhysicalProperties=if small then shard elseif tower then member else heavy
    root.CollisionGroup="F16Shards"
    root.CanTouch=false root.CanCollide=true root.CanQuery=true
    root.Anchored=false
    root.AssemblyLinearVelocity=vel*self.speedFactor
    root.AssemblyAngularVelocity=spin*self.speedFactor
    if tower then self.liveTower+=1 self.towerCount+=1 end
    local e={start=begin,origin=cf.Position,launchY=vel.Y,root=root,small=small,direct=usePart,parts=parts,rest=0,source=o,
        family=if small then nil elseif tower then "F16Tower" else "F16Panels",tower=tower}
    self.released[o]=e
    table.insert(self.records,e) table.insert(self.current,e)
    e.trace=#self.records%6==0
    if self.fx then self.fx:join(e,#self.records,vel) end
    self.peak=max(self.peak,#self.current)
    self.speed=max(self.speed,vel.Magnitude)
end
function Dynamics:tower(r,index,t)
    if self.released[r] then return true end
    if t<r.release or not self:enabled(r.event.time) then return false end
    local v,w=throwTower(r,index)
    r.part.CFrame=r.start
    if r.small then r.part.Transparency=0 end
    self:spawn(r,r.release,r.start,v,w,r.part.Size,{r.part},r.small,true)
    return true
end
function Dynamics:stage(key,o,index,t)
    if self.released[o] then return true end
    if t<F.hit[key]+o.start or not self:enabled(F.hit[key]) then return false end
    local v,w=throwStage(key,o,index)
    if o.panel then o.kick=v end
    local cf=C(o.center)*o.rot
    local parts={}
    for _,m in o.members do
        m[1].CFrame=cf*m[2]
        parts[#parts+1]=m[1]
    end
    self:spawn(o,F.hit[key]+o.start,cf,v,w,o.size,parts,not o.heavy,false)
    return true
end
function Dynamics:pause(flag)
    if flag==self.paused then return end
    self.paused=flag
    local speed=self.speedFactor
    workspace.Gravity=if flag or #self.current==0 then self.initialGravity else g*speed*speed
    self.folder:SetAttribute("Suspended",flag)
    self.folder:SetAttribute("Count",if flag then 0 else #self.current)
    for _,e in self.current do
        local p=e.root
        if not p.Parent then continue end
        if flag then
            e.v=p.AssemblyLinearVelocity/speed e.w=p.AssemblyAngularVelocity/speed
            p.Anchored=true
        else
            p.Anchored=false
            p.AssemblyLinearVelocity=(e.v or Vector3.zero)*speed
            p.AssemblyAngularVelocity=(e.w or Vector3.zero)*speed
        end
    end
end
function Dynamics:tick(t,playing)
    self:pause(not playing)
    if not playing or #self.current==0 then return end
    local speed=self.speedFactor
    local gravity=g*speed*speed
    if abs(workspace.Gravity-gravity)>.01 then workspace.Gravity=gravity end
    local dt=t-self.sample
    if dt<.084 then return end
    self.sample=t
    dt=min(dt,.14)
    for i=#self.current,1,-1 do
        local e=self.current[i]
        local p=e.root
        if not p.Parent then
            self.loss+=1
            if e.tower then self.liveTower-=1 end
            self.current[i]=self.current[#self.current]
            self.current[#self.current]=nil
            continue
        end
        local age=t-e.start
        local pos=p.Position
        local v=p.AssemblyLinearVelocity/speed
        local w=p.AssemblyAngularVelocity/speed
        -- A thin rotating panel can catch an edge and receive an extreme solver impulse.
        -- Preserve the launch arc and bound only the extra energy of a rebound.
        if v.Y>72 or (age>6 and v.Y>24) then
            local launch=e.launchY-g*max(0,age-.21)
            local bounce=min(72,max(24,18*(F.finish-t)))
            local cap=max(launch,bounce)
            if v.Y>cap then
                v=V(v.X,cap,v.Z)
                self.limited+=1
            end
        end
        if v.Magnitude>420 then v=v.Unit*420 self.limited+=1 end
        if w.Magnitude>52 then w=w.Unit*52 self.limited+=1 end
        if self.fx and (e.fx or not e.rebound and (not e.small or e.trace)) then self.fx:shower(e,age,v,w) end
        self.maxRise=max(self.maxRise,pos.Y-e.origin.Y)
        self.maxDist=max(self.maxDist,((pos-e.origin)*flat).Magnitude)
        -- Let pieces clear overlapping release envelopes before enabling pile contacts.
        if e.family and age>(if e.tower then .39 else .46) and (pos.Y<129 or age>2.4) then
            p.CollisionGroup=e.family
            e.family=nil
        end
        if v.Magnitude<(e.small and 2.5 or 1.6) and w.Magnitude<(e.small and 1.7 or .57) then
            e.rest+=dt
        else e.rest=0 end
        if e.rest>(if age>4.6 then .268 else .394) and (pos.Y<125 or F.graze) then
            if self.fx then self.fx:leave(e) self.fx:rest(e) end
            p.Anchored=true
            p.AssemblyLinearVelocity=Vector3.zero p.AssemblyAngularVelocity=Vector3.zero
            self.sleeping+=1
            if e.tower then self.liveTower-=1 end
            self.current[i]=self.current[#self.current]
            self.current[#self.current]=nil
        elseif e.rest==0 then
            local drag=if e.small then .36 else .17
            local spin=if e.small then .29 else .14
            if age>1.1 and v.Magnitude<28 and abs(v.Y)<4.3 and pos.Y<90 then drag+=2.31 spin+=2.64 end
            if age>6.5 and pos.Y<68 then spin+=2.1 drag+=2.4 end
            local horizontal=v*flat
            p.AssemblyLinearVelocity=(horizontal*exp(-drag*dt)+up*(v.Y*exp(-dt*(if v.Y>0 then .144 else .038))))*speed
            p.AssemblyAngularVelocity=w*(exp(-spin*dt)*speed)
        end
    end
    if #self.current==0 then workspace.Gravity=self.initialGravity end
    local m=self.folder
    m:SetAttribute("Count",#self.current)
    m:SetAttribute("Flights",#self.records)
    m:SetAttribute("TowerActive",self.liveTower)
    m:SetAttribute("Peak",self.peak)
    m:SetAttribute("PeakRise",math.round(self.maxRise))
    m:SetAttribute("MaxRadius",math.round(self.maxDist))
    m:SetAttribute("Velocity",math.round(self.speed))
    m:SetAttribute("Expired",self.loss)
    m:SetAttribute("ReboundsLimited",self.limited)
    m:SetAttribute("Grounded",self.sleeping)
end
return Dynamics

