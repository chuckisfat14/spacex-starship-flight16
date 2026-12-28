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
