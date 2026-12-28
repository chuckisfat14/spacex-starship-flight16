-- Extend the workspace's existing tower frame harness with enough studio
-- services to run all Rider entry points without publishing or connecting.
Vector3.xAxis=VX
Vector3.yAxis=VY
Vector3.zAxis=VZ
function CFrame.lookAt(p,q,up)
    local z=(p-q).Unit
    local x=(up or VY):Cross(z).Unit
    return CFrame.fromMatrix(p,x,z:Cross(x),z)
end
local function scalar(a) return a end
local function const()
    return setmetatable({}, {__index=function(_,k) return k end})
end
setmetatable(Enum,{__index=function(_,k) return const() end})
local Color3={fromRGB=vec}
local BrickColor={new=scalar}
local PhysicalProperties={new=scalar}
local UDim={new=scalar}
local UDim2={fromScale=scalar,fromOffset=scalar}
local Vector2={new=scalar}
local ColorSequenceKeypoint={new=scalar}
local ColorSequence={new=scalar}
local NumberSequence={new=scalar}
local function event()
    local e={}
    function e:Connect(fn) self.fn=fn end
    function e:Fire(...) return self.fn(...) end
    return e
end
local function holder()
    return setmetatable({},{__index=function(self,k)
        local q=event()
        self[k]=q
        return q
    end})
end
local player={UserId=1000,CharacterRemoving=event()}
local run=holder()
function run:IsStudio() return true end
local services={Players={LocalPlayer=player},RunService=run,UserInputService=holder()}
function services.UserInputService:GetLastInputType() return {Name="Keyboard"} end
function game:GetService(k) return assert(services[k],k) end
local rec={orbitIn=44,orbitOut=191,shipCatch=232,boostCatch=64,thrust=function(k,i,t) return if t<68 then 1 else 0 end}
local stages={B=CFrame.new(0,12.95,117.25),S=CFrame.new(0,266,117.25)}
local function pose(kind,t)
    return stages[kind],stages[kind],vec(0,t*8,0)
end
local script={Parent={Recovery=rec,Director={haze=function() end},
    Flight={pose=pose,meco=16.6,sep=18}}}
function script.Parent:FindFirstChild() return nil end
local require=scalar
workspace.Gravity=196.2
workspace.CurrentCamera={ViewportSize=vec(1920,1080,0)}
local parts={}
function Instance.new(t)
    local g=setmetatable({kind=t,desc={},Name=t},O)
    table.insert(parts,g)
    if t=="Part" then
        g.Transparency=0
        g.CFrame=CFrame.identity
        g.PivotOffset=CFrame.identity
        g.AssemblyLinearVelocity=Vector3.zero
        g.AssemblyAngularVelocity=Vector3.zero
        g.LocalTransparencyModifier=0
        g.AssemblyMass=1.2
    end
    if t=="ProximityPrompt" then
        g.Triggered=event()
        g.PromptButtonHoldBegan=event()
        g.PromptButtonHoldEnded=event()
    end
    if t=="TextButton" then g.InputBegan=event() end
    if t=="BindableEvent" then g.Event=event() end
    return g
end
function O:FindFirstChild(k)
    for _,v in self.desc do if v.Name==k and v.Parent==self then return v end end
end
function O:FindFirstChildOfClass(k)
    for _,v in self.desc do if v.kind==k and v.Parent==self then return v end end
end
function O:IsA(t)
    return t==self.kind or t=="BasePart" and self.kind=="Part"
end
function O:GetChildren()
    local out={}
    for _,v in self.desc do if v.Parent==self then table.insert(out,v) end end
    return out
end
function O:GetDescendants()
    local out={}
    local function walk(q)
        for _,v in q:GetChildren() do
            table.insert(out,v)
            walk(v)
        end
    end
    walk(self)
    return out
end
function O:ClearAllChildren() self.desc={} end
function O:InputHoldBegin() self.PromptButtonHoldBegan:Fire(player) end
function O:InputHoldEnd() self.PromptButtonHoldEnded:Fire(player) end
function O:ChangeState(s) self.state=s end
function O:Move() end
function O:GetPivot()
    if self.PrimaryPart then return self.PrimaryPart.CFrame*self.PrimaryPart.PivotOffset end
    return self.CFrame or CFrame.identity
end
function O:PivotTo(cf)
    local delta=cf*self:GetPivot():Inverse()
    for _,v in self:GetDescendants() do
        if v.kind=="Part" then v.CFrame=delta*v.CFrame end
    end
end
function O.__newindex(self,k,v)
    if k=="Parent" then
        if v and not table.find(v.desc,self) then table.insert(v.desc,self) end
        rawset(self,"_parent",v)
    else rawset(self,k,v) end
end
function O.__index(self,k)
    if k=="Parent" then return rawget(self,"_parent") end
    if k=="Position" then return self.CFrame.Position end
    if k=="WorldPosition" then return (self.Parent.CFrame*self.CFrame).Position end
    return O[k] or O.FindFirstChild(self,k)
end
local function node(t,n,parent)
    local q=Instance.new(t)
    q.Name=n
    q.Parent=parent
    return q
end
local ch=node("Model","StarterCharacter",workspace)
player.Character=ch
player.PlayerGui=node("PlayerGui","PlayerGui")
local h=node("Humanoid","Humanoid",ch)
h.RigType="R6"
h.Health=100
h.WalkSpeed=16
h.AutoRotate=true
h.RequiresNeck=true
h.PlatformStand=false
h.EvaluateStateMachine=true
function O:FindFirstAncestorOfClass(kind)
    local p=self.Parent
    while p do
        if p.kind==kind then return p end
        p=p.Parent
    end
end
function O:Clone()
    local q=Instance.new(self.kind)
    for _,k in {"Name","CFrame","Size","CanQuery","CanCollide","Anchored","Transparency"} do q[k]=self[k] end
    for _,child in self:GetChildren() do child:Clone().Parent=q end
    return q
end
local refs={}
