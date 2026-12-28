-- Shared ascent, double recovery and alternate damage studies.
local R=require(script.Parent.Recovery)
local V, C, A = Vector3.new, CFrame.new, CFrame.Angles
local sin,cos,rad = math.sin,math.cos,math.rad
local F = { start=-10, meco=16.6, sep=18, boosterOff=19, shipOff=22, k=3.5, floor=-13.048 }
local function s(x) x=math.clamp(x,0,1) return x*x*(3-2*x) end
function F.ease(t,a,b) return s((t-a)/(b-a)) end
function F.ground(x,z)
    local u=.83867057*x+.54463904*(z-117.25)
    local v=.54463904*x-.83867057*(z-117.25)
    local floor=F.floor*3.5
    if math.abs(v)<36.22 then
        if math.abs(u)<36.22 then return 10.02 end
        if math.abs(v)<28.9 then return floor+math.max(0,4.24-.03*math.abs(u)) end
    end
    if u>157.5 and u<385 and v>80.5 and v<129.5 then return (u-157.5)/227.5*floor end
    local drop=math.max(math.abs(u)-157.5,v-143.5,-v-94.5)
    return floor*math.clamp(drop/42,0,1)
end
local function inertial(t)
    local t=math.max(0,t)
    local a=math.min(F.meco,t)
    local b=math.max(0,t-F.meco)
    local u=math.max(0,a-5)
    local speed=4.6*a+.105*a*a
    local side=.165*u^2
    local y=39.85+2.3*a*a+.035*a^3+speed*b-4*b^2
    local x=.055*u^3+side*b
    return V(x,y,33.5), V(side,speed-8*b,0),math.atan2(side,math.max(.001,speed))
end
local p0,v0,theta=inertial(F.sep)
-- Turn the departure across unoccupied flats, well away from both modeled built-up areas.
local launch=V(0,0,33.5)
local studyBearing=A(0,rad(-70),0)
local bearing=studyBearing
R.initialize(p0,v0,theta)
F.bearing=bearing
local axis=V(sin(theta),cos(theta),0)
local center={B=36.15,S=26.05}
local function travel(kind,t)
    if t<F.sep then
        local p,v,q=inertial(t)
        if kind=="S" then p+=V(sin(q),cos(q),0)*62.2 end
        return p,v,q,0,0
    end
    local h=t-F.sep
    local ship=kind=="S"
    local duration=ship and F.shipOff-F.sep or F.boosterOff-F.sep
    local burn=math.min(h,duration)
    local dir=ship and V(sin(theta+.06),cos(theta+.06),.031) or axis
    local power=ship and 16.6 or 1.63
    local v=v0+dir*(power*burn)-V(0,9.81*h,0)
    local p=p0+(if ship then axis*62.20 else Vector3.zero)+v0*h+dir*(power*burn*(h-.5*burn))-V(0,4.905*h*h,0)
    local yaw,roll,pitch
    if ship then
        pitch=theta+rad(4)*s(h/4)+rad(101)*s((h-4)/26)+rad(37)*sin((h-6)*.217)*s((h-6)/8)
        yaw=rad(11)*sin(.2*h)*s(h/11)
        roll=rad(-3.6)*h*s((h-2)/8)
    else
        pitch=theta-rad(148)*s((h-.8)/17)-rad(53)*s((h-14)/18)
        yaw=rad(5)*sin(.26*h)*s(h/7)
        roll=rad(2.3)*h*s((h-2)/8)
    end
    return p,v,pitch,yaw,roll
end
-- Modes select a path only. Tower damage comes from the geometry sweep.
F.modes={"Flight","Ship scrape","Booster scrape","Ship strike","Booster strike"}
F.modes[8]="Double catch"
F.mode=1
F.events={}
local function pass(kind,t)
    local h=t-27
    local len=2*center[kind]*F.k
    local x=math.clamp(h,-5,8)*24.5
    local z=31.1+len+.48*h*h
    local y=kind=="S" and 181 or 212
    local root=C(x,y,z)*A(-math.pi*.5,0,0)
    local cf=root*C(0,len*.5,0)
    local v=V(24.5,0,.96*h)/F.k
    return root,cf,v,cf.Position/F.k
