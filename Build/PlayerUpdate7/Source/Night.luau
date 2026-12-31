--!optimize 2
-- Luminaire positions and glowing window faces are read from the existing
-- Starbase mesh set. Only near-field lights participate in per-pixel shading.
local rs=script.Parent
local R=require(rs.Recovery)
local Portable=require(rs.Portable)
local light=game:GetService('Lighting')
local V,C,A,RGB=Vector3.new,CFrame.new,CFrame.Angles,Color3.fromRGB
local X,Y,Z=Vector3.xAxis,Vector3.yAxis,Vector3.zAxis
local K=3.5
local cool=RGB(184,219,255)
local white=RGB(247,242,231)
local warm=RGB(255,178,89)
local red=RGB(255,51,33)
local glazing={Loft=RGB(255,187,113),Den=RGB(172,201,234),White=RGB(235,248,255),Office=RGB(211,226,231)}
local reflected={Cold=RGB(207,228,255),Sun=RGB(250,230,201),Sodium=RGB(255,184,102),
    Alu=RGB(146,185,220),Gates=RGB(150,163,186),Louvre=RGB(140,181,224)}
local Night={}
Night.__index=Night
local function body(root,pos,size,c)
    local p=Instance.new("Part")
    p.Anchored=true p.CanQuery=false p.CanCollide=false p.CanTouch=false p.CastShadow=false
    p.Size=size*K p.CFrame=C(pos*K) p.Material=Enum.Material.Neon p.Color=c
    p.Name="Work light" p.Parent=root
    return p
end
local function lum(self,point,color,gain,reach,direction,size,cone)
    local shape=body(self.root,point,size or V(.41,.148,.29),color)
    local src=Instance.new(if direction then "SpotLight" else "PointLight")
    if direction then
        shape.CFrame=CFrame.lookAt(point*K,(point+direction)*K,if math.abs(direction.Unit.Y)>.99 then Z else Y)
        src.Angle=cone or 104
    end
    src.Color=color src.Brightness=gain src.Range=math.min(60,reach*K)
    src.Enabled=false src.Shadows=false src.Parent=shape
    local entry={point*K,src,gain,shape}
    table.insert(self.sources,entry)
    return entry
end
local function bounce(self,q,color,power,range)
    local src=lum(self,q,color,power,range)
    src[4].Name="Reflected light"
    src[4].Transparency=1
    return src
end
local function beacon(self,p)
    local q=body(self.root,p,V(.272,.192,.272),red)
    q.Name="Obstruction light"
    table.insert(self.beacons,q)
