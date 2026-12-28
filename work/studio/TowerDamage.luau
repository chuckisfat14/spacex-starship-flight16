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
    if F.recovery then return self.events end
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

-- The player can seek directly to any frame. Solve each trajectory once in event order
-- and evaluate it analytically, with no unanchored assemblies and no per-frame physics history.
local function horizontal(v) return V(v.X,0,v.Z) end
local function ground(x,z)
    -- The concrete foot remains in the pad after a full collapse.
    local r=abs(x)+abs(z)
    if r<34.549 then return 3.01 elseif r<36.13 then return 1.75 end
    return F.ground(x,z)
end
-- Keep Studio, replay and the baked Blender study on the same event-local random stream.
-- The integer product stays below the exact-integer limit of a Luau number.
local Stream={}
Stream.__index=Stream
function Stream.new(seed) return setmetatable({state=(seed%2147483646)+1},Stream) end
function Stream:NextNumber(a,b)
    self.state=(self.state*16807)%2147483647
    local f=self.state/2147483647
    return if a then a+f*(b-a) else f
end
function Stream:NextInteger(a,b) return floor(self:NextNumber(a,b+1)) end
local alphabet="0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_"
local code={}
for i=1,#alphabet do code[alphabet:byte(i)]=i-1 end
local function coord(s,i)
    return (code[s:byte(i)]*64+code[s:byte(i+1)])/4095-.5
