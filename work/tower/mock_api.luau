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
