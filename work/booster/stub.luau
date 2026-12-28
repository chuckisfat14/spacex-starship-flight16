-- Minimal, deterministic Studio object tree and affine-transform stand-ins.
local V=vector.create
local Vector3={new=V, xAxis=V(1,0,0),yAxis=V(0,1,0),zAxis=V(0,0,1),zero=V(0,0,0)}
local X,Y,Z,O=Vector3.xAxis,Vector3.yAxis,Vector3.zAxis,Vector3.zero
local CFrame={}
CFrame.__index=CFrame
local function mk(x,y,z,t)
    return setmetatable({x=x,y=y,z=z,Position=t},CFrame)
end
function CFrame.new(a,b,c)
    return mk(X,Y,Z,type(a)=="vector" and a or V(a or 0,b or 0,c or 0))
end
CFrame.identity=CFrame.new()
local function rot(cf,v)return cf.x*v.X+cf.y*v.Y+cf.z*v.Z end
function CFrame.__mul(a,b)
    return mk(rot(a,b.x),rot(a,b.y),rot(a,b.z),a.Position+rot(a,b.Position))
end
function CFrame:Inverse()
    local m=mk(V(self.x.X,self.y.X,self.z.X),V(self.x.Y,self.y.Y,self.z.Y),V(self.x.Z,self.y.Z,self.z.Z),O)
    m.Position=-rot(m,self.Position)
    return m
end
function CFrame:ToObjectSpace(other)return self:Inverse()*other end
function CFrame.fromAxisAngle(axis,t)
    local function q(v)return v*math.cos(t)+vector.cross(axis,v)*math.sin(t)+axis*vector.dot(axis,v)*(1-math.cos(t)) end
    return mk(q(X),q(Y),q(Z),O)
end
function CFrame.Angles(a,b,c)return CFrame.fromAxisAngle(X,a)*CFrame.fromAxisAngle(Y,b)*CFrame.fromAxisAngle(Z,c) end
local Color3={new=V}
local Instance={}
function Instance.__index(t,k)
    if k=="Parent" then return rawget(t,"_parent") end
    if k=="WorldCFrame" then return t.Parent.CFrame*t.CFrame end
    return Instance[k]
end
function Instance.__newindex(t,k,v)
    if k=="Parent" then
        if t.Parent then table.remove(t.Parent._kids,table.find(t.Parent._kids,t)) end
        if v then table.insert(v._kids,t) end
        rawset(t,"_parent",v)
    else rawset(t,k,v) end
end
function Instance.new(class)
    return setmetatable({ClassName=class,Name=class,_kids={},_attr={},WorldPivot=CFrame.identity,CFrame=CFrame.identity,PivotOffset=CFrame.identity},Instance)
end
function Instance:IsA(c)return self.ClassName==c or (self.ClassName=="MeshPart" and c=="BasePart") end
function Instance:GetChildren()return table.clone(self._kids) end
function Instance:GetDescendants()
    local list={}
    local function add(q)
        for _,child in ipairs(q._kids) do table.insert(list,child);add(child) end
    end
    add(self);return list
end
function Instance:SetAttribute(k,v)self._attr[k]=v end
function Instance:GetAttribute(k)return self._attr[k] end
function Instance:FindFirstChildOfClass(k)for _,ch in ipairs(self._kids) do if ch.ClassName==k then return ch end end end
function Instance:FindFirstChild(n)for _,ch in ipairs(self._kids) do if ch.Name==n then return ch end end end
function Instance:IsDescendantOf(ancestor)
    return self.Parent~=nil and (self.Parent==ancestor or self.Parent:IsDescendantOf(ancestor))
end
function Instance:ClearAllChildren()for _,ch in ipairs(self:GetChildren()) do ch.Parent=nil end end
function Instance:Clone()
    local new=Instance.new(self.ClassName);new.Name=self.Name;new.Size=self.Size;new.CFrame=self.CFrame
    return new
end
function Instance:GetPivot()
    if self:IsA("MeshPart") then return self.CFrame*self.PivotOffset end
    if self.PrimaryPart then return self.PrimaryPart:GetPivot() end
    return self.WorldPivot
end
function Instance:PivotTo(goal)
    local delta=goal*self:GetPivot():Inverse()
    if self:IsA("MeshPart") then self.CFrame=delta*self.CFrame
    else
        for _,ch in ipairs(self:GetDescendants()) do
            if ch:IsA("MeshPart") then ch.CFrame=delta*ch.CFrame end
        end
        self.WorldPivot=goal
    end
end
function Instance:Destroy()self.Parent=nil;self:ClearAllChildren();self._destroyed=true end
local typeof=function(t)if getmetatable(t)==Instance then return "Instance" else return type(t) end end
local workspace=Instance.new("Workspace")
local Controller=(function()