end
local function correction(kind,t)
    -- Preserve position and velocity through hot staging, then ease into a
    -- separate fictional path over the pad. Vertical motion stays ballistic.
    local start=F.sep
    local finish=if kind=="B" then 44.43 else 54.87
    local duration=finish-start
    local u=(t-start)/duration
    local stop,vStop=travel(kind,finish)
    local endP=launch+(bearing:VectorToWorldSpace(stop-launch))
    local endV=bearing:VectorToWorldSpace(vStop)
    local dist=V(-endP.X,0,-endP.Z)
    local delta=V(if kind=="S" then -54 else 32,0,if kind=="S" then -15 else -38)-endV*V(1,0,1)
    return dist*(3*u*u-2*u^3)+delta*(duration*u*u*(u-1)),
        dist*((6*u-6*u*u)/duration)+delta*(3*u*u-2*u)
end
function F.pose(kind,t)
    if F.recovery and t>=F.sep then return R.pose(kind,t) end
    if F.graze and F.kind==kind then return pass(kind,t) end
    local p,v,q,yaw,roll=travel(kind,t)
    p=launch+bearing:VectorToWorldSpace(p-launch)
    v=bearing:VectorToWorldSpace(v)
    if F.strike and F.kind==kind and t>=F.sep then
        local dp,dv=correction(kind,t)
        p+=dp v+=dv
    end
    local cf=C(p*3.5)*bearing*A(yaw,0,-q)*A(0,roll,0)*bearing:Inverse()
    local root=cf*C(0,-center[kind]*3.5,0)
    return root,cf,v,p
end
-- Conservative support points for a player-visible collision with the flats.
local function lowest(kind,t)
    local root=F.pose(kind,t)
    local dx,dy,dz=root.RightVector.Y,root.UpVector.Y,root.ZVector.Y
    local dr=math.sqrt(dx*dx+dz*dz)
    local x,z=math.abs(dx),math.abs(dz)
    local extra
    if kind=="S" then
        extra=math.min(-x*8.28,dy*13.35-x*8.28,dy*38.43-4.5*dr,
            dy*42.1-x*7.23-z*1.7,dy*48.6-2.4*dr,dy*51.8-.68*dr,dy*52.1)
    else
        extra=math.min(-dr*1.77,.5-dr*5.03,dy*72.3-dr*4.5,dy*65.46-8.64*x-z*1.6,dy*65.46+8.64*dz-1.6*x)
    end
    return root.Position.Y/3.5+extra-F.floor
end
function F.prepare(mode)
    F.mode=mode or 1
    F.recovery=F.mode==8
    bearing=if F.recovery then R.bearing else studyBearing
    F.bearing=bearing
    F.kind=if F.mode==1 then nil elseif F.mode%2==0 then "S" else "B"
    F.graze=F.mode==2 or F.mode==3
    F.strike=F.mode==4 or F.mode==5
    F.start=if F.graze then 23 else -10
    F.hit={}
    F.contact={}
    F.events={}
    F.tower={}
    if F.recovery then
        F.kind=nil
        F.hit={B=R.finish+60,S=R.finish+60}
        F.contact={B=Vector3.zero,S=Vector3.zero}
        F.finish=R.finish
        return
    end
    if F.graze then
        F.hit={B=39,S=39}
        F.contact={B=Vector3.zero,S=Vector3.zero}
        F.finish=35
        return
    end
    for _,kind in ipairs({"B","S"}) do
    local lo,hi=F.shipOff,80
    for i=1,30 do
        local t=.5*(lo+hi)
        if lowest(kind,t)>0 then lo=t else hi=t end
    end
    F.hit[kind]=hi
    local origin,cf=F.pose(kind,hi)
    local loc=origin.Position
    if origin.UpVector.Y<0 then loc+=origin.UpVector*(center[kind]*7) end
    F.contact[kind]=V(loc.X,F.floor*3.5,loc.Z)
