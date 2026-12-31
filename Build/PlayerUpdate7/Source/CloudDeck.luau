--!optimize 2
-- A local marine stratocumulus bank. The two optical surfaces share one
-- projected density field. A depth mask also works when transparent parts
-- sort differently on lower graphics settings or in a telephoto ground view.
local rs=script.Parent
local AS=game:GetService("AssetService")
local light=game:GetService("Lighting")
local Orbit=require(rs.Orbit)
local Portable=require(rs.Portable)
local F=require(rs.Flight)
local R=require(rs.Recovery)
local E=R.ease
local C,V,RGB=CFrame.new,Vector3.new,Color3.fromRGB
local BASE,TOP=1200,1380
local N,STEP,K=1024,16,3.5
local NX=N*N
local SIDE=3408
local D={base=BASE,top=TOP}
D.__index=D

local function pixels(blob,above)
    local offset=if above then 2*NX else NX
    local lut={}
    for i=0,255 do
        local r,g,b=math.max(0,i-9),math.max(0,i-4),math.min(255,i+6)
        if above then r,g,b=i,i,math.min(255,i+3) end
        lut[i]=r+256*g+65536*b
    end
    local p=buffer.create(NX*4)
    for i=0,NX-1 do
        buffer.writeu32(p,i*4,lut[buffer.readu8(blob,i+offset)]+16777216*buffer.readu8(blob,i))
    end
    return p
end
local function material(self,blob,above,mask)
    local im=AS:CreateEditableImage({Size=Vector2.new(N,N)})
    assert(im,"No image slot for weather")
    table.insert(self.images,im)
    im:WritePixelsBuffer(Vector2.zero,im.Size,pixels(blob,above))
    local status,tex=AS:CreateDataModelContentAsync(Content.fromObject(im))
    local function skin(albedo)
        return AS:CreateSurfaceAppearanceAsync({
            ColorMap=albedo,EmissiveMask=Content.fromObject(mask),RoughnessMap=Content.fromObject(mask)
        })
    end
    local ok,s=pcall(skin,tex)
    if ok and status.Name=="Success" then
        im:Destroy()
        table.remove(self.images)
    else
        s=skin(Content.fromObject(im))
    end
    s.AlphaMode=Enum.AlphaMode.Transparency
    s.EmissiveStrength=if above then .21 else .36
    s.Name=if above then "Cloud tops" else "Marine layer"
    return s
end
local function section(blob,x0,z0)
    return Orbit.visualMesh("Stratocumulus",function(point,_,quad)
        for _,normal in {Vector3.yAxis,-Vector3.yAxis} do
            local previous={}
            for j=0,STEP do
                local row={}
                for i=0,STEP do
                    local a,b=x0+i,z0+j
                    local level=buffer.readu8(blob,3*NX+97*b+a)
                    local pos=V((a/96-.5)*SIDE,(level-68)*.48,(b/96-.5)*SIDE)*K
                    row[i]=point(pos,normal,a/96,b/96)
                    if j>0 and i>0 then quad(previous[i-1],previous[i],row[i],row[i-1]) end
                end
                previous=row
            end
        end
    end)
end
-- The horizon needs its own scattered light when inside the layer. Ordinary
-- fog dims distant objects but leaves the blue sky unaffected. Keep this
-- surface well behind a tracking camera's subject and ahead of the horizon.
local function interior(under)
    local sky=Orbit.visualMesh("Suspended mist",function(point,_,quad)
        local previous={}
        for j=0,20 do
            local row={}
            local phi=(j/20-.5)*3.14155
            for i=0,40 do
                local theta=i/40*math.pi*2
                local n=V(math.cos(phi)*math.sin(theta),math.sin(phi),math.cos(phi)*math.cos(theta))
                row[i]=point(n*993,-n,.5+n.X*.224+n.Z*.09,.5+n.Y*.203-n.Z*.14)
                if j>0 and i>0 then quad(previous[i-1],previous[i],row[i],row[i-1]) end
            end
            previous=row
        end
    end)
    local skin=under:Clone()
    skin.EmissiveStrength=.39
    skin.AlphaMode=Enum.AlphaMode.Overlay
    skin.Parent=sky
    sky.Transparency=1
    return sky
