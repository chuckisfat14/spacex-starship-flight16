-- A vehicle-relative inspection camera. Camera axes stay level as the vehicle
-- turns. Launch, coast and entry share the same east/up/south input frame.
local UIS=game:GetService("UserInputService")
local F=require(script.Parent.Flight)
local R=require(script.Parent.Recovery)
local C,V=CFrame.new,Vector3.new
local X,Y,Z=Vector3.xAxis,Vector3.yAxis,Vector3.zAxis
local MB1,MB2,touch=Enum.UserInputType.MouseButton1,Enum.UserInputType.MouseButton2,Enum.UserInputType.Touch
local rate=.00535
local View={}
View.__index=View
local function locked(self)
    return self.s.cam~=5 or self.s.walk or self.s.menu or self.s.cameraMenu or UIS:GetFocusedTextBox()~=nil
end
function View:reset()
    self.azimuth=-.68
    self.elevation=.12
    self.distance=1
    self.pan=Vector3.zero
end
function View:rotate(dx,dy)
    self.azimuth=(self.azimuth-rate*dx+math.pi)%(math.pi*2)-math.pi
    self.elevation=math.clamp(self.elevation+rate*dy,-1.525,1.525)
end
function View:zoom(steps)
    self.distance=math.clamp(self.distance*math.exp(-.125*steps),.044,6)
end
function View:release()
    if self.lock then UIS.MouseBehavior=self.lock self.lock=nil end
    self.pointer=nil
    self.prev=nil
    self.fingers={}
end
function View:switch(k)
    local s=self.s
    if not F.visible(k) then k=F.kind end
    s.freeFocus=k
    self.pan=Vector3.zero
end
function View:toggle()
    local s=self.s
    if s.cam==5 then
        self:release()
        s.cam=self.was or 0
    else
        self.was=s.cam
        local k=if s.cam==1 then "B" elseif s.cam==2 or s.cam==4 or s.cam==6 then "S" else s.rider or s.focus
        if k~="B" and k~="S" then
            k=if F.recovery and s.t>=F.sep and s.t<144.3 and not s.inOrbit then "B" else "S"
        end
        s.cam=5
        self:switch(k)
        self:reset()
        if F.recovery and k=="S" and R.hidden("S",s.t) then
            self.azimuth=-.37
            self.elevation=.35
        end
    end
end
local function touches(self)
    local a,b=nil,nil
    for _,v in self.fingers do
        if not a then a=v elseif not b then b=v end
    end
    if not a then return nil end
    if not b then return a end
    return (a+b)*.5,(a-b).Magnitude
end
function View.new(s)
    local self=setmetatable({s=s,fingers={}},View)
    self:reset()
    UIS.InputBegan:Connect(function(i,used)
        if used or locked(self) then return end
        local k=i.UserInputType
        if k==MB2 or k==MB1 or k==Enum.UserInputType.MouseButton3 then
            self.pointer=k
            self.prev=UIS:GetMouseLocation()
            if k==MB2 and not self.lock then
                self.lock=UIS.MouseBehavior
                UIS.MouseBehavior=Enum.MouseBehavior.LockCurrentPosition
            end
        elseif k==touch then self.fingers[i]=i.Position end
    end)
    UIS.InputChanged:Connect(function(i,used)
        if locked(self) then return end
        local k=i.UserInputType
        if k==Enum.UserInputType.MouseWheel and not used then
            self:zoom(i.Position.Z)
        elseif k==Enum.UserInputType.MouseMovement and self.pointer then
            local pos=UIS:GetMouseLocation()
            local delta=if self.lock or not self.prev then Vector2.new(i.Delta.X,i.Delta.Y) else pos-self.prev
            self.prev=pos
            if self.pointer==Enum.UserInputType.MouseButton3 then
                local right=V(math.cos(self.azimuth),0,-math.sin(self.azimuth))
                self.pan+=(-right*delta.X+Y*delta.Y)*(self.scale or .25)
                if self.pan.Magnitude>580 then self.pan=self.pan.Unit*580 end
            else
                self:rotate(delta.X,delta.Y)
            end
        elseif k==touch and self.fingers[i] then
            local a,r=touches(self)
            self.fingers[i]=i.Position
            local b,q=touches(self)
            if q and q>2 and r>2 then self:zoom(8*math.log(q/r)) end
            self:rotate((b.X-a.X)*1.27,(b.Y-a.Y)*1.27)
        end
    end)
    UIS.InputEnded:Connect(function(i)
        if self.pointer==i.UserInputType then self:release() end
        self.fingers[i]=nil
    end)
    UIS.WindowFocusReleased:Connect(function() self:release() end)
    return self
