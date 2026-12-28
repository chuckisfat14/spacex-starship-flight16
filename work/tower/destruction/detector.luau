-- Tower 2 damage for the client-local launch scene.
-- Units are studs and seconds internally. Only classification speed is in m/s.
-- The pieces and contact boxes use the actual open, disconnected launch pose.
local F = require(script.Parent.Flight)
local Map = require(script.Parent.TowerMap)
local V, C, A = Vector3.new, CFrame.new, CFrame.Angles
local Y, X, Z, zero = V(0,1,0), V(1,0,0), V(0,0,1), Vector3.zero
local clamp, abs, sqrt, floor, min, max = math.clamp, math.abs, math.sqrt, math.floor, math.min, math.max
local cos, sin, exp, pi = math.cos, math.sin, math.exp, math.pi
local function ease(x)
    x = clamp(x,0,1)
    return x*x*(3-2*x)
end
local function safe(v,axis)
    return if v.Magnitude > 1e-6 then v.Unit else axis
end
local function around(cf,p,axis,angle)
    return C(p)*CFrame.fromAxisAngle(axis,angle)*C(-p)*cf
end
local function projected(cf,h)
    local a,b,c = cf.RightVector,cf.UpVector,cf.ZVector
    return V(abs(a.X)*h.X+abs(b.X)*h.Y+abs(c.X)*h.Z,
        abs(a.Y)*h.X+abs(b.Y)*h.Y+abs(c.Y)*h.Z,
        abs(a.Z)*h.X+abs(b.Z)*h.Y+abs(c.Z)*h.Z)
end
local function within(v,d)
    return V(clamp(v.X,-d.X,d.X),clamp(v.Y,-d.Y,d.Y),clamp(v.Z,-d.Z,d.Z))
end
local function vector(t,j) return V(t[j],t[j+1],t[j+2]) end
local function gap(point,cf,half)
    local x=cf:PointToObjectSpace(point)
    return (x-within(x,half)).Magnitude
end
local function regionFor(id)
    local level = id:match("^Mast(%d+)")
    if level then return "Tower bay "..level end
    if id:find("^Arm") or id:find("^Pad") or id:find("^Journal") or id:find("^Drive") then
        return if id:find("R") then "Right chopstick" else "Left chopstick"
    elseif id:find("^Service") or id:find("^Coupler") or id:find("^QMount") then return "Service arm"
    elseif id:find("^Roof") or id=="HoistHead" then return "Tower crown"
    elseif id:find("^Base") or id=="Foot" then return "Tower base"
    elseif id:find("^Walkway") then return "Gallery"
    elseif id:find("^Cable") then return "Suspension"
    else return "Carriage" end
end

-- Each proxy is inserted into every grid cell overlapped by its world bounds.
-- The grid filters tests only. Hits require an actual sphere sweep against the oriented member.
local SPACING = 28
local bins, boxes, sections = {}, {}, {}
local lo,hi = V(1e6,1e6,1e6), V(-1e6,-1e6,-1e6)
local function index(x,y,z) return x*4096+y*64+z end
for i,cell in ipairs(Map.cells) do
    sections[cell[1]]={id=cell[1],yaw=math.rad(cell[2]),proxies={},region=regionFor(cell[1])}
end
local function tupleMin(a,b)
    return V(min(a.X,b.X),min(a.Y,b.Y),min(a.Z,b.Z))
end
local function tupleMax(a,b)
    return V(max(a.X,b.X),max(a.Y,b.Y),max(a.Z,b.Z))
