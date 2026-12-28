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
