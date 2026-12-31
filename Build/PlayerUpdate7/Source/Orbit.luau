--!optimize 2
-- Flight 16 • Ship 43 in low Earth orbit. All positions here are local to the
-- tracking frame. One painted hull travels between this frame and Starbase.
-- Earth is a moving, textured sphere under a stationary observer. Its along-track
-- map covers every visible ray from the two orbital cameras during this lap.
local A=game:GetService("AssetService")
local E=game:GetService("EncodingService")
local light=game:GetService("Lighting")
local nozzles=require(script.Parent.Nozzles).S
local vectoring=require(script.Parent.Vectoring)
local Payload=require(script.Parent.Payload)
local meshQueue=script.Parent:FindFirstChild("Portable")
local queue=if meshQueue then require(meshQueue) else nil
local B=buffer
local C,V,UV,RGB=CFrame.new,Vector3.new,Vector2.new,Color3.fromRGB
local angle=CFrame.Angles
local rad,sin,cos,pi=math.rad,math.sin,math.cos,math.pi
local TAU=2*pi
local radius=3120
local sectors=16
local window=4
local stripe=512*1024
local zstd=Enum.CompressionAlgorithm.Zstd
local base=C(0,17400,0)
local solar=V(-.13648933,.60606907,.78361403)
local Orbit={}
Orbit.__index=Orbit

local function ease(p,a,b)
    local x=math.clamp((p-a)/(b-a),0,1)
    return x*x*(3-2*x)
end

-- +X along track, +Y away from the planet, +Z starboard. In model coordinates
-- +Y is the nose, +Z is the tiled side and the pivot lies at the aft skirt.
local level=CFrame.fromMatrix(Vector3.zero,-Vector3.zAxis,Vector3.xAxis,-Vector3.yAxis)
-- Smooth angular acceleration, followed by a constant-rate traverse and
-- matched braking. The burn occupies the quiet interval between the turns.
local function slew(v,a,b)
    local x=math.clamp((v-a)/(b-a),0,1)
    local edge=.21
    local q=math.min(x,1-x)
    local u=q/edge
    local integrated=if q<edge then edge*u^3*(1-.5*u) else q-edge*.5
    local s=integrated/(1-edge)
    return if x>.5 then 1-s else s
end
function Orbit.attitude(phase,elapsed)
    local t=phase*TAU
    local coast=1-slew(phase,.589,.837)
    local entry=if elapsed then slew(elapsed,166.28,185.3) else slew(phase,.902,.9965)
    local into=slew(phase,.602,.850)
    local out=if elapsed then slew(elapsed,166.14,185.24) else slew(phase,.901,.9962)
    local yaw=pi*(into-out)
    local pitch=rad(coast*(5.3+2.1*sin(t*2+.3))+entry*40)
    local bank=rad(coast*(4.7+7*sin(t*2+.43))+entry*(-10+17*ease(phase,.951,.99)))
    return angle(0,yaw,0)*angle(0,0,pitch)*angle(bank,0,0)*level
end
function Orbit.thrust(phase)
    return ease(phase,.870,.872)*(1-ease(phase,.892,.895))
end

local function raw(src)
    local code
    if src:IsA("StringValue") then
        code=src.Value
    else
        local a={}
        for _,v in src:GetChildren() do a[tonumber(v.Name)]=v.Value end
        code=table.concat(a)
    end
    return E:DecompressBuffer(E:Base64Decode(B.fromstring(code)),zstd)
end
local function toImage(n,pixels)
    local im=A:CreateEditableImage({Size=UV(n,n)})
    if not im then
        for _=1,15 do
            task.wait(.08)
            im=A:CreateEditableImage({Size=UV(n,n)})
            if im then break end
        end
    end
    assert(im,"Orbital image memory exhausted at "..n.." px")
    im:WritePixelsBuffer(Vector2.zero,im.Size,pixels)
    return im