end
    F.finish=F.hit.S+13.85
end
function F.resolve(events)
    if F.recovery then return end
    F.events=events
    for _,ev in ipairs(events) do
        local k=ev.kind
        if not F.tower[k] then F.tower[k]=ev end
        if ev.collapse and ev.time<F.hit[k] then
            F.hit[k]=ev.time
            F.contact[k]=ev.point
        end
    end
    if not F.graze then F.finish=math.max(F.hit.B,F.hit.S)+13.85 end
end
function F.intro()
    if F.strike and F.tower[F.kind] then return F.tower[F.kind].time-4.4 end
    return F.start
end
function F.visible(k) return not F.graze or k==F.kind end
F.prepare(1)
function F.thrust(kind,id,t)
    if F.graze then return 0 end
    if F.recovery and t>=F.sep then return R.thrust(kind,id,t) end
    if kind=="B" then
        local delay=((id*7)%13)*.057
        return F.ease(t,-2.38+delay,-.39+delay*.55)*(1-F.ease(t,if id<=3 then F.boosterOff-.14 else F.meco-.2,if id<=3 then F.boosterOff else F.meco))
    end
    return F.ease(t,F.sep-.19+(id%3)*.035,F.sep+.17)*(1-F.ease(t,F.shipOff-.19,F.shipOff))
end
function F.phase(t)
    if F.recovery and t>=F.sep then return R.phase(t) end
    if F.graze then
        local first=F.events[1]
        if first and t>=first.time then return t<first.time+1 and "Glancing contact" or "Local damage" end
        return "Slow approach"
    end
    if F.strike and F.tower[F.kind] then
        local dt=t-F.tower[F.kind].time
        if dt>=-4.4 and dt<0 then return "Tower approach" end
        if dt>=0 and (F.kind=="S" or dt<9.28) then
            return if dt<.8 then "Tower impact" elseif dt<6.3 then "Tower collapse" else "Debris field"
        end
    end
    if t<-3 then return "Flame diverter" elseif t<0 then return "Engine startup" elseif t<4.8 then return "Liftoff"
    elseif t<F.meco then return "Ascent" elseif t<F.sep-.19 then return "Booster cutoff"
    elseif t<F.boosterOff then return "Hot staging" elseif t<F.shipOff then return "Stage separation"
    elseif t<F.shipOff+3 then return "All engines off" elseif t<F.hit.B then return "Unpowered descent"
    elseif t<F.hit.B+4.1 then return "Booster impact" elseif t<F.hit.S then return "Ship descent"
    elseif t<F.finish-.02 then return "Ship impact" end
    return "End of simulation"
end
-- The camera may be tracking an orbital twin while the physical stage
-- is parked off-world. Sample only engines present in this viewer's scene.
local function channel(k,count,eye,t,orbit)
    local inSpace=orbit~=nil
    if not F.visible(k) or t>=F.hit[k] or (inSpace and k=="B")
        or (not inSpace and F.recovery and R.hidden(k,t)) then
        return 0,0,math.huge
    end
    local firing,level=0,0
    for i=1,count do
        local u=math.clamp(F.thrust(k,i,t),0,1)
        if u>.0001 then firing+=1 level+=u end
    end
    if firing==0 then return 0,0,math.huge end
    local foot=orbit or F.pose(k,t)
    return level,level/firing,(eye-foot.Position).Magnitude/3.5
end
function F.engineLoad(t,eye,orbit,playing)
    if not playing then return 0,0,math.huge,0,0,math.huge end
    local b,bp,bd=channel("B",33,eye,t,orbit)
    local s,sp,sd=channel("S",6,eye,t,orbit)
    return b,bp,bd,s,sp,sd
end
return F