end
local function towerLights(self)
    -- Pad 2. The tower crown, access floors, moving trolley, service deck and
    -- engine mount are independent pools in the night transfer footage.
    for _,k in {-1,1} do
        beacon(self,V(k*8.71,145.98,0))
        for _,h in {15.25,37.1,58.86,80.42,102.8,124.51,140.65} do
            for _,side in {1,-1} do
                local q=V(k*4.26,h,side*4.43)
                lum(self,q,if side==1 then cool else white,6.5,16.6,nil,V(.63,.175,.425))
            end
        end
        for _,h in {19.8,46.6,80.25,105.35,139.99} do
            lum(self,V(k*3.46,h,6.71),cool,9.25,17.1,V(-k*.17,-.56,1),V(1.14,.36,.14),112)
        end
        for _,j in {-1,1} do
            local q=V(8.75*k,4.91,33.5+8*j)
            lum(self,q,white,6.28,17.1,V(-k*.65,-.85,-.65*j),V(.665,.287,.157)).near=.67
            bounce(self,V(k*6.05,9.8,33.5+4*j),cool,4.92,15.95).near=.35
        end
        -- The angle of the working apron is inherited from the trench.
        for _,localX in {-40,-23,20,40} do
            local q=V(0,1.404,33.5)+A(0,-math.rad(33),0):VectorToWorldSpace(V(localX,0,-16*k))
            lum(self,q,if localX<0 then warm else white,4.4,14.2,V(0,-.161,k),V(.49,.197,.154))
        end
        for _,h in {13,32,52,68} do
            bounce(self,V(5.7*k,h,37.65),cool,1.93,14.8).near=.27
        end
    end
    -- The walk-up gantry uses studio studs. Lights share its landing
    -- heights and are hidden when it is retracted for launch.
    local function stepLight(x,y,z,tint)
        local q=lum(self,V(x,y,z)/K,tint,3.57,7.5,nil,V(.24,.12,.35))
        q.gantry=true
        q.mast=true
    end
    for i=0,12 do
        stepLight(51.8,38.32+i*20.65,23.79,if i==0 or i==12 then warm else white)
    end
    for _,z in {39,77,112,138} do
        stepLight(43.36,38.2,z,cool)
        if z<135 then stepLight(51.8,286,z,white) end
    end
    stepLight(-5.24,38.2,145,warm)
    stepLight(15,286,139,white)
    -- Adjustable loading floods stay outside the ring and wheel tracks.
    for i,q in {V(13.63,2.41,23.22),V(31.67,3.64,7.73),V(11.17,3.55,4.8),V(26.89,3.4,24.98)} do
        local d=R.track(0)+Y*7.8-q
        local housing=body(self.root,V(q.X,q.Y*.5,q.Z),V(.133,q.Y,.133),RGB(82,85,87))
        housing.Material=Enum.Material.Metal
        lum(self,q,cool,11.5,17.14,d,V(.66,.286,.185),92)
        bounce(self,q-Y*.82,white,2.18,12.34)
    end
    -- A small number of marker lights at the ramp corners, no motorway
    -- lighting through the intervening flats.
    for i=26,115,18 do
        local q,yaw=R.track(i)
        for _,k in {-1,1} do
            local w=q+A(0,yaw,0).XVector*(5.89*k)+Y*.18
            lum(self,w,warm,1.28,4.79,nil,V(.181,.125,.22))
        end
    end
    -- Surrounding work floors, cab levels and launch support areas.
    for _,q in {
        V(70,-6,-170),V(58,-8,-151),V(87,-9,-142),
        V(-3117,-9,1549),V(-3128,-8.5,1553),V(-3133,-8.5,1557),
        V(-3094,-9,1555),V(-2596,-6,907),V(-2605,-5,902),
        V(-2244,-8,510),V(-2247,-9,523),V(-2230,-9,514),
        V(-2314,-8,436),V(-2298,-9,426),V(-2312,-9,418),V(-2321,-7,413),
        V(-3220,-7,1248),V(-3229,-5,1240),V(-3217,-4,1251),
        V(-3036,-7,1144),V(-3015,-6,1159),V(-3000,-7,1169),V(-2996,-6,1153)
    } do
        bounce(self,q,if q.Z>300 and q.Z<625 then warm else white,5.1,17.06)
    end
end
-- The light masks follow the original architectural faces and door tracks.
-- Use a small emissive surface atlas for the distant view. Reserve real
-- lights for the player's immediate surroundings.
local wash={
    Fabric={RGB(204,221,242),.97},Rim={RGB(169,199,240),.88},
    Dim={RGB(113,151,188),.69},High={RGB(182,216,255),.98},
    Washed={RGB(153,182,222),.76},Office={RGB(191,218,242),.87},
    Desk={RGB(255,194,121),.90},Snow={RGB(252,249,240),.94},
    Work={RGB(184,212,249),.93},Warehouse={RGB(214,211,196),.82},
    Blue={RGB(171,200,237),.31},Warm={RGB(255,178,94),.39},Pearl={RGB(248,234,208),.31},
    Apron={RGB(205,218,250),.25},Amber={RGB(255,182,110),.26}
}
local watts={Office=2.08,Snow=2.48,Desk=1.81,Dim=.71,Fabric=.99,Washed=1.37,
    Rim=1.27,High=1.35,Warehouse=1.08,Work=1.26,Blue=.96,Pearl=1.15,Warm=1.12,
    Apron=.96,Amber=1.03}
local function texture(source,key)
    local im=Portable.image(key,source)
    local ok,map=game:GetService("AssetService"):CreateDataModelContentAsync(Content.fromObject(im))
    im:Destroy()
    assert(ok.Name=="Success",tostring(ok))
    return map