end
local function prepare(src,n,chunks)
    local data=raw(src)
    assert(B.len(data)==1024+n*n,src.Name)
    local out=B.create(stripe)
    for pixel=0,n*n-1,stripe/4 do
        for j=0,stripe/4-1 do
            B.writeu32(out,j*4,B.readu32(data,4*B.readu8(data,1024+pixel+j)))
        end
        chunks[#chunks+1]=E:CompressBuffer(out,zstd,1)
    end
end
-- Prepare a single adjacent sector in the background, one 512 KiB strip
-- per animation frame. A direct seek completes missing strips synchronously.
local function stage(self,k,prefetch)
    local target=self.staging
    if target.k~=k then target.k,target.done=k,0 end
    local source=self.maps[k]
    local hi=if prefetch then math.min(#source,target.done+1) else #source
    for n=target.done+1,hi do
        local layer=if n<=8 then 1 else 2
        local offset=((n-1)%8)*stripe
        B.copy(target[layer],offset,E:DecompressBuffer(source[n],zstd))
    end
    target.done=hi
    return target
end
local function finish(map,mask,emission,transparent,background)
    -- Some Studio builds require live EditableImage references in every
    -- SurfaceAppearance slot, including the small shared emissions mask.
    local slots={ColorMap=Content.fromObject(map),EmissiveMask=Content.fromObject(mask)}
    if background then
        -- A black conductor has no white dielectric reflection. Reuse the
        -- tiny white mask for both channels so the star field stays black
        -- even directly across the sky from Roblox's directional light.
        slots.RoughnessMap=Content.fromObject(mask)
        slots.MetalnessMap=Content.fromObject(mask)
    end
    local skin=A:CreateSurfaceAppearanceAsync(slots)
    skin.Name="Orbital light"
    skin.EmissiveStrength=emission
    if transparent then skin.AlphaMode=Enum.AlphaMode.Transparency end
    return skin
end
local function inert(p)
    p.Anchored=true
    p.CanCollide=false
    p.CanTouch=false
    p.CanQuery=false
    p.CastShadow=false
end

-- Local geometry is recentered on the bounding-box centre before baking.
-- Every part is visual only. Only one editable mesh is needed per prototype.
local function mesh(name,make)
    local xyz,norm,uv,f={},{},{},{}
    local lo,hi=V(1e8,1e8,1e8),V(-1e8,-1e8,-1e8)
    local function point(p,n,u,v)
        lo,hi=lo:Min(p),hi:Max(p)
        xyz[#xyz+1]=p
        norm[#xyz]=n
        uv[#xyz]=UV(u,v)
        return #xyz
    end
    local function face(a,b,c)
        if (xyz[b]-xyz[a]):Cross(xyz[c]-xyz[a]):Dot(norm[a])<0 then b,c=c,b end
        f[#f+1]={a,b,c}
    end
    local function quad(a,b,c,d)
        face(a,b,c)
        face(a,c,d)
    end
    make(point,face,quad)
    local centre=(lo+hi)*.5
    local size=hi-lo
    for i,p in xyz do xyz[i]=p-centre end
    local function indices(id)
        local v=table.create(#f)
        for j,q in f do v[j]={id[q[1]],id[q[2]],id[q[3]]} end
        return v
    end
    local editable
    if queue and queue.acquire then queue.acquire() end
    local ok,data=pcall(function()
        editable=A:CreateEditableMesh()
        if not editable then
            for _=1,20 do
                task.wait(.08)
                editable=A:CreateEditableMesh()
                if editable then break end
            end
        end
        assert(editable,"Orbital mesh memory exhausted at "..name)
        local att=Enum.MeshAttribute
        local vi=editable:BatchAdd(att.Vertex,xyz)
        local ni=editable:BatchAdd(att.Normal,norm)
        local ui=editable:BatchAdd(att.UV,uv)
        local fi=editable:BatchAdd(att.Face,indices(vi))
        editable:BatchSetFaceAttributes(fi,indices(ni))
        editable:BatchSetFaceAttributes(fi,indices(ui))
        local result,frozen=A:CreateDataModelContentAsync(Content.fromObject(editable))
        assert(result.Name=="Success",tostring(result))
        return frozen
    end)
    if editable then editable:Destroy() end
    if queue and queue.release then queue.release() end
    if not ok then error(data,0) end
    local part=A:CreateMeshPartAsync(data,{CollisionFidelity=Enum.CollisionFidelity.Box,RenderFidelity=Enum.RenderFidelity.Precise})
    inert(part)
    part.Name=name
    part.Color=Color3.new(1,1,1)
    part.Size=size:Max(V(.05,.05,.05))
    return part,centre
end

-- Two half patches keep the cross-track bounds under the MeshPart size cap.
-- Longitude increases along +X. Northern latitude decreases towards +Z.
local function planet(side)
    return mesh("Earth",function(point,_,quad)
        local nx,ny=40,48
        for y=0,ny do
            local v=(y/ny+side)*.5
            local q=1-2*v
            local lat=rad(33)*(.335*q+.665*q^3)
            for x=0,nx do
                local u=x/nx
                local lon=(u-.5)*TAU/sectors
                local normal=V(sin(lon)*cos(lat),cos(lon)*cos(lat),-sin(lat))
                local a=point(normal*radius,normal,(4+1016*u)/1024,(4+1016*v)/1024)
                if y>0 and x>0 then quad(a-nx-2,a-nx-1,a,a-1) end
            end
        end
    end)
end
local function sector(data,mask,patterns,i)
    local shell=Instance.new("Model")
    shell.Name=string.format("Sector_%02d",i)
    local large=toImage(1024,data[1])
    local small=toImage(512,data[2])
    local ground=finish(large,mask,.76,false)
    local cloud=finish(small,mask,.85,true)
    for _,pattern in patterns do
        local m,p=pattern[1],pattern[2]
        for plane=1,2 do
            local k=if plane==2 then 1+5.25/6371 else 1
            local part=m:Clone()
            local skin=if plane==2 then cloud else ground
            part.Name=(if plane==2 then "Clouds" else "Surface")..(if p.Z>0 then " right" else " left")
            if plane==2 then part.Transparency=.025 end
            skin:Clone().Parent=part
            part.Size=m.Size*k
            part.CFrame=C(p*k)
            part.Parent=shell
        end
    end
    ground:Destroy()
    cloud:Destroy()
    shell.WorldPivot=CFrame.identity
    return {model=shell,ground=large,cloud=small,index=i}
end

-- An inertially fixed sphere rather than a screen overlay. The surface hides
-- stars on the far side of the horizon. The sky rotates with the orbital frame.
local function skyPiece(index)
    local X=if bit32.band(index,1)==0 then -1 else 1
    local Y=if bit32.band(index,2)==0 then -1 else 1
    local Z=if bit32.band(index,4)==0 then -1 else 1
    local rng=Random.new(16043+index)
    return mesh("Deep sky",function(point,face,quad)
        local count=20
        local bands={}
        for row=0,count do
            local b={}
            for j=0,count-row do
                local n=V(j*X,row*Y,(count-row-j)*Z).Unit
                b[j]=point(n*1990,-n,.125,.125)
                if row>0 then
                    local prev=bands[row-1]
                    face(b[j],prev[j],prev[j+1])
                    if j>0 then face(b[j-1],b[j],prev[j]) end
                end
            end
            bands[row]=b
        end
        for _=1,332 do
            local l,h=rng:NextNumber(0,pi/2),rng:NextNumber()
            local r=math.sqrt(1-h*h)
            local n=V(X*r*cos(l),Y*h,Z*r*sin(l))
            local centre=n*1970
            local strength=rng:NextNumber()^4
            local width=3.7+strength*5.4
            local dx=n:Cross(Vector3.yAxis).Unit*width
            local dy=n:Cross(dx)
            local u=math.floor(1+strength*2.999)*.25+.125
            local v=rng:NextInteger(0,3)*.25+.125
            quad(point(centre-dx-dy,-n,u-.119,v-.119),point(centre+dx-dy,-n,u+.119,v-.119),
                point(centre+dx+dy,-n,u+.119,v+.119),point(centre-dx+dy,-n,u-.119,v+.119))
        end
    end)
end

local function atmosphere()
    return mesh("Atmospheric limb",function(point,_,quad)
        -- A cylinder through the horizon. The texture is remapped below from
        -- tangent height and local solar elevation as the viewer changes position.
        for j=0,256 do
            local u=j/256
            local d=V(cos(TAU*u),0,sin(TAU*u))
            local t=(.5+255*u)/256
            local a=point(d*365+Vector3.yAxis*96,-d,.5/256,t)
            local b=point(d*365-Vector3.yAxis*96,-d,255.5/256,t)
            if j>0 then quad(a-2,a,b,b-2) end
        end
    end)
end
local function remapLimb(self,eye,planetOrigin,sun,phase)
    local up=(eye-planetOrigin).Unit
    local d=math.max((eye-planetOrigin).Magnitude,radius+12)
    local z=Vector3.xAxis:Cross(up).Unit
    local x=up:Cross(z)
    local dip=math.acos(math.min(radius/d,1))
    local step=radius/6371
    local span=365
    -- Row 144 touches the sphere. The apparent thickness is proportional
    -- to the derivative of tangent altitude at that ray. Clip before the
    -- foreground cloud shell for the last, lowest-altitude entry shots.
    local horizon=-span*math.tan(dip)
    local gradient=d*sin(dip)*cos(dip)^2/(span*step)
    local floorY=math.sqrt(radius*radius-span*span)-d+7
    local thickness=math.max(2,math.min(170/gradient,-.92*horizon,(horizon-floorY)*144/111))
    local yMax=horizon+thickness
    local yMin=horizon-thickness*111/144
    local baseY=(yMin+yMax)*.5
    self.air.Size=V(730,yMax-yMin,730)
    self.air.CFrame=CFrame.fromMatrix(eye+up*baseY,x,up,z)
    -- The camera only needs fresh scattering when the Sun moves through
    -- dawn or dusk. Do not queue repeated writes on a paused playback.
    if self.airPhase and math.abs(phase-self.airPhase)<.0011 and math.abs(dip-self.airDip)<.002 then return end
    self.airPhase=phase self.airDip=dip
    local row=self.pixelCache
    -- Pull rows from the precomputed scattering profiles. Near nightfall
    -- the limb can be blue at one corner of the view and orange at the other.
    local si,co=sin(dip),cos(dip)
    local sy=up:Dot(sun)*co
    local sx=x:Dot(sun)*si
    local sz=z:Dot(sun)*si
    for j=0,255 do
        local v=j*TAU/255
        local q=sy+sx*cos(v)+sz*sin(v)
        local index=math.clamp(math.floor((q+.38)*(255/.76)+.5),0,255)
        B.copy(row,1024*j,self.profiles,index*1024,1024)
    end
    self.limb:WritePixelsBuffer(Vector2.zero,UV(256,256),row)
end

-- The orbital sphere and the foreground Ship use different distance scales.
-- At low altitude a literal 13 km gap in this scale could swallow the aft
-- skirt. Move the terrain clear of the foreground, then rotate it around the
-- eye to recover the measured dip of the horizon along the camera axis.
-- The nearest stars lie at 1,970 studs. With this cap even cloud
-- tangency is inside them and the +/-33 degree latitude maps.
local maxHeight=525
function Orbit:maxRise()
    return maxHeight-(163+53*ease(self.phase,.90,.955))
end
local function earthPose(self,view)
    local y=Vector3.yAxis
    local eye=view.Position
    local real=self.visualAltitude*radius/6371
    -- The trailing, nearly transparent end of the plasma sheet also needs
    -- clearance once the vehicle pitches over for the return.
    local allowance=163+53*ease(self.phase,.90,.955)
    local room=math.max(128,allowance+eye.Y-self.frame.Y)
    local lift=math.max(room-real,0)
    local h=math.min(maxHeight,real+lift)
    local tilt=CFrame.identity
    local forward=view.LookVector
    local axis=y:Cross(forward)
    if lift>.001 and axis.Magnitude>.001 then
        local correction=math.acos(radius/(radius+real))-math.acos(radius/(radius+h))
        -- Do not sweep the cloud layer through the foreground as a low
        -- altitude inspection camera looks down across the vehicle.
        local toVehicle=self.frame.Position-eye
        local dist=toVehicle.Magnitude
        if dist>h-115 then
            local a=radius+h
            local limit=math.clamp((a*a+dist*dist-(radius+115)^2)/(2*a*dist),-1,1)
            correction=math.max(correction,math.min(0,math.asin(math.clamp(-toVehicle.Y/dist,-1,1))-math.asin(limit)))
        end
        tilt=CFrame.fromAxisAngle(axis.Unit,correction)
    end
    return C(eye)*tilt*self.frame.Rotation*C(0,-radius-h,0)
end

local function blueSky(mask,full)
    -- The atmosphere thickens along grazing lines of sight as the cameras
    -- enter the lower stratosphere. Keep the colour field behind the ship.
    local stops={
        {-22,116,161,211,0},{-16,129,176,221,0},{-12,152,194,229,100},
        {-7,168,201,224,235},{-4,159,194,219,253},{0,128,173,212,255},
        {5,86,145,204,255},{12,49,112,186,255},{20,27,84,166,255},
        {37,13,51,120,255},{58,7,35,92,255},{90,4,26,74,255},
    }
    if full then
        stops[1]={-90,103,142,168,255}
        stops[2]={-29,127,164,193,255}
        stops[3]={-12,150,186,208,255}
        stops[4]={-7,166,198,220,255}
        stops[5][5]=255
    end
    local range=if full then 180 else 112
    local span=if full then 990 else 345
    local pixels=B.create(128*128*4)
    local j=2
    for i=0,127 do
        local a=90-range*(1-i/127)
        while a>stops[j][1] do j+=1 end
        local lo,hi=stops[j-1],stops[j]
        local u=(a-lo[1])/(hi[1]-lo[1])
        for c=2,5 do B.writeu8(pixels,i*4+c-2,math.floor(.5+lo[c]*(1-u)+hi[c]*u)) end
    end
    for i=1,127 do B.copy(pixels,i*512,pixels,0,512) end
    local part,shift=mesh("Stratospheric haze",function(point,face,quad)
        local nx,ny=72,30
        local first=if full then 1 else 0
        for j=first,ny-1 do
            local a=rad(90-range*(1-j/ny))
            for i=0,nx do
                local q=TAU*i/nx
                local d=V(cos(q)*cos(a),sin(a),sin(q)*cos(a))
                local k=point(d*span,-d,(.5+127*j/ny)/128,.5)
                if i>0 and j>first then quad(k-nx-2,k-nx-1,k,k-1) end
            end
        end
        local top=point(Vector3.yAxis*span,-Vector3.yAxis,127.5/128,.5)
        for i=1,nx do face(top,top-i,top-1-i) end
        if full then
            local nadir=point(-Vector3.yAxis*span,Vector3.yAxis,.5/128,.5)
            for i=1,nx do face(nadir,i,i+1) end
        end
    end)
    finish(toImage(128,pixels),mask,.76,not full).Parent=part
    return part,shift
end

local function groundTransition(pack,mask)
    local shell=Instance.new("Folder")
    shell.Name="Starbase from above"
    local sky=blueSky(mask,true)
    sky.Parent=shell
    local coast=mesh("Gulf coast",function(point,_,quad)
        local y=Vector3.yAxis
        quad(point(V(-900,0,-900),y,0,0),point(V(900,0,-900),y,1,0),
             point(V(900,0,900),y,1,1),point(V(-900,0,900),y,0,1))
    end)
    coast.Transparency=.015
    finish(toImage(512,raw(pack.Boca)),mask,.68,true).Parent=coast
    coast.Parent=shell
    return shell,sky,coast
end

local function suppressShadows(self)
    for _,part in self.source:GetDescendants() do
        if part:IsA("BasePart") and part.CastShadow then
            self.casters[#self.casters+1]=part
            part.CastShadow=false
        end
    end
end
local function restoreShadows(self)
    -- Preserve the individual render flags from before the crossing.
    for _,part in self.casters do
        if part.Parent then part.CastShadow=true end
    end
    table.clear(self.casters)
end
local function clearTransition(self)
    if not self.transition.Parent then return end
    self.transition.Parent=nil
    restoreShadows(self)
end

-- At high altitude the stock sky cuts off at the renderer's far plane.
-- Wrap only the ground vehicle's tracking cameras, ahead of that threshold.
-- The blend covers the old terrain before revealing the georeferenced layer.
-- No changes to ground lighting, live vehicle, rider or physical geometry.
function Orbit:backdrop(cam,t)
    local eye=cam.CFrame.Position
    local h=eye.Y/3500
    local active=(t>=25 and t<44 or t>=191 and t<207) and h>2.8 and not self.original
    if not active then
        clearTransition(self)
        return
    end
    local coast=self.coast
    self.nearSky.CFrame=C(eye)
    self.nearSky.Transparency=1-ease(h,2.8,4.05)
    -- 96 km square centred on the launch site. +X east, -Z north. The
    -- apparent coast moves at the same scaled rate as the ground camera.
    local offset=V(eye.X,0,eye.Z-117.25)*(1800/(96000*3.5))
    -- The moving external lens can be 70 m above the centreline. Keep
    -- even the lowest point of the visual hull in front of the coast.
    local centre=self.source:GetPivot():PointToWorldSpace(V(0,91.175,0))
    local clearance=eye.Y-centre.Y+120
    local target=180+6*h
    local depth=math.max(clearance,target)+12*math.max(0,1-math.abs(clearance-target)/48)^2
    coast.CFrame=C(eye-offset-V(0,depth,0))
    coast.Transparency=1-.988*ease(h,4.05,5.85)
    if not self.transition.Parent then
        -- The graphics-only coast is far closer than the actual shoreline.
        -- A full-size vehicle shadow would falsely span many kilometres.
        suppressShadows(self)
        self.transition.Parent=workspace
    end
end

local function sunPlane()
    return mesh("Sun",function(point,_,quad)
        local z=Vector3.zAxis
        quad(point(V(-185,185,0),z,0,0),point(V(185,185,0),z,1,0),
            point(V(185,-185,0),z,1,1),point(V(-185,-185,0),z,0,1))
    end)
end
local function flameSheet(pack,mask)
    local jet=mesh("Vacuum exhaust",function(point,_,quad)
        local z=Vector3.zAxis
        -- U always starts inside the exit plane. The narrow, incandescent
        -- core fans out into the soft edge of the expanding gas.
        -- Keep the tail within its transparent gutter. Sampling U=1 lets
        -- the bright chamber wrap to the far edge of the jet under filtering.
        local throat,tail=2/256,248/256
        quad(point(V(-.5,.5,0),z,throat,0),point(V(.5,.5,0),z,throat,1),
            point(V(.5,-.5,0),z,tail,1),point(V(-.5,-.5,0),z,tail,0))
    end)
    jet.Transparency=.018
    jet.DoubleSided=true
    -- Neutral core, with the original cool tint along the translucent edge.
    local gas=raw(pack.Jet)
    for i=0,B.len(gas)-4,4 do
        local white=.63*math.min(1,B.readu8(gas,i+3)/193)
        local peak=math.max(B.readu8(gas,i),B.readu8(gas,i+1),B.readu8(gas,i+2))
        for j=i,i+2 do
            local x=B.readu8(gas,j)
            B.writeu8(gas,j,x+(peak-x)*white)
        end
    end
    finish(toImage(256,gas),mask,1.35,true).Parent=jet
    return jet
end
local function vacuum(vehicle,plume,id)
    local nozzle=nozzles[id]
    local flame=plume:Clone()
    flame.Name=string.format("Raptor %02d exhaust",id)
    local point
    if id==5 then
        local exhaust=Instance.new("Attachment")
        exhaust.Name="Raptor 05"
        exhaust.Position=nozzle[1]
        exhaust.Parent=vehicle.PrimaryPart
        point=Instance.new("PointLight")
        point.Name="Engine bay spill"
        point.Color=RGB(164,201,255)
        point.Brightness=0
        point.Range=25
        point.Shadows=false
        point.Parent=exhaust
    end
    return {flame=flame,spill=point,exit=nozzle[1],radius=nozzle[2]}
end
local function propulsion(self,p,t,h)
    local ascent,insert,clock=0,0,p*123.5
    if t and t>=44 and t<191 then
        ascent=1-ease(t,67.72,68)
        insert=ease(t,73,73.35)*(1-ease(t,75.25,75.6))
        clock=t
    end
    local single=insert+Orbit.thrust(p)
    local expansion=ease(h,13,97)
    for i,q in self.jets do
        local power=ascent+(if i==5 then single else 0)
        if q.spill then q.spill.Brightness=(4.5+ascent*1.26+.36*math.noise(14*clock,4.3))*power end
        if power<=.001 then
            if q.flame.Parent then q.flame.Parent=nil end
            continue
        end
        -- Wider vacuum plumes as the surrounding atmosphere thins. Each
        -- beam starts at its own surveyed exit even during the six-way burn.
        local wide=i<=3
        local s=math.noise(clock*14,i,9)
        local len=((if wide then 110 else 78)+8*s)*power
        local width=(q.radius*9+expansion*32+5*s)*(.63+.37*power)
        q.flame.Size=V(width,len,.05)
        q.flame.Transparency=1-(.98-.32*ascent)*power
        local axis=vectoring.pose("S",i,t or 0)
        q.up=(self.originPose*axis).UpVector
        q.centre=(self.originPose*axis):PointToWorldSpace(q.exit-V(0,len*.5,0))
        if q.spill then q.spill.Parent.CFrame=axis*C(q.exit) end
        if not q.flame.Parent then q.flame.Parent=self.scene end
    end
end

-- Flight 16 onboard view at T+22:10:11. A narrow peach-pink layer lights
-- the nose. The broader rose sheets trail over the chines and aft flaps.
-- Station heights follow the Ship 43 hull, with room for the detached shock.
local shockProfile={{186,.15},{185,3.8},{183,6.1},{180,8.7},{177,10.6},
    {172,12.3},{166,14.1},{160,15.8},{153,17.3},{146,18.1},{134,18.55},
    {103,18.9},{77,19.2},{58,19.8},{45,20.5},{30,22},{18,24},{0,25.5},{-31,30}}
local function shockFront()
    return mesh("Bow shock",function(point,_,quad)
        local count=48
        for j,station in shockProfile do
            local y,r=station[1],station[2]
            local u=(186-y)/217
            for i=0,count do
                local a=(i/count-.5)*rad(259)
                local d=V(sin(a),0,cos(a))
                local f=point(d*r+V(0,y,1.27-7*ease(u,.83,1)),d,u,(1+254*i/count)/512)
                if i>0 and j>1 then quad(f-count-2,f-count-1,f,f-1) end
            end
        end
    end)
end
local function chine(side)
    return mesh("Ionized wake",function(point,_,quad)
        local nx,ny=44,12
        for j=0,ny do
            local v=j/ny
            for i=0,nx do
                local u=i/nx
                local y=154-u*227
                local aft=1-ease(y,8,56)
                local swell=.3+.7*ease(u,0,.48)
                -- Let the hot gas fan out behind each aft flap. A parallel
                -- tail folds back on itself when viewed from the forebody.
                local spread=63*(1+.65*v)*math.max(0,u-.56)*ease(u,.56,.617)
                local x=16.53+2.5*u+aft*8.7+v*12*swell+v*v*4+spread
                local z=8-v*(38+u*24)-.11*math.max(-y,0)
                local f=point(V(side*x,y,z),V(side,0,.23).Unit,u,(257+254*v)/512)
                if i>0 and j>0 then quad(f-nx-2,f-nx-1,f,f-1) end
            end
        end
    end)
end
local function plasma(vehicle,pack,mask)
    local folder=Instance.new("Folder")
    folder.Name="Atmospheric entry"
    local material=finish(toImage(512,raw(pack.Heat)),mask,1.42,true)
    local lights,streams={},{}
    local function add(part,shift,side,delay)
        part.DoubleSided=true
        material:Clone().Parent=part
        part.Parent=folder
        streams[#streams+1]={part=part,shift=shift,side=side,delay=delay}
    end
    local front,centre=shockFront()
    add(front,centre,0,0)
    for side=-1,1,2 do
        local p,o=chine(side)
        local trail=p:Clone()
        add(p,o,side,0)
        add(trail,o,side,.5)
    end
    material:Destroy()
    for i,pos in {V(-21,25,-5),V(21,25,-5),V(-21,79,-7),V(21,79,-7),
                  V(-18,128,-6),V(18,128,-6),V(0,171,15)} do
        local a=Instance.new("Attachment")
        a.Name="Entry reflection"
        a.Position=pos
        a.Parent=vehicle.PrimaryPart
        local l=Instance.new("PointLight")
        l.Color=if i==7 then RGB(255,117,61) else RGB(255,50,93)
        l.Range=if i==7 then 31 else 38
        l.Shadows=false
        l.Enabled=false
        l.Parent=a
        lights[i]=l
    end
    return {folder=folder,lights=lights,streams=streams}
end
local function heat(self,p,t)
    local state=self.plasma
    local h=self.altitude
    local strength=ease(p,.96,.985)*(1-ease(h,78,111))*ease(h,33,58)
    if strength<.001 then
        if state.folder.Parent then
            state.folder.Parent=nil
            for _,l in state.lights do l.Enabled=false end
        end
        return
    end
    local clock=t or (115-h)/15
    for _,q in state.streams do
        local side=q.side
        local pulse=math.noise(clock*8.1,side,1.31)
        if side==0 then
            q.part.CFrame=self.originPose*C(q.shift+V(0,.36*pulse,0))
            q.part.Transparency=1-strength*(.71+.17*pulse)
        else
            -- Opposing raised-cosine fades keep the flow continuous on
            -- a loop. All movement derives from the seekable flight clock.
            local run=(clock*2.21+q.delay+.16*side)%1
            local advect=V(side*(1.65*run+.63*pulse),-26*run,-12*run)
            q.part.CFrame=self.originPose*C(q.shift+advect)
            q.part.Transparency=1-math.clamp(strength*sin(pi*run)^2*(.94+.07*pulse),0,.995)
        end
    end
    for i,l in state.lights do
        l.Enabled=true
        l.Brightness=strength*(if i==7 then 6 else 3.4+.91*math.noise(clock*7,i,1.2))
    end
    if not state.folder.Parent then state.folder.Parent=self.scene end
end

function Orbit.new(source,report)
    local pack=script.Parent:WaitForChild("OrbitData",8)
    assert(pack,"OrbitData missing")
    local root=Instance.new("Folder")
    root.Name="Flight16Orbit"
    -- Only orbital effects, the payload aperture and its sliding door need a
    -- separate carrier. Swapping a whole cloned hull for a previously unparented
    -- one on descent made all of its PBR surfaces reload on the same frame.
    local vehicle=Instance.new("Model")
    vehicle.Name="Ship 43 orbital hardware"
    local origin=source.PrimaryPart:Clone()
    origin:ClearAllChildren()
    inert(origin)
    origin.Parent=vehicle
    vehicle.PrimaryPart=origin
    vehicle.Parent=root
    local self=setmetatable({scene=root,vehicle=vehicle,patches={},maps={},source=source,casters={}},Orbit)
    self.payload=Payload.new(vehicle,root,source)
    local white=B.create(8*8*4)
    B.fill(white,0,255)
    local mask=toImage(8,white)
    self.mask=mask
    -- Repack the palettes once. Only four sectors consume the shared
    -- EditableImage budget (20 MiB), with one reusable CPU staging pair.
    self.staging={B.create(1024*1024*4),B.create(512*512*4)}
    for i=0,sectors-1 do
        local chunks={}
        prepare(pack[string.format("T%02d",i)],1024,chunks)
        prepare(pack[string.format("C%02d",i)],512,chunks)
        self.maps[i]=chunks
        if report then report(.76*(i+1)/sectors) end
        task.wait()
    end
    local prototypes={{planet(0)},{planet(1)}}
    for j=-1,2 do
        local k=j%sectors
        self.patches[k%window+1]=sector(stage(self,k),mask,prototypes,k)
        if report then report(.76+.09*(j+2)/window) end
    end
    for _,q in prototypes do q[1]:Destroy() end
    local dome=Instance.new("Model")
    dome.Name="Celestial sphere"
    local sky=finish(toImage(256,raw(pack.Sky)),mask,.9,false,true)
    for i=0,7 do
        local part,p=skyPiece(i)
        sky:Clone().Parent=part
        part.CFrame=C(p)
        part.Parent=dome
        if report then report(.85+.10*(i+1)/8) end
    end
    sky:Destroy()
    dome.WorldPivot=CFrame.identity
    dome.Parent=root
    self.dome=dome
    self.profiles=raw(pack.Air)
    self.pixelCache=B.create(256*256*4)
    self.limb=toImage(256,self.profiles)
    self.air=atmosphere()
    self.air.Transparency=.024
    finish(self.limb,mask,.87,true).Parent=self.air
    self.air.Parent=root
    self.haze,self.hazeOffset=blueSky(mask)
    self.transition,self.nearSky,self.coast=groundTransition(pack,mask)
    self.sun=sunPlane()
    self.sun.Transparency=.024
    finish(toImage(512,raw(pack.Sun)),mask,3.3,true).Parent=self.sun
    self.sun.Parent=root
    self.jets={}
    local plume=flameSheet(pack,mask)
    for i=1,6 do self.jets[i]=vacuum(vehicle,plume,i) end
    plume:Destroy()
    self.plasma=plasma(vehicle,pack,mask)
    if report then report(1) end
    return self
end

local properties={"Ambient","OutdoorAmbient","Brightness","ClockTime","ColorShift_Top","ExposureCompensation",
    "EnvironmentDiffuseScale","EnvironmentSpecularScale","GeographicLatitude","FogStart","FogEnd","FogColor"}
function Orbit:hide(keepBackdrop,park)
    if not keepBackdrop then clearTransition(self) end
    -- Ground cameras can cut away mid-orbit. Keep the inert hull beyond the
    -- ground camera range until Rig takes over, even on a direct timeline seek.
    if park and not self.parked then self.source:PivotTo(C(0,86000,0)) end
    self.parked=park
    if not self.original then return end
    self.scene.Parent=nil
    self.payload:showBay(false)
    restoreShadows(self)
    for k,v in self.original do light[k]=v end
    for layer,on in self.layers do if layer.Parent then layer.Enabled=on end end
    self.original=nil
    self.layers=nil
    self.originPose=nil
end
function Orbit:root()
    return self.originPose
end
local function show(self)
    clearTransition(self)
    if self.original then return end
    self.parked=false
    suppressShadows(self)
    self.payload:showBay(true)
    self.original={}
    for _,key in properties do self.original[key]=light[key] end
    self.layers={}
    for _,layer in {workspace.Terrain:FindFirstChildOfClass("Clouds"),light:FindFirstChild("Coastal light")} do
        if layer then
            self.layers[layer]=layer.Enabled
            layer.Enabled=false
        end
    end
    light.FogColor=RGB(3,5,10)
    light.FogStart=4900
    light.FogEnd=6250
    light.GeographicLatitude=23
    light.ColorShift_Top=RGB(8,5,2)
    self.scene.Parent=workspace
end

local function illuminate(sun,dip)
    -- Direct light is lost only when the Sun passes below the curved limb.
    local glow=ease(sun.Y,-sin(dip)-.047,-sin(dip)+.077)
    local day=ease(sun.Y,-.24,.19)
    -- The stock ground-level sunrise shader turns highlights yellow even
    -- above the atmosphere. Keep its source white through the terminator.
    light.ClockTime=6.25+math.asin(math.max(.34,sun.Y))*12/pi
    light.Brightness=.12+glow*2.3
    light.Ambient=RGB(35,50,75):Lerp(RGB(75,97,132),day)
    light.OutdoorAmbient=RGB(55,75,109):Lerp(RGB(98,115,143),day)
    light.EnvironmentDiffuseScale=.12+.15*day
    light.EnvironmentSpecularScale=.12+.3*glow
    light.ExposureCompensation=.25-.37*day
    local d=light:GetSunDirection()
    local yaw=math.atan2(sun.Z,sun.X)-math.atan2(d.Z,d.X)
    return base*angle(0,yaw,0)
end
-- Keep the aft corners, nose and open forward flaps inside the HUD margins
-- as the projected size of the Ship changes during the retrograde turn.
local framing={V(0,182.35,0),V(0,0,16),V(0,0,-16),V(29,0,0),V(-29,0,0),
    V(29,25,0),V(-29,25,0),V(25,151,-6),V(-25,151,-6)}
local function frameShip(cam,view,pose)
    local w=math.clamp(cam.ViewportSize.X/math.max(1,cam.ViewportSize.Y),.5,2.15)
    local localPose=view:ToObjectSpace(pose)
    local slope=math.tan(rad(19.5))
    for _,tip in framing do
        local v=localPose:PointToWorldSpace(tip)
        slope=math.max(slope,math.abs(v.X)/(-v.Z*w*.80),v.Y/(-v.Z*.77),v.Y/(v.Z*.69))
    end
    return math.clamp(math.deg(2*math.atan(slope)),39,100)
end
function Orbit:draw(cam,phase,exterior,altitudeKm,elapsedT,deploy,override)
    show(self)
    local p=math.clamp(phase,0,1)
    local t=TAU*p
    self.altitude=math.clamp(altitudeKm or 275,12,290)
    -- Separate lens scale from the measured altitude. Increase the apparent
    -- distance through climb, then restore the low view before entry heating.
    self.visualAltitude=self.altitude*(1+2.3*ease(self.altitude,45,240))
    local h=self.visualAltitude*radius/6371
    local dip=math.acos(radius/(radius+h))
    self.dip=dip
    local sun=angle(0,0,t):VectorToWorldSpace(solar)
    local frame=illuminate(sun,dip)
    self.frame=frame
    local haze=1-ease(self.altitude,13,82)
    light.FogStart=4900-4575*haze
    light.FogEnd=6250-4760*haze
    light.FogColor=RGB(3,5,10):Lerp(RGB(130,176,216),haze)
    if haze>.001 then
        self.haze.Transparency=1-.985*haze
        if not self.haze.Parent then self.haze.Parent=self.scene end
    elseif self.haze.Parent then self.haze.Parent=nil end
    self.air.Transparency=.024+.94*haze
    -- Each crossing recycles one ground/cloud pair on the far side of the
    -- horizon. Longitude wraps naturally, including reverse playback/seeks.
    local index=math.floor(p*sectors)
    local changed=false
    for j=index-1,index+2 do
        local k=j%sectors
        local slot=self.patches[k%window+1]
        local m=slot.model
        if slot.index~=k then
            local data=stage(self,k)
            slot.ground:WritePixelsBuffer(Vector2.zero,slot.ground.Size,data[1])
            slot.cloud:WritePixelsBuffer(Vector2.zero,slot.cloud.Size,data[2])
            slot.index=k
            changed=true
            m.Name=string.format("Sector_%02d",k)
        end
        slot.turn=angle(0,0,t-j*TAU/sectors)
        if not m.Parent then m.Parent=self.scene end
    end
    if self.previous and self.previous~=p then self.reverse=p<self.previous end
    if not changed then stage(self,(index+(if self.reverse then -2 else 3))%sectors,true) end
    self.previous=p
    local pose=frame*Orbit.attitude(p,elapsedT)*C(0,-91.175,0)
    self.originPose=pose
    self.source:PivotTo(pose)
    self.vehicle:PivotTo(pose)
    self.payload:step(pose,elapsedT or -10)
    propulsion(self,p,elapsedT,altitudeKm or 275)
    heat(self,p,elapsedT)
    local eye,target,view
    if deploy and elapsedT and elapsedT>=79.25 and elapsedT<134.7 then
        view,target,cam.FieldOfView=self.payload:camera(pose,elapsedT,cam.ViewportSize)
    elseif exterior then
        -- A nearby free-flying camera, showing yaw to and from retrograde.
        local a=-.45+.16*sin(2*t-.8)+.34*slew(p,.40,.70)-.19*slew(p,.908,.988)
        local dist=238+13*cos(t*2)
        local burn=ease(p,.854,.868)*(1-ease(p,.895,.912))
        eye=frame:PointToWorldSpace(V(sin(a)*dist,111+11*sin(t),cos(a)*dist))
        target=frame:PointToWorldSpace(V(19*burn,-5,0))
        view=CFrame.lookAt(eye,target)
        cam.FieldOfView=frameShip(cam,view,pose)
    else
        -- A fixed camera just behind the starboard forward flap's trailing edge.
        local mount=pose*C(-24.05,144.6,-6.65)
        eye=mount.Position
        target=mount:PointToWorldSpace(V(-22,-101,26))
        view=CFrame.lookAt(eye,target,-pose.ZVector)
        cam.FieldOfView=67
    end
    cam.CFrame=view
    cam.Focus=C(target)
    self.skyAngle=(frame*angle(0,0,t)).Rotation
    self.sunRay=frame:VectorToWorldSpace(sun)
    self.phase=p
    if not override then self:refresh(cam) end
end
-- A rider or inspection camera can override the lens after :draw, then call
-- :refresh to recompute the sky, limb and terrain from the new eye.
function Orbit:refresh(cam)
    if not self.originPose then return end
    local eye,worldSun=cam.CFrame.Position,self.sunRay
    local origin=earthPose(self,cam.CFrame)
    self.earthOrigin=origin.Position
    for _,slot in self.patches do slot.model:PivotTo(origin*slot.turn) end
    if self.haze.Parent then self.haze.CFrame=C(eye+self.hazeOffset) end
    for _,q in self.jets do
        if q.flame.Parent then
            local up=q.up or self.originPose.UpVector
            local r=up:Cross(eye-q.centre)
            q.flame.CFrame=CFrame.fromMatrix(q.centre,if r.Magnitude>.001 then r.Unit else self.originPose.RightVector,up)
        end
    end
    self.dome:PivotTo(self.skyAngle+eye)
    self.sun.CFrame=CFrame.lookAt(eye+worldSun*1900,eye)*angle(0,pi,0)
    remapLimb(self,eye,self.earthOrigin,worldSun,self.phase)
end
-- The weather deck uses the same serialized, frozen-mesh path as the sky.
Orbit.visualMesh=mesh
return Orbit