end
local function field(self,orbit,progress)
    local blob=Portable.unpackBlob(rs.CloudField)
    assert(buffer.len(blob)==3*NX+97*97,"Weather packet size")
    local under=material(self,blob,false,orbit.mask)
    local above=material(self,blob,true,orbit.mask)
    local world=self.bank
    world.WorldPivot=C()
    for j=0,5 do
        for i=0,5 do
            local low,centre=section(blob,i*STEP,j*STEP)
            local high=low:Clone()
            high.Name="Sunlit tops"
            low.Name="Shaded bases"
            low.CFrame=C(centre+V(0,(BASE+24)*K,0))
            high.CFrame=C(centre+V(0,(TOP-24)*K,0))
            under:Clone().Parent=low
            above:Clone().Parent=high
            high.Transparency=1
            low.Parent=world
            high.Parent=world
            table.insert(self.low,low)
            table.insert(self.high,high)
            progress((j*6+i+1)/36)
        end
    end
    self.mist=interior(under)
    self.mist.Parent=workspace
    under:Destroy() above:Destroy()
    world:PivotTo(C(0,0,-80*K))
    world.Parent=workspace
end

local function collect(model)
    local s={hull={},jets={},value=0}
    for _,x in model:GetDescendants() do
        if x:IsA("BasePart") and x.Transparency<1 then
            table.insert(s.hull,x)
        elseif x:IsA("Beam") or x:IsA("ParticleEmitter") or x:IsA("Trail") then
            table.insert(s.jets,x)
        end
    end
    return s
end
local function cover(s,v,centre,sign)
    local crossing=centre and v>0 and v<1
    if v==s.value and not crossing then return end
    s.value=v
    if crossing then
        -- From the pad the nose enters the cloud before the engines. Fade
        -- by each piece's height during the crossing, reversing the order
        -- when seen from above. Both endpoints still restore every part.
        local slope=sign*4*v*(1-v)/91
        for _,p in s.hull do
            p.LocalTransparencyModifier=math.clamp(v+slope*(p.Position.Y/K-centre),0,1)
        end
    else
        for _,p in s.hull do p.LocalTransparencyModifier=v end
    end
    -- Bright, additive exhaust would otherwise shine through the deck
    -- long after the steel hull was lost in the haze.
    for _,p in s.jets do p.LocalTransparencyModifier=1-(1-v)^3 end
