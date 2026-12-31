-- Near-field landscape. The mapped world remains in place at long range.
-- Surface patches are cut to the same shore triangles and street plans as
-- the two original environment LODs. The player and impact proxies are unchanged.
local asset=game:GetService("AssetService")
local http=game:GetService("HttpService")
local Portable=require(script.Parent.Portable)
local data=script.Parent.MissionDetails.GroundPackets
local G={}
G.__index=G
local V,C,RGB=Vector3.new,CFrame.new,Color3.fromRGB
local floor,abs,clamp=math.floor,math.abs,math.clamp
local metres=3.5
local launch=V(0,0,117.25)
local function distance(p,lot)
    return (p-p:Max(lot.lo):Min(lot.hi)).Magnitude
end
local palette={RGB(191,171,134),RGB(181,176,96),RGB(114,138,69),RGB(160,186,90),RGB(170,140,113)}
local function immutable(n)
    local obj=Portable.image(n,data)
    local saved,ok,res=pcall(asset.CreateDataModelContentAsync,asset,Content.fromObject(obj))
    obj:Destroy()
    if not saved then error(ok) end
    assert(ok.Name=="Success",tostring(ok))
    return res
end
local function finish(self,key)
    local stored=self.skins[key]
    if stored then return stored end
    while self.making[key] do task.wait() end
    if self.skins[key] then return self.skins[key] end
    self.making[key]=true
    local ok,skin=pcall(function()
        local tex=immutable(key.."_BaseColor")
        if self.mixed~=false then
            local params={ColorMap=tex,NormalMap=immutable(key.."_Normal"),RoughnessMap=immutable(key.."_Roughness")}
            local accepts,surface=pcall(function() return asset:CreateSurfaceAppearanceAsync(params) end)
            self.mixed=accepts
            if accepts then surface.Name=key return {surface=surface} end
        end
        return {tex=tex}
    end)
    self.making[key]=nil
    if not ok then error(skin) end
    self.ground:SetAttribute("MixedContent",self.mixed)
    self.skins[key]=skin
    return skin
end
local function materialize(self,b)
    local surface=finish(self,b.material)
    if not b.active then return end
    local wild=b.material=="Prairie" or b.material=="Scrubland" or b.material=="Lawn"
    local natural=wild or b.material=="Dune" or b.material=="Fill"
    local function mottling(p)
        local q=(p+b.center)/metres
        local broad=math.noise(q.X*.019,q.Z*.021,2.31)
        local fine=math.noise(q.X*.074,q.Z*.062,5.77)
        local k=clamp(math.floor(6.5+8*broad+6*fine),0,14)
        local tint=k*(if wild then 4 elseif natural then 2 else .88)
        return k,RGB(255-tint,255-tint*(if wild then .75 else 1),255-tint*.94)
    end
    local part=Portable.patch(data[b.key],mottling)
    if not b.active then part:Destroy() return end
    part.Anchored=true part.CanCollide=false part.CanTouch=false part.CanQuery=false
    part.Name=b.key part.Size=b.size part.CFrame=C(b.center) part.CastShadow=false
    part.Color=Color3.new(1,1,1)
    if surface.surface then surface.surface:Clone().Parent=part
    else part.TextureContent=surface.tex end
    b.part=part
    part.Transparency=b.fade
    part.Parent=self.ground
end
local function grow(self)
    -- EditableMesh reserves its full capacity even for a single triangle.
    -- Serialize creation with map baking on clients with a tight memory cap.
    while self.jobs<1 and #self.queue>0 do
        local slot=table.remove(self.queue)
        if not slot.active or slot.pending or slot.part then continue end
        slot.pending=true
        self.jobs+=1
        task.spawn(function()
            local ok,issue=pcall(materialize,self,slot)
            if not ok then
                -- A temporary budget or decode error used to retire a lot
                -- permanently. Back off each failed lot independently,
                -- including while the camera is completely still.
                if not slot.failures then
                    self.missing+=1
                    self.ground:SetAttribute("Problem",tostring(issue))
                    warn("F16 close ground",slot.key,issue)
                end
                slot.failures=math.min((slot.failures or 0)+1,6)
                slot.retry=os.clock()+.25*2^(slot.failures-1)
                self.checkAt=math.min(self.checkAt,slot.retry)
            elseif slot.failures and slot.part then
                slot.failures,slot.retry=nil,nil
                self.missing-=1
                if self.missing==0 then self.ground:SetAttribute("Problem",nil) end
            end
            self.jobs-=1 slot.pending=false
            grow(self)
        end)
    end
end
local function clear(self)
    for _,tile in self.cover do
        tile.part.Parent=nil
        table.insert(self.cache[tile.style],tile)
    end
    table.clear(self.cover)
