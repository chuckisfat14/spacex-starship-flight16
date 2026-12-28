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
local cool=RGB(201,221,255)
local white=RGB(247,242,231)
local warm=RGB(255,200,139)
local red=RGB(255,51,33)
local glazing={Loft=RGB(205,154,96),Den=RGB(137,153,177),White=RGB(187,209,234),Office=RGB(155,171,179)}
local reflected={Cold=RGB(171,198,224),Sun=RGB(226,211,187),Sodium=RGB(218,162,102),
    Alu=RGB(79,114,147),Gates=RGB(70,85,107),Louvre=RGB(69,103,129)}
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
                lum(self,q,if side==1 then cool else white,4.3,14.5,nil,V(.63,.175,.425))
            end
        end
        for _,h in {19.8,80.25,139.99} do
            lum(self,V(k*3.46,h,6.71),cool,7.6,17.1,V(-k*.17,-.56,1),V(1.14,.36,.14),112)
        end
        for _,j in {-1,1} do
            local q=V(8.75*k,4.91,33.5+8*j)
            lum(self,q,white,6.28,17.1,V(-k*.65,-.85,-.65*j),V(.665,.287,.157))
            bounce(self,V(k*6.05,9.8,33.5+4*j),cool,4.92,15.95)
        end
        -- The angle of the working apron is inherited from the trench.
        for _,localX in {-40,-23,20,40} do
            local q=V(0,1.404,33.5)+A(0,-math.rad(33),0):VectorToWorldSpace(V(localX,0,-16*k))
            lum(self,q,if localX<0 then warm else white,4.4,14.2,V(0,-.161,k),V(.49,.197,.154))
        end
        for _,h in {13,32,52,68} do
            bounce(self,V(5.7*k,h,37.65),cool,2.75,14.8)
        end
    end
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
function Night.new(progress)
    local src=rs:WaitForChild("AfterDark")
    local glazingModel=Portable.model('Glazing','Starbase after dark',Vector3.zero,progress,2,src)
    local data=game:GetService('HttpService'):JSONDecode(src.Positions.Value)
    local self=setmetatable({root=glazingModel,windows={},beacons={},sources={},active={},dynamic={},last=-10},Night)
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
            if bay and yard then
                local sign=if i%2==0 then -1 else 1
                bounce(self,pos+Y*2.62+X*(.67*sign),cool,1.91,11.9)
            end
        end
    end
    for _,q in data.beacons do beacon(self,V(q[1],q[2]+.2,q[3])) end
    local towerFirst=#self.sources+1
    towerLights(self)
    for _,k in {-1,1} do
        local q=lum(self,V(0,0,0),cool,4.74,17.1,nil,V(.532,.19,.23))
        q.mast=true
        table.insert(self.dynamic,{trolley=k,entry=q})
        for i=0,4 do
            local q1=bounce(self,V(0,0,0),if k==1 then cool else white,2.7,15.63)
            table.insert(self.dynamic,{side=k,height=7+14*i,entry=q1})
        end
    end
    local optical=Instance.new("BloomEffect")
    optical.Name="Lens scatter" optical.Size=20 optical.Threshold=1.6
    optical.Intensity=.05 optical.Enabled=false optical.Parent=light
    self.bloom=optical
    for i=towerFirst,#self.sources do
        local e=self.sources[i]
        e.mast=e.mast or (e[1].Y>30 and (e[1]*V(1,0,1)).Magnitude<41)
        e.idle=e[4].Transparency
    end
    return self
end
function Night:draw(t,n,cam,rig,off,contact)
    if n<.024 or off then
        if self.root.Parent then self.root.Parent=nil self.bloom.Enabled=false end
        self.last=-10
        return
    end
    if not self.root.Parent then self.root.Parent=workspace self.bloom.Enabled=true end
    local b=rig.models.B
    local exists=b.Parent~=nil and b:GetPivot().Position.Y<535
    for _,v in self.dynamic do
        local p
        if v.trolley then
            p=V(v.trolley*6.02,rig.tower.state.height-4.76,8.57)*K
        elseif exists then
            p=b:GetPivot():PointToWorldSpace(V(v.side*7,v.height,5.5)*K)
        else p=V(0,-18000,0) end
        v.entry[1]=p v.entry[4].Position=p
    end
    local blink=(t*.736)%1>.78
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
    for _,e in self.sources do
        if e.mast then
            if contact and (contact.collapse or (e[1]-contact.point).Magnitude<47) then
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
            e.gain=1-.83*far*far*(3-2*far)
            table.insert(list,e)
        end
    end
    table.sort(list,function(a,b) return a.d<b.d end)
    local previous=self.active
    local selected={}
    for i=1,math.min(104,#list) do
        local e=list[i]
        e[2].Brightness=e[3]*n*.22*e.gain e[2].Enabled=true
        selected[e]=true
        previous[e]=nil
    end
    for e in previous do e[2].Enabled=false end
    self.active=selected
    self.bloom.Intensity=n*.05
    if self.dim~=n then
        for _,part in self.windows do part.Transparency=.05+.95*(1-n) end
        for _,part in self.spill do part.Transparency=1-n*(if part.Name:sub(1,1)=="F" then .61 else .424) end
        self.dim=n
    end
end
return Night
