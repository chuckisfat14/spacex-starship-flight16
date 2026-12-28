-- Minimal offline CFrame, Vector3 and Instance math harness. No Roblox APIs emulated beyond this test.
local Vector3 = {}
local V = {}
V.__index = V
function Vector3.new(x,y,z)
    return setmetatable({X=x or 0,Y=y or 0,Z=z or 0}, V)
end
local function vec(x,y,z) return Vector3.new(x,y,z) end
function V.__sub(a,b) return vec(a.X-b.X,a.Y-b.Y,a.Z-b.Z) end
function V.__add(a,b) return vec(a.X+b.X,a.Y+b.Y,a.Z+b.Z) end
function V.__mul(a,b)
    if type(a)=="number" then return b*a end
    return vec(a.X*b,a.Y*b,a.Z*b)
end
function V:dot(a) return self.X*a.X+self.Y*a.Y+self.Z*a.Z end
local CFrame = {}
local C = {}
C.__index=C
function CFrame.fromMatrix(a,x,y,z) return setmetatable({Position=a,x=x,y=y,z=z},C) end
function CFrame.new(x,y,z)
    local pos = if type(x)=="table" then x else vec(x,y,z)
    return CFrame.fromMatrix(pos,vec(1,0,0),vec(0,1,0),vec(0,0,1))
end
CFrame.identity=CFrame.new(0,0,0)
function CFrame.Angles(x,y,z)
    assert(x==0 and z==0)
    local c=math.cos(y)
    local s=math.sin(y)
    return CFrame.fromMatrix(vec(0,0,0),vec(c,0,-s),vec(0,1,0),vec(s,0,c))
end
function C:rot(v)
    return self.x*v.X+self.y*v.Y+self.z*v.Z
end
function C:Inverse()
    local o=self.Position
    local a=self.x
    local b=self.y
    local c=self.z
    return CFrame.fromMatrix(vec(-o:dot(a),-o:dot(b),-o:dot(c)),vec(a.X,b.X,c.X),vec(a.Y,b.Y,c.Y),vec(a.Z,b.Z,c.Z))
end
function C.__mul(a,b)
    return CFrame.fromMatrix(a.Position+a:rot(b.Position),a:rot(b.x),a:rot(b.y),a:rot(b.z))
end
local Instance={}
local O={}
function O.__index(self,key)
    if key=="WorldCFrame" then return self.Parent.CFrame * self.CFrame end
    return O[key]
end
function Instance.new(t) return setmetatable({kind=t,desc={}},O) end
function O:Destroy() self.Parent=nil end
function O:IsA(t) return t==self.kind or (t=="BasePart" and self.kind=="MeshPart") end
function O:GetDescendants() return self.desc end
function O:FindFirstChild(key) return nil end
function O:SetAttribute(key,value) self[key]=value end
local game = {}
local fake = {Heartbeat={}}
function game:GetService(n)
    assert(n=="RunService")
    return fake
end
function fake.Heartbeat:Connect(fn)
    self.callback = fn
    return {Disconnect=function() self.callback=nil end}
end

-- Extend the minimal controller harness to cover the flight and fracture APIs.
local VX=vec(1,0,0)
local VY=vec(0,1,0)
local VZ=vec(0,0,1)
Vector3.zero=vec(0,0,0)
Vector3.one=vec(1,1,1)
function V.__unm(a) return vec(-a.X,-a.Y,-a.Z) end
function V.__div(a,b)
    if type(b)=="table" then return vec(a.X/b.X,a.Y/b.Y,a.Z/b.Z) end
    return vec(a.X/b,a.Y/b,a.Z/b)
end
function V.__mul(a,b)
    if type(a)=="number" then return b*a end
    if type(b)=="table" then return vec(a.X*b.X,a.Y*b.Y,a.Z*b.Z) end
    return vec(a.X*b,a.Y*b,a.Z*b)
end
function V.__tostring(a) return string.format("<%.4f, %.4f, %.4f>",a.X,a.Y,a.Z) end
V.Dot=V.dot
function V:Cross(a) return vec(self.Y*a.Z-self.Z*a.Y,self.Z*a.X-self.X*a.Z,self.X*a.Y-self.Y*a.X) end
function V:Lerp(a,u) return self+(a-self)*u end
function V.__index(self,k)
    if k=="Magnitude" then return math.sqrt(self:dot(self)) end
    if k=="Unit" then return self/self.Magnitude end
    return V[k]
end
function C.__index(self,k)
    if k=="RightVector" or k=="XVector" then return self.x end
    if k=="UpVector" or k=="YVector" then return self.y end
    if k=="ZVector" then return self.z end
    if k=="LookVector" then return -self.z end
    if k=="Rotation" then return CFrame.fromMatrix(Vector3.zero,self.x,self.y,self.z) end
    return C[k]
end
function C.__add(a,b) return CFrame.fromMatrix(a.Position+b,a.x,a.y,a.z) end
function C.__sub(a,b) return CFrame.fromMatrix(a.Position-b,a.x,a.y,a.z) end
function C.__mul(a,b)
    if b.Position then
        return CFrame.fromMatrix(a.Position+a:rot(b.Position),a:rot(b.x),a:rot(b.y),a:rot(b.z))
    end
    return a.Position+a:rot(b)