end
local function sprouts(self,pos)
    local x0,z0=pos.X/3.5,pos.Z/3.5
    local pitch=500/160
    local radius=if self.portable then 6 else 9
    local cx,cz=floor((x0+11000)/pitch),floor((z0+5000)/pitch)
    if pos.Y>4 or pos.Y< -100 then
        if next(self.cover) then clear(self) end
        return
    end
    self.iter+=1
    for i=cx-radius,cx+radius do
        for j=cz-radius,cz+radius do
            local id=i*8192+j
            local dx,dz=i+.5-(x0+11000)/pitch,j+.5-(z0+5000)/pitch
            local r=dx*dx+dz*dz
            if r>radius*radius then continue end
            local exist=self.cover[id]
            if exist then
                exist.part.Transparency=clamp((r/(radius*radius)-.54)*2.2,0,1)
                exist.seen=self.iter
                continue
            end
            local ix,iz=floor(i/160),floor(j/160)
            local k=ix*100+iz
            local blob=self.masks[k]
            if blob==nil then
                local src=data:FindFirstChild(string.format("G%02d%02d",ix,iz))
                blob=if src then Portable.unpackBlob(src) else false
                self.masks[k]=blob
            end
            if not blob then continue end
            local index=(i%160)+160*(j%160)
            local mat=buffer.readu8(blob,index)
            if mat<1 or mat>5 then continue end
            local sample=Random.new(id*319+742)
            local stone=mat==1 or mat==5 and sample:NextNumber()<.92
            local chance=if stone then .26 elseif mat==4 then .65 elseif mat==3 then .99 else .82
            if sample:NextNumber()>chance then continue end
            local name=if stone then "Shale"..sample:NextInteger(0,1) else "Reeds"..sample:NextInteger(0,2)
            local bucket=self.cache[name]
            local def=self.templates[name]
            local entry=table.remove(bucket) or {style=name,part=def:Clone()}
            local q=entry.part
            local scale=sample:NextNumber(.73,1.23)
            local y=if mat==4 then .62 elseif mat==3 then 1.58 elseif stone then .86 else 1.16
            local x,z=(i+sample:NextNumber(.21,.79))*pitch-11000,(j+sample:NextNumber(.21,.79))*pitch-5000
            local h=-13.046+.01*buffer.readi16(blob,25600+2*index)
            local a=if mat==4 then .022 elseif mat==5 then .009 else .007
            local cover=if stone then 1 else clamp(.95+.82*math.noise(x*.074,z*.074,23.45),.48,1.45)
            local s=V(scale*1.23*math.sqrt(cover),y*scale*cover,scale*1.19*math.sqrt(cover))
            q.Size=def.Size*s
            q.CFrame=C(V(x,h+a,z)*metres)*CFrame.Angles(0,6.28318*sample:NextNumber(),0)*C(def.Position*s)
            q.Color=palette[mat]:Lerp(RGB(220,196,129),sample:NextNumber(.02,.38))
            q.Transparency=clamp((r/(radius*radius)-.54)*2.2,0,1)
            q.Parent=self.grass
            entry.seen=self.iter
            self.cover[id]=entry
        end
    end
    for key,item in self.cover do
        if item.seen~=self.iter then
            item.part.Parent=nil
            table.insert(self.cache[item.style],item)
            self.cover[key]=nil
        end
    end
end
function G.new(portable)
    local self=setmetatable({
        portable=portable,slots={},jobs=0,queue={},masks={},skins={},making={},cover={},iter=0,
        checkAt=0,missing=0,
        cache={},templates={},elapsed=0,ground=Instance.new("Folder"),grass=Instance.new("Folder")},G)
    self.ground.Name="Starbase ground detail" self.grass.Name="Dune grass and stone"
    self.ground.Parent=workspace self.grass.Parent=self.ground
    local seed=Portable.model("GroundSeeds","Coastal seed library",Vector3.zero,function() end,1,data)
    local tex,stone=immutable("Tips"),immutable("Stone")
    for _,part in seed:GetDescendants() do
        if part:IsA("MeshPart") then
            self.templates[part.Name]=part self.cache[part.Name]={}
            part.TextureContent=if string.sub(part.Name,1,5)=="Shale" then stone else tex
            part.CastShadow=false
        end
    end
    self.seed=seed
    for _,v in http:JSONDecode(data.Lots.Value) do
        local point,size=V(v[3],v[4],v[5]),V(v[6],v[7],v[8])
        local slot={key=v[1],material=v[2],center=point,size=size,lo=point-size*.5,hi=point+size*.5}
        -- Retain the twenty lots covering the pad. These include the two
        -- apron halves that used to leave Workspace during every climb.
        slot.resident=distance(launch,slot)<250
        table.insert(self.slots,slot)
    end
    self.ground:SetAttribute("Lots",#self.slots)
    return self
end
function G:step(cam,dt)
    local eye=cam.CFrame.Position
    local clock=os.clock()
    self.elapsed+=dt
    local high=eye.Y>900 or eye.Y< -370
    if self.last and clock<self.checkAt then
        if high and self.high then return end
        local moved=(eye-self.last).Magnitude
        if high==self.high and (moved<6 or (self.elapsed<.148 and moved<210)) then return end
    end
    self.last=eye self.elapsed=0
    self.checkAt=clock+1.5
    self.high=high
    local near=0
    table.clear(self.queue)
    for _,slot in self.slots do
        local range=if high then math.huge else distance(eye,slot)
        local active=range<(if slot.active then 903 else 821)
        slot.active=active or slot.resident
        if slot.part and slot.part.Parent~=self.ground then
            -- Rebuild orphaned instances from the local packet. Roblox
            -- locks Parent on destroyed parts, so do not reattach them.
            slot.part:Destroy()
            slot.part=nil
        end
        if slot.active then
            if active then near+=1 end
            slot.when=clock slot.distance=range
            slot.fade=clamp((range-426)/339,0,1)
            if slot.part then
                if slot.part.Transparency~=slot.fade then slot.part.Transparency=slot.fade end
                if slot.part.LocalTransparencyModifier~=0 then slot.part.LocalTransparencyModifier=0 end
            elseif not slot.pending then
                if slot.retry and clock<slot.retry then self.checkAt=math.min(self.checkAt,slot.retry)
                else table.insert(self.queue,slot) end
            end
        elseif slot.part then
            if clock-slot.when>21 then slot.part:Destroy() slot.part=nil
            elseif slot.part.Transparency~=1 then slot.part.Transparency=1 end
        end
    end
    table.sort(self.queue,function(a,b) return a.distance>b.distance end)
    grow(self)
    self.ground:SetAttribute("Active",near)
    sprouts(self,eye)
end
return G