end
local function bake(self,source,progress)
    local ext=source:WaitForChild("Exterior")
    local model=Portable.model("Illumination","Wall and apron lighting",Vector3.zero,progress,2,ext)
    self.optics=texture(ext,"Lens")
    local api=game:GetService("AssetService")
    local made,base=pcall(function()
        local image=Portable.image("FacadeLight",ext)
        self.facade=image
        local mask=api:CreateEditableImage({Size=Vector2.new(8,8)})
        self.mask=mask
        mask:DrawRectangle(Vector2.zero,mask.Size,Color3.new(1,1,1),0,Enum.ImageCombineType.Overwrite)
        local skin=api:CreateSurfaceAppearanceAsync({ColorMap=Content.fromObject(image),EmissiveMask=Content.fromObject(mask)})
        skin.AlphaMode=Enum.AlphaMode.Transparency
        return skin
    end)
    if not made then
        if self.facade then self.facade:Destroy() end
        if self.mask then self.mask:Destroy() end
        base=texture(ext,"FacadeLight")
    end
    self.panels={}
    local walls=model.Surfaces
    for _,p in walls:GetChildren() do
        local kind=p.Name:match("_(%a+)$")
        local spec=assert(wash[kind],kind)
        p.Material=Enum.Material.Neon
        p.CastShadow=false
        if made then
            local skin=base:Clone()
            skin.Name="Exterior light"
            skin.Color=spec[1]
            skin.EmissiveTint=spec[1]
            skin.EmissiveStrength=watts[kind]
            skin.Parent=p
            p.Color=Color3.new(1,1,1)
        else
            p.Color=spec[1]
            p.TextureContent=base
        end
        p.Transparency=1
        self.panels[p]=spec[2]
    end
    if made then base:Destroy() end
    walls.Parent=self.root
    model:Destroy()
end
-- Depth-tested lens scatter with a fixed pool. The world-space size handles
-- nearby lights while the small pixel floor keeps a far light from sparkling.
local function glow(self,part,d,color,power,span)
    local a=self.halos[part] or table.remove(self.unused)
    if not a then
        local g=Instance.new("BillboardGui")
        g.Name="Fixture scatter"
        g.AlwaysOnTop=false
        g.LightInfluence=0
        g.Brightness=2.8
        g.MaxDistance=7300
        local im=Instance.new("ImageLabel")
        im.BackgroundTransparency=1
        im.Size=UDim2.fromScale(1,1)
        im.ImageContent=self.optics
        im.Parent=g
        a={g,im}
    end
    self.halos[part]=a
    a.frame=self.tick
    local g,im=a[1],a[2]
    local span=math.min(span,.24*d)
    local pixels=if d>300 then 19 else 11
    g.Size=UDim2.new(span,pixels,span,pixels)
    g.StudsOffset=V(0,0,math.min(.91,d*.04))
    im.ImageColor3=color
    im.ImageTransparency=1-math.clamp(power,0,.95)
    if g.Parent~=part then g.Parent=part end
