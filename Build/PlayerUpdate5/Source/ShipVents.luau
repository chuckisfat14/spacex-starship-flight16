--!optimize 2
-- S43. White side discharge during the landing flip and the final approach.
-- Port layout comes from work/ship/livery.py, diskpair(). The photographs
-- constrain the region and direction. Valve histories are a visual fit.
local F=require(script.Parent.Flight)
local R=require(script.Parent.Recovery)
local K=F.k
local V=Vector3.new
local rgb,CS=Color3.fromRGB,ColorSequence.new
local steam=CS(rgb(213,232,255),rgb(247,250,254))
local point=NumberSequenceKeypoint.new
local noise,exp=math.noise,math.exp
local band=R.band
local Y=Vector3.yAxis
local Vents={}
Vents.__index=Vents

local function socket(parent,name,p)
    local v=Instance.new("Attachment")
    v.Name=name
    v.Position=p*K
    v.Parent=parent
    return v
end
local function orient(p,dir)
    local z=dir:Cross(if math.abs(dir.Y)<.94 then Y else Vector3.zAxis).Unit
    return CFrame.fromMatrix(p*K,dir,z:Cross(dir),z)
end
local function opacity(a,b,c,d)
    return NumberSequence.new({point(0,1-a),point(.19,1-b),point(.63,1-c),point(1,1-d)})
end
local function beam(fx,start,finish,name,mask)
    local b=fx:beam(start,finish,mask,steam,{1,1,1,1})
    b.Name=name b.LightEmission=.052 b.LightInfluence=.24 b.Brightness=1.19
    b.Segments=if mask=="steam" then 4 else 12
    return b
end
-- Give the core a continuous narrow throat. The engine and mist textures
-- both fade in from transparent edges, which would leave a gap at the port.
local function makeMask()
    local api=game:GetService("AssetService")
    -- For a stretched Roblox Beam the vertical image axis follows the jet.
    local w,h=64,256
    local tex=api:CreateEditableImage({Size=Vector2.new(w,h)})
    if not tex then return end
    local data=buffer.create(w*h*4)
    for j=0,h-1 do
        for i=0,w-1 do
            local u=(j+.5)/h
            local v=(i+.5)*2/w-1
            local bend=.22*math.noise(9*u,1.37,7.51)+.087*math.noise(28*u,6.1,1.8)
            local coarse=math.noise(17*u,v*3.1,9.1)
            local fine=math.noise(43*u,v*6.55,.72)+.48*math.noise(98*u,19*v,1.18)
            local a=(v-u*bend)/math.max(.17,.455+(.092+.182*u)*coarse+.135*fine*u)
            local alpha=math.exp(-math.abs(a)^2.22)*math.clamp(1+(.32+.85*u)*(coarse+fine*.72),.16,1)
            local offset=(j*w+i)*4
            buffer.writeu32(data,offset,16777215+math.floor(255*alpha+.5)*16777216)
        end
    end
    tex:WritePixelsBuffer(Vector2.zero,tex.Size,data)
    local status,content=api:CreateDataModelContentAsync(Content.fromObject(tex))
    tex:Destroy()
    if status.Name=="Success" then return content end
end
local function make(fx,origin,side,mask)
    local tag="S43 vent "..(if side==1 then "R" else "L")
    local theta=math.rad(side*136)
    local normal=V(math.sin(theta),0,math.cos(theta))
    local p=normal*4.558+Y*30.66
    local start=socket(origin,tag,p)
    start.CFrame=orient(p,normal)
    local finish=socket(origin,tag.." stream",p)
    local core=beam(fx,start,finish,"Pressure jet","jet")
    local fan=beam(fx,start,finish,"Expansion","core")
    if mask then
        core.TextureContent=mask
        fan.TextureContent=mask
    end
    core.LightInfluence=.14 core.Brightness=1.12 core.LightEmission=.035
    fan.LightInfluence=.16
    local puffs={}
    for i=1,13 do
        local a=socket(origin,tag.." cloud "..i,p)
        local b=socket(origin,tag.." drift "..i,p)
        local cloud=beam(fx,a,b,"Condensation","steam")
        puffs[i]={a=a,b=b,cloud=cloud}
    end
    return {side=side,p=p,normal=normal,finish=finish,core=core,fan=fan,puffs=puffs}
end
function Vents.new(fx,origin)
    local ok,mask=pcall(makeMask)
    if not ok then mask=nil end
    return setmetatable({make(fx,origin,1,mask),make(fx,origin,-1,mask),motion=table.create(18)},Vents)
end
local function clear(q)
    if not q.active then return end
    q.active=false q.core.Enabled=false q.fan.Enabled=false
    for _,w in q.puffs do w.cloud.Enabled=false end
