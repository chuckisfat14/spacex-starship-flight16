-- Runtime clones inherit the pre-painted native or portable surface from the stock library.
local function group(label,parent)
    local folder=Instance.new("Folder")
    folder.Name=label folder.Parent=parent
    return folder
end
local function body(self,id,parent,scale)
    local p=self.stock[id]:Clone()
    p.Anchored=true p.CanCollide=false p.CanQuery=false p.CanTouch=false
    local small=scale~=nil
    if small then
        p.Size=p.Size*scale
        p.Transparency=1
        p.CastShadow=scale>.8
    else
        p.CFrame=C(p.Position)*A(0,sections[id].yaw,0)
    end
    p.Parent=parent
    return {id=id,part=p,bind=p.CFrame,half=p.Size*.5,small=small,
        hull=vertices(id,p.Size,self.tower.level==1)}
end

local function splinters(self,ev,direct,rng)
    if #direct==0 then return 0 end
    local n=if ev.collapse then 244 else 22+floor(ev.severity*22)
    local burst=if ev.collapse then 72 else floor(n*.68)
    local secondary=if ev.collapse then 176 else floor(n*.82)
    for i=1,n do
        local id=string.format("Shard%02d",rng:NextInteger(0,19))
        local scale=rng:NextNumber(.32,1.2)
        local r=body(self,id,self.loose,scale)
        r.part.Name=string.format("%s_%s_%03d",id,ev.kind,i)
        local u=unit(rng)
        local start,v
        if i<=burst then
            r.birth=ev.time+rng:NextNumber(0,if ev.collapse then .2 else .075)
            start=ev.point+u*rng:NextNumber(.08,2.2)
            local out=safe(horizontal(ev.point),ev.normal)
            if ev.collapse then
                v=u*rng:NextNumber(19,88)+ev.velocity.Unit*31+ev.normal*19
                v=V(v.X,clamp(v.Y,-90,15),v.Z)
            else
                v=u*rng:NextNumber(7,25)+ev.velocity*.54+out*rng:NextNumber(8,20)
            end
        else
            local hit=direct[rng:NextInteger(1,#direct)]
            if i<=secondary then
                r.birth=hit.release+min(hit.air*.45,rng:NextNumber(.05,.58))
                local pose=airPose(hit,r.birth)
                start=pose.Position+u*min(5,hit.half.Magnitude*.24)
                local d=r.birth-hit.release
                v=hit.h*exp(-hit.k*d)+Y*(hit.v.Y-Damage.Gravity*d)+unit(rng)*rng:NextNumber(9,35)
                v=V(v.X,min(v.Y,8),v.Z)
            else
                r.birth=hit.hit+rng:NextNumber(0,.07)
                start=hit.impact+horizontal(u)*min(8,hit.half.Magnitude*.35)
                v=horizontal(unit(rng))*rng:NextNumber(7,31)+Y*rng:NextNumber(4.2,13.5)
            end
        end
        r.start=C(start)*A(rng:NextNumber(-pi,pi),rng:NextNumber(-pi,pi),rng:NextNumber(-pi,pi))
        r.bind=r.start r.release=r.birth r.event=ev
        r.k=rng:NextNumber(.42,.82)
        r.v=v r.spinAxis=unit(rng) r.spin=rng:NextNumber(4,15)
        r.flat=landing(r,rng)
        predict(r)
        settle(r,rng,self.pile)
        self.movers[#self.movers+1]=r
        self.endTime=max(self.endTime,r.endTime)
    end
    return n
end
-- A skid against the footing chips its edge. The two nested plates are tiled only
-- for this unusual case so no scrape can pull out the entire concrete pedestal.
local function chipEdge(self,r,ev)
    local pitch=51.1/5
    local plate=r.bind*A(0,pi*.25,0)
    local hit=plate:PointToObjectSpace(ev.point)
    local x=clamp(floor(hit.X/pitch+.5),-2,2)
    local z=clamp(floor(hit.Z/pitch+.5),-2,2)
    local sz=r.part.Size*V(.2,1,.2)
    for i=-2,2 do
        for j=-2,2 do
            if i==x and j==z then continue end
            local slab=r.part:Clone()
            slab.Name=string.format("Foot_%d_%d",i,j)
            slab.Size=sz slab.CFrame=C(plate:PointToWorldSpace(V(i*pitch,0,j*pitch)))
            slab.Parent=r.part.Parent
        end
    end
    r.clip=plate*C(pitch*x,0,pitch*z)
    r.clipSize=V(pitch*.5,sz.Y*.5,pitch*.5)
    r.bind=C(r.clip.Position) r.half=sz*.5
    r.part.Size=sz r.part.CFrame=r.bind
    r.hull=vertices(r.id,sz,self.tower.level==1)
end
local function solve(self,ev)
    local direct=touched(ev,self.rows)
    local rng=Stream.new(43679+floor(ev.time*10+.5)+(if ev.kind=="B" then 859 else 0))
    local wave=plan(ev)
    for _,r in ipairs(direct) do
        if r.id=="Foot" then chipEdge(self,r,ev) end
        dislodge(ev,wave,r,rng)
    end
    table.sort(direct,function(a,b)
        return a.arrival<b.arrival or (a.arrival==b.arrival and a.id<b.id)
    end)
    ev.landings={}
    for _,r in ipairs(direct) do
        settle(r,rng,self.pile)
        r.part:SetAttribute("ReleasedAt",r.release)
        self.movers[#self.movers+1]=r
        self.endTime=max(self.endTime,r.endTime)
        ev.landings[#ev.landings+1]={time=r.hit,point=r.impact,cell=r.id}
    end
    table.sort(ev.landings,function(a,b) return a.time<b.time end)
    ev.displaced=#direct
    ev.fragments=splinters(self,ev,direct,rng)
    ev.endTime=self.endTime
end

-- Torn plate corners and short lengths of bent guide remain attached to real joints.
-- Each anchor must sit against an undamaged structural member in the contact map.
local function lips(self,ev)
    if ev.collapse then return end
    local gone={}
    for _,r in ipairs(self.rows) do if r.event then gone[r.id]=true end end
    local function anchored(p)
        local list=bins[index(floor(p.X/SPACING),floor(p.Y/SPACING),floor(p.Z/SPACING))]
        if list then
            for _,q in ipairs(list) do
                if not gone[q.section.id] and gap(p,q.cf,q.half)<.59 then return true end
            end
        end
        return false
    end
    local cold=Stream.new(31055+floor(ev.time*10+.5))
    local torn=group("Torn edges",self.cache)
    local function lip(id,root,angles,factor,offset)
        local p=self.stock[id]:Clone()
        p.Name=string.format("Rim_%02d",#self.rims+1)
        p.Anchored=true p.CanCollide=false p.CanTouch=false p.CanQuery=false
        p.Size*=factor
        p.CFrame=root*angles*C(offset*p.Size)
        p.Transparency=1
        p.Parent=torn
        self.rims[#self.rims+1]={part=p,id=id,birth=ev.time+.08}
    end
    for _,r in ipairs(self.rows) do
        if r.event~=ev or r.id=="Foot" then continue end
        for _,box in ipairs(sections[r.id].proxies) do
            for _,side in ipairs({-1,1}) do
                if #self.rims>=18 then return end
                local cf=box.cf*C(0,0,side*box.half.Z)
                if not anchored(cf.Position) then continue end
                local y=cold:NextNumber(-.18,.18)
                local pitch=side*cold:NextNumber(.15,.83)
                if box.surface=="apron" and box.half.Z>=5 then
                    for k=-1,1 do
                        local edge=cf*C(k*box.half.X*.63,0,0)
                        if not anchored(edge.Position) then continue end
                        local length=cold:NextNumber(.45,1.72)
                        lip(if k==0 then "Shard06" else "Shard04",edge,
                            A(pitch*cold:NextNumber(.4,1.1),y+cold:NextNumber(-.27,.27),y),
                            V(if k==0 then .56 else .79,.76,length),V(0,0,-side*.255))
                    end
                elseif box.surface=="track" or box.surface=="conduit" then
                    lip(if side>0 then "Shard09" else "Shard08",cf,
                        A(pitch,side*pi*.5+y,cold:NextNumber(-.24,.24)),V(cold:NextNumber(.42,.86),.84,.84),V(.412,0,0))
                elseif (box.surface=="brace" or box.surface=="arm" or box.surface=="rail")
                    and box.half.Z>5.5 and cold:NextNumber()<.55 then
                    lip("Shard00",cf,A(pitch*.55,side*pi*.5+y,y),V(.62,.77,.8),V(.38,0,0))
                end
            end
        end
    end
end

-- Preserve the original collision coverage everywhere outside the struck sector.
-- Subtract each cut in the proxy's local axes and retain the six possible side slabs.
local function invisible(parent,name,cf,size)
    local p=Instance.new("Part")
    p.Name=name p.Anchored=true p.Transparency=1
    p.CanTouch=false p.CanCollide=true p.CanQuery=true
    p.Size=size p.CFrame=cf p.CastShadow=false
    p.Parent=parent
    return p
end
local function cutBox(list,loCut,hiCut)
    local out={}
    local function add(a,b)
        local s=b-a
        if min(s.X,s.Y,s.Z)>.07 then out[#out+1]={a,b} end
    end
    for _,b in ipairs(list) do
        local a,c=b[1],b[2]
        if miss(a,c,loCut,hiCut) then add(a,c) continue end
        local l,h=tupleMax(a,loCut),tupleMin(c,hiCut)
        add(a,V(l.X,c.Y,c.Z)) add(V(h.X,a.Y,a.Z),c)
        add(V(l.X,a.Y,a.Z),V(h.X,l.Y,c.Z)) add(V(l.X,h.Y,a.Z),V(h.X,c.Y,c.Z))
        add(V(l.X,l.Y,a.Z),V(h.X,h.Y,l.Z)) add(V(l.X,l.Y,h.Z),V(h.X,h.Y,c.Z))
    end
    return out
end
local function cutProxy(self,p)
    local half=p.Size*.5
    local pieces=nil
    for _,r in ipairs(self.movers) do
        if r.small then continue end
        local a,b=V(1e5,1e5,1e5),V(-1e5,-1e5,-1e5)
        for _,box in ipairs(sections[r.id].proxies) do
            local cf=p.CFrame:ToObjectSpace(box.cf)
            local h=projected(cf,box.half)
            a,b=tupleMin(a,cf.Position-h),tupleMax(b,cf.Position+h)
        end
        if r.clip then
            local cf=p.CFrame:ToObjectSpace(r.clip)
            local h=projected(cf,r.clipSize)
            a,b=cf.Position-h,cf.Position+h
        end
        if not miss(a,b,-half,half) then
            pieces=cutBox(pieces or {{-half,half}},a,b)
        end
    end
    if pieces then
        for _,q in ipairs(pieces) do
            invisible(self.proxies,p.Name,p.CFrame*C((q[1]+q[2])*.5),q[2]-q[1])
        end
    end
    return pieces~=nil
end
local function buildProxies(self,collapse)
    self.proxies=group("Remaining colliders",self.cache)
    self.mask={}
    for _,entry in ipairs(self.collisions) do
        if collapse or cutProxy(self,entry.part) then self.mask[#self.mask+1]=entry end
    end
    self.rubble={}
    local function collider(cf,size)
        local part=invisible(self.proxies,"Rubble",cf,size)
        part.CanCollide=false part.CanQuery=false
        self.rubble[#self.rubble+1]=part
    end
    if collapse then
        invisible(self.proxies,"Footing",C(0,1.5,0)*A(0,pi*.25,0),V(50.4,3,50.4))
        -- A few broad walkable envelopes avoid a physics island per fragment.
        for i=-13,13 do
            for j=-13,13 do
                local a,b=2*i,2*j
                local y=((self.pile[gridKey(a,b)] or 0)+(self.pile[gridKey(a+1,b)] or 0)
                    +(self.pile[gridKey(a,b+1)] or 0)+(self.pile[gridKey(a+1,b+1)] or 0))*.225
                if y>2.8 then
                    local x,z=(a+.5)*GRID,(b+.5)*GRID
                    collider(C(x,ground(x,z)+y*.5,z),V(GRID*1.98,y,GRID*1.98))
                end
            end
        end
    else
        for _,r in ipairs(self.movers) do
            if not r.small then collider(r.rest,r.part.Size*.64) end
        end
    end
end

function Damage.new(models,tower)
    local self=setmetatable({stock={},models=models,tower=tower,events={},original={},collisions={},
        parts={},poses={},live=false},Damage)
    for _,p in ipairs(models.DF:GetDescendants()) do
        if not p:IsA("MeshPart") then continue end
        local id=p.Name:match("^T2F_(.+)$")
        if id then
            assert(self.stock[id]==nil,"Duplicate tower section "..id)
            self.stock[id]=p
        end
    end
    for _,q in ipairs(Map.cells) do assert(self.stock[q[1]],"Missing tower section "..q[1]) end
    for i=0,19 do assert(self.stock[string.format("Shard%02d",i)],"Missing tower fragment") end
    for _,row in ipairs(tower.parts) do
        self.original[#self.original+1]={part=row.part,alpha=row.part.Transparency}
    end
    for _,row in ipairs(tower.collision) do
        local p=row.part
        self.collisions[#self.collisions+1]={part=p,collide=p.CanCollide,query=p.CanQuery}
    end
    return self
end
function Damage:reset()
    if self.cache then self.cache.Parent=nil end
    if self.live then
        for _,r in ipairs(self.original) do r.part.Transparency=r.alpha end
        for _,r in ipairs(self.mask) do
            r.part.CanQuery=r.query r.part.CanCollide=r.collide
        end
    end
    self.live=false
    self.lastTime=nil
    self.settled=nil
end
function Damage:destroy()
    self:reset()
    if self.cache then self.cache:Destroy() self.cache=nil end
    self.ready=nil self.events={} self.movers={} self.rows={}
    self.mask={} self.rubble={} self.rims={} self.proxies=nil self.loose=nil
    table.clear(self.parts) table.clear(self.poses)
end
local function prepare(self,index)
    if self.ready==index then return end
    self:reset()
    if self.cache then self.cache:Destroy() end
    self.cache=group("Tower damage",nil)
    local blocks=group("Structural sections",self.cache)
    self.loose=group("Metal fragments",self.cache)
    self.rows={} self.movers={} self.rims={} self.pile={} self.endTime=0
    for _,cell in ipairs(Map.cells) do
        self.rows[#self.rows+1]=body(self,cell[1],blocks)
    end
    for i=1,index do solve(self,self.events[i]) end
    local ev=self.events[index]
    if not ev.collapse then
        for i=1,index do lips(self,self.events[i]) end
    end
    self.cache:SetAttribute("TornEdges",#self.rims)
    self.cache:SetAttribute("ImpactTime",ev.time)
    self.cache:SetAttribute("SpeedMps",ev.speed)
    self.cache:SetAttribute("Stage",ev.kind)
    self.cache:SetAttribute("Region",ev.region)
    self.cache:SetAttribute("Section",ev.cell)
    self.cache:SetAttribute("Collapse",ev.collapse)
    self.cache:SetAttribute("Displaced",ev.displaced)
    self.cache:SetAttribute("Fragments",ev.fragments)
    self.cache:SetAttribute("SettledAt",self.endTime)
    self.ready=index self.mask=nil
end

function Damage:step(t)
    local index=0
    for i,event in ipairs(self.events) do
        if event.time>t then break end
        index=i
    end
    if index==0 then
        if self.live then self:reset() end
        if self.events[1] and t>=self.events[1].time-2.1 and self.ready~=1 then prepare(self,1) end
        return nil
    end
    local ev=self.events[index]
    prepare(self,index)
    if not self.live then
        if not self.mask then buildProxies(self,ev.collapse) end
        for _,r in ipairs(self.original) do r.part.Transparency=1 end
        for _,r in ipairs(self.mask) do
            r.part.CanCollide=false r.part.CanQuery=false
        end
        self.cache.Parent=workspace
        self.live=true
    end
    if self.lastTime==t then return ev end
    local settled=t>=self.endTime
    if self.settled~=settled then
        self.settled=settled
        self.cache:SetAttribute("Settled",settled)
        for _,p in ipairs(self.rubble) do p.CanCollide=settled p.CanQuery=settled end
    elseif settled then return ev end
    for _,r in ipairs(self.rims) do
        if self.lastTime==nil or (t<r.birth)~=(self.lastTime<r.birth) then
            r.part.Transparency=if t<r.birth then 1 else 0
        end
    end
    table.clear(self.parts) table.clear(self.poses)
    for _,r in ipairs(self.movers) do
        local last=self.lastTime
        if last and ((t>=r.endTime and last>=r.endTime) or (t<r.birth and last<r.birth)) then continue end
        if r.small then
            if t<r.birth then r.part.Transparency=1 continue end
            if not last or last<r.birth then r.part.Transparency=0 end
        end
        self.parts[#self.parts+1]=r.part
        self.poses[#self.poses+1]=airPose(r,t)
    end
    if #self.parts>0 then workspace:BulkMoveTo(self.parts,self.poses,Enum.BulkMoveMode.FireCFrameChanged) end
    self.lastTime=t
    return ev
end
return Damage