end
local function scatter(self,eye,look,n,blink)
    self.tick+=1
    local visible={}
    for _,e in self.sources do
        if e[4].Transparency>=.98 or e[4].Name=="Reflected light" then continue end
        local rel=e[1]-eye
        local d=rel.Magnitude
        if d<5 or d>7050 or rel:Dot(look)<.31*d then continue end
        e.range=d
        e.priority=d*(if e.mast then .68 else 1)
        table.insert(visible,e)
    end
    table.sort(visible,function(a,b) return a.priority<b.priority end)
    for _,part in self.beacons do
        local rel=part.Position-eye
        local d=rel.Magnitude
        if d<7100 and d>5 and rel:Dot(look)>.28*d and part.Transparency<1 then
            glow(self,part,d,red,(if blink then .98 else .13)*n,26)
        end
    end
    for i=1,math.min(145,#visible) do
        local e=visible[i]
        local d=e.range
        local tint=e[2].Color
        local power=n*math.min(1,e[3]*.155+.21)*(.89-.44*math.clamp((d-1200)/4500,0,1))
        glow(self,e[4],d,tint,power,if e.gantry then 10 elseif e.mast then 35 elseif e[3]>5 then 22 else 14)
    end
    -- Keep an emitter paired with its own image when depth ordering
    -- changes. Reuse only the handful that actually left the view.
    for part,a in self.halos do
        if a.frame~=self.tick then
            a[1].Parent=nil
            self.halos[part]=nil
            table.insert(self.unused,a)
        end
    end
end
function Night.new(progress)
    local src=rs:WaitForChild("AfterDark")
    local glazingModel=Portable.model('Glazing','Starbase after dark',Vector3.zero,function(u) progress(u*.69) end,2,src)
    local data=game:GetService('HttpService'):JSONDecode(src.Positions.Value)
    local self=setmetatable({root=glazingModel,windows={},beacons={},sources={},active={},dynamic={},halos={},unused={},tick=0,last=-10},Night)
    bake(self,src,function(u) progress(.69+.31*u) end)
    for _,p in glazingModel.Windows:GetChildren() do
        p.Color=glazing[p.Name:match("_(%a+)$")]
        p.Material=Enum.Material.Neon p.CastShadow=false
        table.insert(self.windows,p)
    end
    local im=Portable.image("Falloff",src)
    local ok,map=game:GetService("AssetService"):CreateDataModelContentAsync(Content.fromObject(im))
    im:Destroy()
    assert(ok.Name=="Success",tostring(ok))
    self.spill={}
    for _,p in glazingModel.Spill:GetChildren() do
        p.Color=reflected[p.Name:match("_(%a+)$")]
        p.Material=Enum.Material.Neon p.CastShadow=false
        p.TextureContent=map
        table.insert(self.spill,p)
    end
    for i,q in data.lights do
        local pos=V(q[2],q[3],q[4])
        local bulb=q[5]
        if bulb<0 then
            bounce(self,pos,if i%5==0 then warm else cool,1.47,8.5)
        else
            local yard=pos.Y>-5
            local w=if bulb>.45 then 2.86 elseif bulb>.14 then .716 else .54
            local bay=q[1]=="Bays"
            local lamp=lum(self,pos-Y*.095,if i%6==0 then warm elseif bay or i%3==0 then cool else white,
                if yard then 7.6 else 3.3,if yard then 17.13 else 10.58,
                -Y,V(w,.34,.082),if yard then 116 else 106)
            if yard then lamp.near=if bay then .48 else .67 end
            if bay and yard then
                local sign=if i%2==0 then -1 else 1
                bounce(self,pos+Y*2.62+X*(.67*sign),cool,1.91,11.9)
            end
        end
    end
    for _,q in data.beacons do beacon(self,V(q[1],q[2]+.2,q[3])) end
    local towerFirst=#self.sources+1
    towerLights(self)
    -- Moving work light reflected off the steel stack. These have no
    -- visible bulbs or hover points and leave the pad with the vehicle.
    for _,k in {-1,1} do
        for _,h in {4,15,27,39,46} do
            local q=bounce(self,V(0,0,0),if k==1 then white else cool,7.48,17.13)
            table.insert(self.dynamic,{ship=true,side=k,height=h,entry=q})
        end
        local q=lum(self,V(0,0,0),cool,6.34,17.1,nil,V(.532,.19,.23))
        q.mast=true
        table.insert(self.dynamic,{trolley=k,entry=q})
        -- Bind to the actual moving arm pieces, including transport poses.
        for i,z in {-34,1.6,39} do
            local a=lum(self,V(0,0,0),if i==3 then white else cool,4.27,11.2,nil,V(.32,.137,.21))
            a.mast=true
            table.insert(self.dynamic,{arm=if k<0 then "MZ2_L0_ArmL" else "MZ2_L0_ArmR",
                offset=V(k*3.74,25.9,z),entry=a})
        end
        for i=0,4 do
            local q1=bounce(self,V(0,0,0),if k==1 then cool else white,2.97,16.91)
            q1.near=.26
            table.insert(self.dynamic,{side=k,height=7+14*i,entry=q1})
        end
    end
    local optical=Instance.new("BloomEffect")
    optical.Name="Lens scatter" optical.Size=29 optical.Threshold=.73
    optical.Intensity=.27 optical.Enabled=false optical.Parent=light
    self.bloom=optical
    if not light:FindFirstChildOfClass("Sky") then
        self.sky=Instance.new("Sky")
        self.sky.Name="Coastal sky"
        self.sky.MoonAngularSize=2.4
        self.sky.StarCount=950
    end
    for i=towerFirst,#self.sources do
        local e=self.sources[i]
        e.mast=e.mast or (e[1].Y>30 and (e[1]*V(1,0,1)).Magnitude<41)
        e.idle=e[4].Transparency
    end
    return self
end
function Night:draw(t,n,cam,rig,off,contact)
    if n<.024 or off then
        if self.root.Parent then
            self.root.Parent=nil self.bloom.Enabled=false
            if self.sky then self.sky.Parent=nil end
        end
        self.last=-10
        return
    end
    if not self.root.Parent then
        self.root.Parent=workspace self.bloom.Enabled=true
        if self.sky then self.sky.Parent=light end
    end
    local b=rig.models.B
    local exists=b.Parent~=nil and b:GetPivot().Position.Y<535
    local ship=rig.models.S
    local nearShip=ship.Parent and ship:GetPivot().Position.Y<510
    for _,v in self.dynamic do
        local p
        if v.arm then
            v.part=v.part or rig.models.T:FindFirstChild(v.arm,true)
            local ok=v.part and v.part:IsDescendantOf(workspace) and v.part.Transparency<.99
            p=if ok then v.part.CFrame:PointToWorldSpace(v.offset) else V(0,-18000,0)
        elseif v.trolley then
            p=V(v.trolley*6.02,rig.tower.state.height-4.76,8.57)*K
        elseif v.ship then
            p=if nearShip then ship:GetPivot():PointToWorldSpace(V(v.side*5.46,v.height,6.12)*K) else V(0,-18000,0)
        elseif exists then
            p=b:GetPivot():PointToWorldSpace(V(v.side*7,v.height,5.5)*K)
        else p=V(0,-18000,0) end
        v.entry[1]=p v.entry[4].Position=p
    end
    local blink=(os.clock()*.736)%1>.79
    if self.blink~=blink or self.contact~=contact then
        self.blink=blink
        for _,p in self.beacons do
            p.Transparency=if contact and contact.collapse and (p.Position*V(1,0,1)).Magnitude<41 then 1 elseif blink then 0 else .79
        end
    end
    local eye=cam.CFrame.Position
    local now=os.clock()
    if self.contact==contact and now-self.last<.107 and (eye-self.eye).Magnitude<56 and math.abs(n-self.n)<.075 then return end
    self.contact=contact
    self.last=now self.eye=eye self.n=n
    local list={}
    local look=cam.CFrame.LookVector
    local gantry=workspace:FindFirstChild("Temporary boarding gantry")
    for _,e in self.sources do
        if e.mast then
            if (e.gantry and not gantry) or (contact and (contact.collapse or (e[1]-contact.point).Magnitude<47)) then
                e[4].Transparency=1
                continue
            end
            e[4].Transparency=e.idle
        end
        local u=e[1]-eye
        local d=u.Magnitude
        if d<1750 and (d<117 or u:Dot(look)>.34*d) then
            e.d=d-u:Dot(look)*.34
            -- Distant voxel lighting integrates several nearby emitters
            -- into a single cell. Ease out the overlapping floodlights.
            local far=math.clamp((d-320)/310,0,1)
            local fade=far*far*(3-2*far)
            -- Close steel panels resolve each pool separately. Reduce
            -- punctual glare here without dimming the distant silhouette.
            local near=e.near or 1
            e.gain=near+(.47-near)*fade
            table.insert(list,e)
        end
    end
    table.sort(list,function(a,b) return a.d<b.d end)
    local previous=self.active
    local selected={}
    for i=1,math.min(104,#list) do
        local e=list[i]
        e[2].Brightness=e[3]*n*.58*e.gain e[2].Enabled=true
        selected[e]=true
        previous[e]=nil
    end
    for e in previous do e[2].Enabled=false end
    self.active=selected
    scatter(self,eye,look,n,blink)
    self.bloom.Intensity=n*.27
    if self.dim~=n then
        for part,amount in self.panels do part.Transparency=1-n*amount end
        for _,part in self.windows do part.Transparency=1-.973*n end
        for _,part in self.spill do part.Transparency=1-n*(if part.Name:sub(1,1)=="F" then .85 else .66) end
        self.dim=n
    end
end
return Night