end
local function flux(t,side)
    -- Strong stream at relight, then a narrower plume blown toward the
    -- shoulder as the Ship straightens. Slightly offset the two sides.
    local u=t-(if side==1 then 0 else .19)
    local flip=band(u,214.09,214.62,217.38,219.18)
    local descent=band(u,217.38,219.18,227.34,230.96)
    local flicker=.95+.087*noise(8.35*u,side,.24)+.066*noise(23*u,4.6,side)
    local drift=.44+.14*noise(u*1.12,.77,side)+.17*band(u,222,224,225.5,227.3)
    return math.clamp((flip+drift*descent)*flicker*(if side==1 then 1 else .81),0,1)
end

-- Sample the recent position and velocity of the actual outlet. Released
-- parcels carry the Ship's translational and angular velocity, then slow
-- in the ambient air. Computing from replay time also works on a direct seek.
local spacing=1/60
local wind=V(-2.2,0,1.2)
local function path(frames,age)
    local u=age/spacing
    local i=math.floor(u)
    return frames[i+1]:Lerp(frames[i+2],u-i)
end
local function parcel(q,root,frames,t,age)
    local born=t-age
    local frame=path(frames,age)
    local now=frame:PointToWorldSpace(q.p*K)/K
    local prev=path(frames,age+spacing):PointToWorldSpace(q.p*K)/K
    local velocity=(now-prev)/spacing
    local strength=flux(born,q.side)
    local outward=frame:VectorToWorldSpace(q.normal)
    local tau=.057
    local travel=tau*(1-exp(-age/tau))
    local gas=now+wind*age+(velocity-wind+outward*(65+38*strength))*travel
    local p=root:PointToObjectSpace(gas*K)/K
    -- A rotating barrel deflects the passing flow at its surface.
    return p+q.normal*math.max(0,4.56-p:Dot(q.normal)),strength
end
local function draw(q,root,frames,t)
    local f=flux(t,q.side)
    if f<=.001 and flux(t-.24,q.side)<=.001 then clear(q) return end
    q.active=true
    local length=.082+.038*f
    local endPoint=parcel(q,root,frames,t,length)
    local delta=endPoint-q.p
    local tangent=endPoint-parcel(q,root,frames,t,length*.82)
    tangent=if tangent.Magnitude>.001 then tangent.Unit else q.normal
    q.finish.CFrame=orient(endPoint,tangent)
    local width=(.76+.24*f)*(1+.144*noise(t*9.6,3.1,q.side))
    local core,fan=q.core,q.fan
    for _,b in {core,fan} do
        b.Enabled=f>.002
        b.CurveSize0=math.min(2.55,delta.Magnitude*.43)*K
        b.CurveSize1=delta.Magnitude*.39*K
    end
    core.Width0=.26*K core.Width1=width*1.31*K
    fan.Width0=.38*K fan.Width1=width*2.21*K
    core.Transparency=opacity(.92*f,.94*f,.56*f,0)
    fan.Transparency=opacity(.36*f,.43*f,.28*f,0)

    -- Overlapping soft, moving condensate. Each packet keeps its own
    -- release time, avoiding a repeating scroll or a line of identical dots.
    local cycle=.244
    for i,w in q.puffs do
        local age=(t+q.side*.057+cycle*i/#q.puffs)%cycle
        local u=age/cycle
        local p,birth=parcel(q,root,frames,t,age)
        local level=birth*band(u,.012,.142,.42,1)
        local b=w.cloud
        b.Enabled=level>.002
        if not b.Enabled then continue end
        local old=parcel(q,root,frames,t,math.max(0,age-.011))
        local direction=p-old
        direction=if direction.Magnitude>.001 then direction.Unit else q.normal
        local seed=(t-age)*19.15
        local scatter=V(noise(seed,1.3,q.side),noise(seed,2.7,q.side),noise(seed,4.1,q.side))
        p+=scatter*(.23+u*1.39)*u
        local size=(.38+u*(2.68+u*1.22))*(1+.32*noise(seed,1.87,3.47))
        local extent=direction*size*(.76+.23*noise(seed,.4,1.8))
        w.a.Position=(p-extent)*K w.b.Position=(p+extent)*K
        b.Width0=size*.82*K b.Width1=size*1.25*K
        b.Transparency=opacity(0,.26*level,.32*level,0)
    end
end
function Vents:step(t)
    if not F.recovery or t<214 or t>231.5 then
        clear(self[1]) clear(self[2])
        return
    end
    -- Share the last quarter second of rotation and translation across
    -- both outlets. Always sample relative to t, even on a backwards seek.
    local frames=self.motion
    for i=1,18 do frames[i]=R.pose("S",t-(i-1)*spacing) end
    draw(self[1],frames[1],frames,t) draw(self[2],frames[1],frames,t)
end
return Vents