end
function C:ToObjectSpace(b) return self:Inverse()*b end
function C:PointToObjectSpace(b) return self:VectorToObjectSpace(b-self.Position) end
function C:PointToWorldSpace(b) return self.Position+self:rot(b) end
function C:VectorToObjectSpace(b) return vec(b:dot(self.x),b:dot(self.y),b:dot(self.z)) end
C.VectorToWorldSpace=C.rot
function CFrame.fromAxisAngle(a,r)
    local c=math.cos(r) local s=math.sin(r)
    local function q(v) return v*c+a:Cross(v)*s+a*(a:dot(v)*(1-c)) end
    return CFrame.fromMatrix(Vector3.zero,q(VX),q(VY),q(VZ))
end
function CFrame.Angles(x,y,z)
    local function q(...) return CFrame.fromAxisAngle(...) end
    return q(VX,x)*q(VY,y)*q(VZ,z)
end
function C:ToAxisAngle()
    local d=math.clamp(.5*(self.x.X+self.y.Y+self.z.Z-1),-1,1)
    local a=vec(self.y.Z-self.z.Y,self.z.X-self.x.Z,self.x.Y-self.y.X)
    if a.Magnitude<1e-10 then
        if d>0 then return VX,0 end
        a=self.x+VX
        if a.Magnitude<1e-8 then a=self.y+VY end
        if a.Magnitude<1e-8 then a=self.z+VZ end
    end
    return a.Unit,math.acos(d)
end
function C:Lerp(b,f)
    if f==1 then return b elseif f==0 then return self end
    local a,r=self:ToObjectSpace(b):ToAxisAngle()
    return CFrame.new(self.Position:Lerp(b.Position,f))*self.Rotation*CFrame.fromAxisAngle(a,r*f)
end
local Random={}
function Random.new(seed)
    local gen={s=math.floor(seed)%2147483647}
    function gen:NextNumber(a,b)
        self.s=(self.s*16807)%2147483647
        if not a then return self.s/2147483647 end
        return a+(b-a)*self.s/2147483647
    end
    function gen:NextInteger(a,b) return math.floor(self:NextNumber(a,b+1)) end
    return gen
end
local Enum={BulkMoveMode={FireCFrameChanged=true}}
local workspace=Instance.new("Workspace")
function workspace:BulkMoveTo(parts,poses,event)
    assert(#parts==#poses)
    for i,p in ipairs(parts) do
        assert(p.Parent,"Unparented body")
        p.CFrame=poses[i]
    end
end
function O:GetChildren() return self.desc end
function O:Clone()
    local p=Instance.new(self.kind)
    for _,k in ipairs({"Name","CFrame","Size","CanQuery","CanCollide","Anchored","Transparency"}) do p[k]=self[k] end
    return p
end
function O.__index(self,key)
    if key=="WorldCFrame" then return self.Parent.CFrame * self.CFrame end
    if key=="Position" then return self.CFrame.Position end
    return O[key]
end
function O:GetAttribute(key) return self[key] end

local F=(function()
-- Compressed ascent and fictional unpowered return. Studs in poses, metres in trajectory calculations.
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
local bearing=A(0,rad(-70),0)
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
    F.kind=if F.mode==1 then nil elseif F.mode%2==0 then "S" else "B"
    F.graze=F.mode==2 or F.mode==3
    F.strike=F.mode>=4
    F.start=if F.graze then 23 else -10
    F.hit={}
    F.contact={}
    F.events={}
    F.tower={}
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
    F.finish=F.hit.S+11.52
end
function F.resolve(events)
    F.events=events
    for _,ev in ipairs(events) do
        local k=ev.kind
        if not F.tower[k] then F.tower[k]=ev end
        if ev.collapse and ev.time<F.hit[k] then
            F.hit[k]=ev.time
            F.contact[k]=ev.point
        end
    end
    if not F.graze then F.finish=math.max(F.hit.B,F.hit.S)+11.52 end
end
function F.intro()
    if F.strike and F.tower[F.kind] then return F.tower[F.kind].time-4.4 end
    return F.start
end
function F.visible(k) return not F.graze or k==F.kind end
F.prepare(1)
function F.thrust(kind,id,t)
    if F.graze then return 0 end
    if kind=="B" then
        local delay=((id*7)%13)*.057
        return F.ease(t,-2.38+delay,-.39+delay*.55)*(1-F.ease(t,if id<=3 then F.boosterOff-.14 else F.meco-.2,if id<=3 then F.boosterOff else F.meco))
    end
    return F.ease(t,F.sep-.19+(id%3)*.035,F.sep+.17)*(1-F.ease(t,F.shipOff-.19,F.shipOff))
end
function F.phase(t)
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
return F

end)()
for k,t in pairs(F.hit) do print(k,t,F.contact[k]/3.5);for _,s in ipairs({18,20,31,t}) do print(s,F.pose(k,s)) end end
