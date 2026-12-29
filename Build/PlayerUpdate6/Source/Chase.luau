-- Track one of the actual released meshes. The camera never sets a pose on a fragment.
local F=require(script.Parent.Flight)
local V=Vector3.new
local horizontal=V(1,0,1)
local function lookFor(stage,debris,damage)
    local best,piece,route,extent=-math.huge
    if F.graze then
        for _,r in damage.movers do
            if r.small then continue end
            piece=r.part
            route=V(-.5,0,1)
            extent=r.part.Size.Magnitude
            break
        end
    else
        local set=debris.sets[stage]
        if not set then return end
        for _,o in set.items do
            if not o.panel then continue end
            local kick=if debris.dynamics:enabled(F.hit[stage]) and o.kick then o.kick else o.v+V(0,o.vy,0)
            local lateral=(kick*horizontal).Magnitude
            local score=lateral+kick.Y*.72+o.size.Magnitude*2.2
            if score<=best or lateral<17 then continue end
            best=score
            piece=o.members[1][1]
            route=kick*horizontal
            extent=o.size.Magnitude
        end
    end
    if piece then return {piece=piece,route=route.Unit,size=extent,stage=stage} end
end
return function(t,debris,damage)
    local stage
    local h
    if F.graze and F.events[1] then
        stage=F.kind h=F.events[1].time
    elseif t>=F.hit.S then stage="S" h=F.hit.S
    elseif t<F.hit.S-(if F.tower.S then 4.4 else 3.12) and t>=F.hit.B then stage="B" h=F.hit.B
    end
    if not h or t<h+.31 then return end
    local dynamics=debris.dynamics
    local o=dynamics.follow
    if not o or o.stage~=stage then
        o=lookFor(stage,debris,damage)
        dynamics.follow=o
    end
    if not o or not o.piece:IsDescendantOf(workspace) then return end
    local age=t-h
    local p=o.piece.Position
    local dt=t-(o.last or -50)
    if dt<0 or dt>.15 or not o.center then o.center=p
    else o.center=o.center:Lerp(p,1-math.exp(-18*dt)) end
    o.last=t
    local a=o.center
    local endPan=F.ease(age,4.2,12.7)
    local retract=1-F.ease(age,.31,2)
    local sign=if stage=="B" then -1 else 1
    local close=math.clamp(2.75*o.size,41,84)
    local reach=close*(.96+.95*retract-.23*endPan)
    local bearing=if F.graze then .1-.57*endPan else sign*(.33+.32*F.ease(age,.35,4.2)+1.12*endPan)
    local dir=CFrame.Angles(0,bearing,0):VectorToWorldSpace(o.route)
    local eye=a+dir*reach+V(0,reach*(.19+.14*retract+.16*endPan),0)
    local floor=F.ground(eye.X,eye.Z)
    eye=V(eye.X,math.max(eye.Y,floor+7),eye.Z)
    return eye,a,46+7*retract-3*endPan
end