end

function View:draw(cam,t,orbit,dt)
    local s=self.s
    if locked(self) then
        if self.pointer or next(self.fingers) then self:release() end
        if s.cam~=5 or s.walk then return end
    end
    local k=s.freeFocus
    local together=if F.graze then 0 else 1-R.ease(t,17.85,20.65)
    local space=s.inOrbit and k=="S" and orbit:root()
    local basis=if space then orbit.frame.Rotation*R.bearing:Inverse() else CFrame.identity
    local target
    if space then
        target=space:PointToWorldSpace(V(0,91.175,0))
    else
        local _,center=F.pose(k,math.min(t,F.hit[k]))
        local offset=if k=="B" then 26.05 else -36.15
        target=center:PointToWorldSpace(Y*(offset*3.5*together))
    end
    local planar=V(math.sin(self.azimuth),0,math.cos(self.azimuth))
    local radial=planar*math.cos(self.elevation)+Y*math.sin(self.elevation)
    local aspect=cam.ViewportSize.X/math.max(cam.ViewportSize.Y,1)
    local length=if k=="B" then 72.3 else 52.1
    local tall=length+(124.4-length)*together
    local zoomFit=math.max(1,.72/math.max(.25,aspect))
    local distance=tall*3.5*1.521*zoomFit*self.distance
    self.scale=distance*.87/math.max(1,cam.ViewportSize.Y)
    local shift=self.pan
    if space and shift.Magnitude>300 then shift=shift.Unit*300 end
    local focus=target+basis:VectorToWorldSpace(shift)
    if space then
        distance=math.min(distance,1250)
        self.scale=distance*.87/math.max(1,cam.ViewportSize.Y)
    else
        focus=V(focus.X,math.max(-43,focus.Y),focus.Z)
    end
    -- Clamp the pitch *at the ground* instead of locking the look vector.
    -- This leaves the full underside accessible once the vehicle clears it.
    local eye=focus+basis:VectorToWorldSpace(radial*distance)
    local lens=47
    if space then
        -- Follow the full orbit arc. Once the lens reaches the edge of the
        -- globe's mapped cap, finish the zoom optically, with the same
        -- projected size at the subject plane. This also works when panned.
        local maxRise=orbit:maxRise()
        local climb=eye.Y-target.Y
        if climb>maxRise-62 then
            local x=math.max(0,(climb-maxRise+62)/124)
            local rise=if x<1 then climb-62*x*x else maxRise
            local k=rise/climb
            eye=target+(eye-target)*k
            local offset=focus-target
            local backward=(eye-target).Unit
            -- Project the original pan onto a plane through the ship.
            -- A wider lens otherwise recentres any off-axis target.
            local oldBack=basis:VectorToWorldSpace(radial)
            local cosine=math.clamp(oldBack:Dot(backward),-1,1)
            if cosine>.1 and cosine<.999999 then
                local side=oldBack-backward*cosine
                focus=eye-(backward*cosine+side/k)*(distance*k)
            else
                focus=target+offset*k
            end
            lens=math.min(120,math.deg(2*math.atan(math.tan(math.rad(47*.5))/k)))
        end
    else
        local floor=math.max(F.ground(eye.X,eye.Z)+1.7,-43.75)
        eye=V(eye.X,math.max(floor,eye.Y),eye.Z)
    end
    cam.CameraType=Enum.CameraType.Scriptable
    cam.FieldOfView=lens
    cam.CFrame=CFrame.lookAt(eye,focus)
    cam.Focus=C(focus)
    if space then orbit:refresh(cam)
    elseif F.recovery and k=="S" then orbit:backdrop(cam,t) end
end
return View