end
function D.new(models,fx,orbit,marker,progress)
    local self=setmetatable({models=models,bank=Instance.new("Model"),images={},low={},high={},
        rows={B=collect(models.B),S=collect(models.S)},test=marker,orbit=orbit},D)
    self.bank.Name="Boca Chica clouds"
    for _,e in fx.landing do table.insert(self.rows[e.k].hull,e.sheet) end
    local ok,err=pcall(field,self,orbit,progress)
    self.visible=ok
    if not ok then
        warn("F16 weather detail",err)
        self.bank:Destroy()
        for _,x in self.images do x:Destroy() end
        -- A missed texture allocation must never interrupt the replay.
        local clouds=workspace.Terrain:FindFirstChildOfClass("Clouds")
        if clouds then clouds.Cover=.77 clouds.Density=.65 end
    end
    if marker then
        marker:SetAttribute("CloudSections",if ok then #self.low else 0)
        marker:SetAttribute("CloudBase",BASE)
        marker:SetAttribute("CloudTop",TOP)
    end
    return self
end
-- Release the weather masks before the orbital payload door is animated.
function D:clear()
    for k,s in self.rows do
        cover(s,0)
        if self.test then self.test:SetAttribute("CloudMask"..k,0) end
    end
end
function D:before(st)
    if F.recovery and R.hidden("S",st.t) and self.rows.S.value~=0 then
        cover(self.rows.S,0)
        if self.test then self.test:SetAttribute("CloudMaskS",0) end
    end
end
local function optical(eye,y)
    local lo,hi=math.min(eye,y),math.max(eye,y)
    -- Partial penetration fades smoothly over depth. Close tracking cameras
    -- share the vehicle's air and keep their subject through the crossing.
    local thickness=math.min(hi,TOP)-math.max(lo,BASE)
    return E(thickness,0,91)*E(hi-lo,145,330)
end
local function opacity(list,a)
    for _,p in list do p.Transparency=a end
end
-- Apply once, after the final camera (including Explore, free cam and the
-- tether) has moved. The first 300 m stay clear. Beyond that the coastline
-- blends into the horizon over 2.1 km. Ease back to the high air above it.
local function distanceFog(self,eye,night,mist)
    local lift=E(eye*K,1320,3620)
    if self.lift==lift and self.fogNight==night and self.fogMist==mist then return end
    self.lift,self.fogNight,self.fogMist=lift,night,mist
    local start=300*K+(1750-300*K)*lift
    local finish=2400*K+(21200-2400*K)*lift
    local day=RGB(169,213,229):Lerp(RGB(184,227,244),lift)
    local dark=RGB(34,36,55):Lerp(RGB(26,53,86),lift)
    local color=day:Lerp(dark,night)
    if mist>0 then
        start+=(152-start)*mist
        finish=1/((1-mist)/finish+mist/2490)
        color=color:Lerp(RGB(198,212,226):Lerp(RGB(49,63,84),night),mist)
    end
    light.FogStart,light.FogEnd,light.FogColor=start,finish,color
end
function D:draw(cam,st,rider,night)
    local eye=cam.CFrame.Position.Y/K
    local t=st.t
    local space=st.inOrbit
    for k,s in self.rows do
        local off=space or not self.models[k].Parent or F.recovery and R.hidden(k,t)
        local v,centre=0,nil
        if not off then
            local root=self.models[k]:GetPivot()
            centre=root.Position.Y/K+root.UpVector.Y*(if k=="B" then 36.15 else 26.05)
            v=optical(eye,centre)
        end
        if v~=s.value or v>0 and v<1 then
            cover(s,v,centre,if centre and centre>eye then 1 else -1)
            if self.test then self.test:SetAttribute("CloudMask"..k,v) end
        end
    end
    local ride=rider and rider.ride
    if ride~=self.ride then
        self.ride=ride self.attached=nil
        if ride and ride.display then
            self.attached=collect(ride.display)
            if ride.web then table.insert(self.attached.jets,ride.web) end
        end
    end
    if self.attached then cover(self.attached,self.rows[ride.kind].value) end

    local mist=if space then 0 else E(eye,BASE-119,BASE+49)*(1-E(eye,TOP-43,TOP+134))
    if space then
        -- Orbit owns the lighting until the first frame back on Earth.
        self.lift=nil
    else
        distanceFog(self,eye,night,mist)
    end
    if self.test then self.test:SetAttribute("CloudMist",mist) end
    if not self.visible then return end
    if mist>0 or self.mist.Transparency<1 then
        -- Keep the lens inside the 993-stud shell, but sort the translucent
        -- mesh behind the vehicle and its additive engine beams.
        self.mist.CFrame=C(cam.CFrame.Position+cam.CFrame.LookVector*925)*CFrame.Angles(.16*t,.083*t,0)
        self.mist.Transparency=1-mist*.97
        self.mist.Color=Color3.new(1,1,1):Lerp(RGB(55,65,85),night)
    end
    local lo=if space then 1 else E(eye,BASE-202,BASE+18)
    local hi=if space then 1 else 1-E(eye,TOP-17,TOP+207)*(1-E(eye,2680,3960))
    if lo~=self.a then opacity(self.low,lo) self.a=lo end
    if hi~=self.b then opacity(self.high,hi) self.b=hi end
    if lo==1 and hi==1 then return end
    if self.night~=night then
        self.night=night
        local tint=Color3.new(1,1,1):Lerp(RGB(51,70,100),night)
        for _,list in {self.low,self.high} do
            for _,x in list do x.Color=tint end
        end
    end
    local tick=math.floor(t*6)
    if self.tick~=tick then
        self.tick=tick
        self.bank:PivotTo(C((t-111)*.72*K,0,(-80+.12*(t-111))*K))
    end
end
return D