end
local function vertices(key,size,small)
    local pair=Map.support[key]
    local s=small and pair[2] or pair[1]
    local pts=table.create(#s/6)
    for i=1,#s,6 do
        pts[#pts+1]=V(coord(s,i),coord(s,i+2),coord(s,i+4))*size
    end
    return pts
end

-- At rest, align the thinnest side of the mesh to the local surface. Use actual
-- support vertices from the chosen LOD so open trusses do not hover on empty box corners.
local function landing(row,rng)
    local s=row.part.Size
    local a=if rng:NextNumber()<.5 then 1 else -1
    local flat
    if s.Y<=s.X and s.Y<=s.Z then flat=A(if a==1 then 0 else pi,0,0)
    elseif s.Z<=s.X then flat=A(a*pi*.5,0,0)
    else flat=A(0,0,a*pi*.5) end
    local tilt=if row.small then .024 elseif row.id:find("^Base") then .14 else rng:NextNumber(.115,.43)
    return A(0,rng:NextNumber(-pi,pi),0)*A(rng:NextNumber(-tilt,tilt),0,rng:NextNumber(-tilt,tilt))*flat
end
local function groundPose(row,p)
    local x,z=p.X,p.Z
    local g=ground(x,z)
    local h=if row.small then .4 else 1.6
    local dx=F.ground(x-h,z)-F.ground(x+h,z)
    local dz=F.ground(x,z-h)-F.ground(x,z+h)
    if abs(dx)>2.4*h then dx=0 end
    if abs(dz)>2.4*h then dz=0 end
    local n=V(dx,h*2,dz).Unit
    local rot=row.flat
    if n.Y<.99999 then rot=CFrame.fromAxisAngle(Y:Cross(n).Unit,math.acos(n.Y))*rot end
    local dy=-1e5
    local peak=-1e5
    local high,edge=g,nil
    for _,sample in ipairs(row.hull) do
        local q=rot:VectorToWorldSpace(sample)
        local floorY=ground(x+q.X,z+q.Z)
        if floorY>high+6 then high=floorY edge=horizontal(q) end
        dy=max(dy,floorY-q.Y)
        peak=max(peak,q.Y)
    end
    return rot,dy,peak,edge
end
local function faceDistance(cell,point)
    local best=1e5
    for _,box in ipairs(cell.proxies) do best=min(best,gap(point,box.cf,box.half)) end
    return best
end
local function touched(ev,available)
    local selected={}
    if ev.collapse then
        for _,r in ipairs(available) do
            if not r.event and r.id~="Foot" then selected[#selected+1]=r end
        end
        return selected
    end
    -- A scrape removes only the contacted structural cell and a directly touching
    -- neighbour if the contact straddles an actual member joint.
    local joints={}
    local tolerance=.35+ev.severity*2.4
    for _,r in ipairs(available) do
        if r.event then continue end
        if r.id==ev.cell then selected[#selected+1]=r
        elseif r.id~="Foot" and gap(ev.point,r.bind,r.half)<tolerance+.35 then
            local d=faceDistance(sections[r.id],ev.point)
            if d<tolerance then joints[#joints+1]={d=d,row=r} end
        end
    end
    table.sort(joints,function(a,b) return a.d<b.d or (a.d==b.d and a.row.id<b.row.id) end)
    local n=if ev.severity>.6 then 2 else 1
    for j=1,min(n,#joints) do selected[#selected+1]=joints[j].row end
    return selected
end
local function unit(rng)
    local t=rng:NextNumber(-pi,pi)
    local h=rng:NextNumber(-1,1)
    local c=sqrt(max(0,1-h*h))
    return V(c*cos(t),h,c*sin(t))
end
local function drift(k,t) return (1-exp(-k*t))/k end
local function fallTime(y,vy)
    return (vy+sqrt(max(0,vy*vy+2*Damage.Gravity*max(0,y))))/Damage.Gravity
end
local function plan(ev)
    local d=safe(horizontal(ev.velocity),safe(-horizontal(ev.normal),X))
    local torque=clamp(horizontal(ev.point):Cross(d).Y/55,-1,1)
    local hinge=V(ev.point.X*.24,clamp(ev.point.Y*.48,22,207),ev.point.Z*.24)
    return {d=d,axis=safe(Y:Cross(d)+Y*(.65*torque),X),hinge=hinge,
        power=clamp(ev.speed/Damage.CollapseSpeed,.2,5),twist=torque}
end
local function fold(r,u)
    local tilt=.5*r.roll*u*u
    local drop=.5*r.drop*u*u
    return around(r.bind,r.hinge,r.axis,tilt)-Y*drop
end
local function predict(r)
    local base,v=r.start.Position,r.v
    local d=fallTime(base.Y-ground(base.X,base.Z),v.Y)
    r.arrival=r.release+d
    r.h=horizontal(v)
    r.endGuess=base+r.h*drift(r.k,d)
end
local function dislodge(ev,plan,r,rng)
    r.event=ev
    local p=r.bind.Position
    local dist=(p-ev.point).Magnitude
    local radial=safe(horizontal(p),plan.d)
    local force=exp(-dist/75)
    local outgoing=unit(rng)
    local near=r.id==ev.cell
    local v
    if not ev.collapse then
        r.birth=ev.time+(if near then 0 else rng:NextNumber(.025,.11))
        r.release=r.birth
        r.start=r.bind
        local out=safe(horizontal(ev.point),safe(horizontal(ev.normal),Z))
        v=ev.velocity*.53+out*rng:NextNumber(14,22)+Y*rng:NextNumber(.6,5)+outgoing*3
        if r.id=="Foot" then v=out*14+Y*10+outgoing*2 end
        r.k=.45
    else
        local upper=p.Y>plan.hinge.Y+8
        local base=p.Y<36
        local wave=dist/395
        -- Compression propagates along the shaft. The upper bays first rotate together
        -- about a broken support, then break free with the tangential velocity of that turn.
        r.birth=ev.time+(if near then 0 else wave+rng:NextNumber(.006,.067))
        local delay=if near then 0 else (if upper then rng:NextNumber(.41,.89) else rng:NextNumber(.13,.42))
        delay*=1-force*.86
        r.axis=plan.axis
        r.hinge=if upper then plan.hinge else V(0,0,0)
        r.drop=if base then 0 else (if upper then 18.8 else 10.2)
        r.roll=(if upper then .12 else .037)*min(1,plan.power*.38)
        r.release=r.birth+delay
        r.start=if delay>0 then fold(r,delay) else r.bind
        local tangent=r.axis:Cross(r.start.Position-r.hinge)*(r.roll*delay)
        local down=Y*(-r.drop*delay)
        local kick=if near then 1 else force
        local pressure=clamp(plan.power*.33,.5,1.55)
        v=tangent+down+plan.d*((2+kick*28)*pressure)
            +radial*rng:NextNumber(2,17)+outgoing*rng:NextNumber(6,22)
            +ev.velocity.Unit*(kick*pressure*rng:NextNumber(9,35))
            +Y*rng:NextNumber(-6,1)
        if base then v=radial*rng:NextNumber(8,27)+outgoing*4+Y*rng:NextNumber(8,16) end
        if near then v+=ev.normal*rng:NextNumber(10,19) end
        r.k=rng:NextNumber(.48,.78)
    end
    local lever=(ev.point-p):Cross(ev.velocity)
    r.spinAxis=safe(safe(lever,outgoing)*.73+unit(rng)*.77,plan.axis)
    r.spin=rng:NextNumber(.58,2.3)*(1+force*1.16)
    r.v=v
    r.flat=landing(r,rng)
    predict(r)
end

-- Settle bodies in first-contact order. A coarse support field allows open-web trusses
-- to nest and neighboring cells to carry their share of the weight of the pile.
local GRID=8
local function gridKey(i,j) return i*4096+j end
local function at(x) return floor(x/GRID+.5) end
local function stackHeight(pile,x,z)
    local i,j=at(x),at(z)
    local centre=pile[gridKey(i,j)] or 0
    if centre<2 then return 0 end
    local sum=0
    for di=-1,1 do
        for dj=-1,1 do
            sum+=pile[gridKey(i+di,j+dj)] or 0
        end
    end
    return min(centre*.62+sum*(.38/9),centre+3.5)
end
local function deposit(pile,r,add)
    local p=r.rest.Position
    local ext=projected(r.rest,r.half)
    local sx,sz=max(GRID,ext.X*.8),max(GRID,ext.Z*.8)
    for i=at(p.X-sx),at(p.X+sx) do
        for j=at(p.Z-sz),at(p.Z+sz) do
            local dx,dz=i*GRID-p.X,j*GRID-p.Z
            local f=1-(dx/sx)^2-(dz/sz)^2
            if f>0 then
                local key=gridKey(i,j)
                local base=pile[key] or 0
                local ridge=sin(p.X*.094)*cos(p.Z*.13)*5.7
                local cap=4+(39+ridge)*exp(-(p.X*p.X+p.Z*p.Z)/4230)
                pile[key]=max(base,min(cap,r.stack+add*(.45+.55*f)))
            end
        end
    end
end
local function settle(r,rng,pile)
    local p,v=r.start.Position,r.v
    local chip=r.small
    local d=max(.08,r.arrival-r.release)
    local rebound=rng:NextNumber(.045,.118)*(if chip then 1.58 else 1)
    local slide
    local impact,final,rot,y,high,edge
    local stack=0
    for step=1,3 do
        impact=p+r.h*drift(r.k,d)
        slide=r.h*(exp(-r.k*d)*.38)+horizontal(r.spinAxis)*min(if chip then 6 else 3.6,1.7*d)
        final=impact+slide
        rot,y,high,edge=groundPose(r,final)
        if edge and step<3 then
            -- A member grazing a vertical lip catches its edge. Move the bearing
            -- towards that ledge, then solve the fall again at the supported level.
            r.h+=edge/max(.12,drift(r.k,d))
        end
        -- Loose nuts and torn metal reach grade in the gaps of the collapsed lattice.
        stack=0
        if not chip and r.event.collapse and F.ground(final.X,final.Z)==0 then
            stack=min(stackHeight(pile,final.X,final.Z),max(0,p.Y-y-2))
        end
        if step<3 then d=max(.1,fallTime(p.Y-(y+stack),v.Y)) end
    end
    r.stack=stack
    r.air=d
    r.hit=r.release+d
    r.slide=slide
    r.rest=C(final.X,y+stack,final.Z)*rot
    r.bounce=clamp(2*abs(v.Y-Damage.Gravity*d)*rebound/Damage.Gravity,.11,if chip then 1.14 else .68)
    r.endTime=r.hit+1.46*r.bounce
    r.impact=V(impact.X,y+stack+(ground(impact.X,impact.Z)-ground(final.X,final.Z)),impact.Z)
    if abs(r.impact.Y-r.rest.Position.Y)>6 then r.impact=V(impact.X,y+stack,impact.Z) end
    r.brake=min(d*.47,if chip then .25 else .58)
    if r.event.collapse and not chip and F.ground(final.X,final.Z)==0 then
        local density=if r.id:find("^Base") then .42 else .275
        local depth=max(.4,y+high-ground(final.X,final.Z))
        deposit(pile,r,clamp(density*depth,1,13))
    end
end

local function airPose(r,t)
    if t<r.birth then return r.bind end
    if t<r.release then return fold(r,t-r.birth) end
    if t>=r.endTime then return r.rest end
    if t>=r.hit then
        local age=t-r.hit
        local d=r.bounce
        local u=min(1,age/(d*1.46))
        local p=r.impact:Lerp(r.rest.Position,1-(1-u)^3)
        if age>d then age-=d d*=.46 end
        local rise=.5*Damage.Gravity*age*(d-age)
        local wobble=sin(pi*age/d)*(1-u)*.097
        return C(p+Y*rise)*CFrame.fromAxisAngle(r.spinAxis,wobble)*r.rest.Rotation
    end
    local a=t-r.release
    local p=r.start.Position+r.h*drift(r.k,a)+Y*(r.v.Y*a-.5*Damage.Gravity*a*a)
    local rot=CFrame.fromAxisAngle(r.spinAxis,r.spin*drift(.23,a))*r.start.Rotation
    if a>r.air-r.brake then
        local w=ease(1+(a-r.air)/r.brake)
        rot=rot:Lerp(r.rest.Rotation,w)
        local endY=r.start.Position.Y+r.v.Y*r.air-.5*Damage.Gravity*r.air*r.air
        p+=Y*((r.impact.Y-endY)*w)
    end
    return C(p)*rot
end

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
    if self.cache then
        self.cache.Parent=nil
        self.cache.Name="Tower damage"
    end
    if self.loaded then
        for _,p in self.loaded do p.LocalTransparencyModifier=0 end
        self.loaded=nil
    end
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
    if self.proxies and self.proxies.Parent==nil then self.proxies:Destroy() end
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

-- Load the separated geometry outside the collision frame. Until contact
-- the original meshes and vehicle-facing collision volumes are untouched.
function Damage:prime()
    if self.events[1] and self.ready~=1 then prepare(self,1) end
end
local function warm(self,t)
    local ev=self.events[1]
    if not ev or t<ev.time-3.1 then return end
    if self.ready~=1 then prepare(self,1) end
    if not self.loaded then
        self.loaded={}
        for _,p in self.cache:GetDescendants() do
            if p:IsA("MeshPart") then
                p.LocalTransparencyModifier=1
                table.insert(self.loaded,p)
            end
        end
        self.cache.Name="Section reserve"
        self.cache.Parent=workspace
    end
    if not self.mask and t>ev.time-1.41 then
        buildProxies(self,ev.collapse)
        self.proxies.Parent=nil
    end
    if self.proxies then self.proxies.Parent=nil end
end
function Damage:step(t)
    local index=0
    for i,event in ipairs(self.events) do
        if event.time>t then break end
        index=i
    end
    if index==0 then
        if self.live then self:reset() end
        warm(self,t)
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
        if self.loaded then
            for _,p in self.loaded do p.LocalTransparencyModifier=0 end
            self.loaded=nil
        end
        self.cache.Name="Tower damage"
        self.proxies.Parent=self.cache
        self.cache.Parent=workspace
        self.live=true
    end
    if self.lastTime==t then return ev end
    local physical=self.dynamics and self.dynamics:enabled(ev.time)
    local released=physical and self.dynamics.towerCount>=#self.movers
    local settled=if physical then released and self.dynamics.liveTower==0 else t>=self.endTime
    if self.settled~=settled then
        self.settled=settled
        self.cache:SetAttribute("Settled",settled)
        self.cache:SetAttribute("SettledAt",if physical then (if settled then t else nil) else self.endTime)
        local fixed=settled and not physical
        for _,p in ipairs(self.rubble) do p.CanCollide=fixed p.CanQuery=fixed end
    elseif settled then return ev end
    if released then return ev end
    for _,r in ipairs(self.rims) do
        if self.lastTime==nil or (t<r.birth)~=(self.lastTime<r.birth) then
            r.part.Transparency=if t<r.birth then 1 else 0
        end
    end
    table.clear(self.parts) table.clear(self.poses)
    for i,r in ipairs(self.movers) do
        if self.dynamics and self.dynamics:tower(r,i,t) then continue end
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