end
for _,x in ipairs(Map.boxes) do
    local section=sections[Map.cells[x[1]][1]]
    local u=vector(x,9).Unit
    local w=u:Cross(vector(x,12)).Unit
    local cf=CFrame.fromMatrix(vector(x,3),u,w:Cross(u),w)
    local half=vector(x,6)
    local bounds=projected(cf,half)
    local a,b=cf.Position-bounds,cf.Position+bounds
    lo,hi=tupleMin(lo,a),tupleMax(hi,b)
    local box={cf=cf,half=half,lo=a,hi=b,section=section,surface=Map.surfaces[x[2]],stamp=-1}
    boxes[#boxes+1]=box
    table.insert(section.proxies,box)
    for i=floor(a.X/SPACING),floor(b.X/SPACING) do
        for j=floor(a.Y/SPACING),floor(b.Y/SPACING) do
            for k=floor(a.Z/SPACING),floor(b.Z/SPACING) do
                local id=index(i,j,k)
                local list=bins[id]
                if not list then list={} bins[id]=list end
                list[#list+1]=box
            end
        end
    end
end
for _,key in ipairs({"B","S"}) do
    for _,s in ipairs(Map[key]) do s.point=vector(s,1) end
end

-- Exact distance to the nearest box feature, including rounded edge and corner contacts.
-- Each tangent to this convex distance function bounds how far the sphere can safely advance.
local function sphereBox(box,a,b,r,limit)
    local cf,h=box.cf,box.half
    local start=cf:PointToObjectSpace(a)
    local dir=cf:VectorToObjectSpace(b-a)
    local u=0
    for iter=1,14 do
        local pos=start+dir*u
        local closest=within(pos,h)
        local d=pos-closest
        local length=d.Magnitude
        local left=length-r
        if left<.00015 then
            local n
            if length>1e-5 then n=d/length
            else
                local dx,dy,dz=h.X-abs(pos.X),h.Y-abs(pos.Y),h.Z-abs(pos.Z)
                if dx<=dy and dx<=dz then n=X*(if pos.X<0 then -1 else 1)
                elseif dy<=dz then n=Y*(if pos.Y<0 then -1 else 1)
                else n=Z*(if pos.Z<0 then -1 else 1) end
                closest+=n*min(dx,dy,dz)
            end
            return u,cf:PointToWorldSpace(closest),cf:VectorToWorldSpace(n)
        end
        local approach=-d:Dot(dir)
        if approach<=1e-8 then return nil end
        u+=left*length/approach
        if u>limit+1e-6 then return nil end
    end
    return nil
end

local Damage={}
Damage.__index=Damage
Damage.CollapseSpeed=40
Damage.MinimumSpeed=.65
Damage.Gravity=9.81*3.5
local sweepTag=0
local function miss(a,b,x,y)
    return b.X<x.X or a.X>y.X or b.Y<x.Y or a.Y>y.Y or b.Z<x.Z or a.Z>y.Z
end
local function coarse(a,b,length)
    local p,q=a.Position,b.Position
    local v,w=p+a.UpVector*length,q+b.UpVector*length
    local cushion=V(34,34,34)
    return not miss(tupleMin(tupleMin(p,q),tupleMin(v,w))-cushion,
        tupleMax(tupleMax(p,q),tupleMax(v,w))+cushion,lo,hi)
end
local function classify(kind,box,time,point,normal,velocity)
    local speed=velocity.Magnitude/3.5
    if speed<Damage.MinimumSpeed then return nil end
    return {kind=kind,time=time,point=point,normal=normal,velocity=velocity,
        speed=speed,closingSpeed=max(0,-velocity:Dot(normal))/3.5,
        collapse=speed>=Damage.CollapseSpeed,
        severity=clamp(speed/Damage.CollapseSpeed,.04,1),
        region=box.section.region,cell=box.section.id,surface=box.surface}
end
local function cast(kind,from,to,t0,t1)
    if t1<=t0 then return nil end
    local fraction,found=1.000001,nil
    for _,s in ipairs(Map[kind]) do
        local a,b=from:PointToWorldSpace(s.point),to:PointToWorldSpace(s.point)
        local r=s[4]
        local pad=V(r,r,r)
        local l,h=tupleMin(a,b)-pad,tupleMax(a,b)+pad
        if miss(l,h,lo,hi) then continue end
        l,h=tupleMax(l,lo),tupleMin(h,hi)
        sweepTag+=1
        for i=floor(l.X/SPACING),floor(h.X/SPACING) do
            for j=floor(l.Y/SPACING),floor(h.Y/SPACING) do
                for k=floor(l.Z/SPACING),floor(h.Z/SPACING) do
                    local list=bins[index(i,j,k)]
                    if not list then continue end
                    for _,o in ipairs(list) do
                        if o.stamp==sweepTag then continue end
                        o.stamp=sweepTag
                        if miss(l,h,o.lo,o.hi) then continue end
                        local u,point,normal=sphereBox(o,a,b,r,fraction)
                        if u and u<fraction then
                            u=clamp(u,0,1)
                            local localPoint=from:Lerp(to,u):PointToObjectSpace(point)
                            local v=(to:PointToWorldSpace(localPoint)-from:PointToWorldSpace(localPoint))/(t1-t0)
                            local candidate=classify(kind,o,t0+u*(t1-t0),point,normal,v)
                            if candidate then fraction=u found=candidate end
                        end
                    end
                end
            end
        end
    end
    return found
end

-- A rotational arc is split until the furthest point on the stage differs from its
-- chord by less than about 0.04 stud. Translational speed never dictates hit accuracy.
function Damage:sweep(kind,a,b,t0,t1)
    local length=if kind=="S" then 182.35 else 253.05
    local _,angle=a:ToObjectSpace(b):ToAxisAngle()
    if abs(angle)>.033 then
        local n=math.ceil(abs(angle)/.033)
        local prev=a
        for i=1,n do
            local nextCF=a:Lerp(b,i/n)
            if coarse(prev,nextCF,length) then
                local hit=cast(kind,prev,nextCF,t0+(i-1)/n*(t1-t0),t0+i/n*(t1-t0))
                if hit then return hit end
            end
            prev=nextCF
        end
    elseif coarse(a,b,length) then return cast(kind,a,b,t0,t1) end
    return nil
end

function Damage:scan()
    self:destroy()
    for _,kind in ipairs({"B","S"}) do
        if F.visible and not F.visible(kind) then continue end
        -- Only the released structure is a crash target. The Ship is connected at countdown.
        local t=max(F.start,1.55)
        local stop=min(F.hit[kind],F.finish)
        local src=F.pose(kind,t)
        local length=if kind=="S" then 182.35 else 253.05
        while t<stop-1e-6 do
            local nextT=min(stop,t+.12)
            local dst=F.pose(kind,nextT)
            if coarse(src,dst,length) then
                local event=self:sweep(kind,src,dst,t,nextT)
                if event then
                    -- Resample only the impact neighbourhood on the nonlinear trajectory.
                    local a=max(t-.012,event.time-.012)
                    local b=min(stop,event.time+.012)
                    local refined=self:sweep(kind,F.pose(kind,a),F.pose(kind,b),a,b)
                    if refined then event=refined end
                    table.insert(self.events,event)
                    break
                end
            end
            t=nextT src=dst
        end
    end
    table.sort(self.events,function(a,b) return a.time<b.time end)
    -- Once an impact has destroyed the structure, it cannot trigger again as an intact tower.
    if #self.events==2 and self.events[1].collapse then table.remove(self.events,2) end
    for _,e in ipairs(self.events) do
        print("Tower contact",e.kind,e.cell,e.surface,e.time,e.speed,e.collapse and "collapse" or "local")
    end
    return self.events
end
