--!optimize 2
-- Camera positions use metres until the final transfer to the viewport.
local F=require(script.Parent.Flight)
local R=require(script.Parent.Recovery)
local Director=require(script.Parent.Director)
local light=game:GetService("Lighting")
local C,V,A,RGB=CFrame.new,Vector3.new,CFrame.Angles,Color3.fromRGB
local y,dir,side=Vector3.yAxis,R.course,R.bearing.ZVector
local sin,cos,rad=math.sin,math.cos,math.rad
local E,W=R.ease,R.band
local Cinema={}
Cinema.__index=Cinema
function Cinema.new(orbit)
    local self=setmetatable({orbit=orbit,day={}},Cinema)
    for _,k in {"ClockTime","Brightness","Ambient","OutdoorAmbient","ExposureCompensation","EnvironmentDiffuseScale","EnvironmentSpecularScale"} do
        self.day[k]=light[k]
    end
    local gui=Instance.new("ScreenGui")
    gui.Name="Atmospheric passage"
    gui.IgnoreGuiInset=true gui.ResetOnSpawn=false gui.DisplayOrder=-5
    local v=Instance.new("Frame")
    v.Name="High haze" v.BorderSizePixel=0 v.Size=UDim2.fromScale(1,1)
    v.BackgroundTransparency=1 v.BackgroundColor3=RGB(177,208,229) v.Parent=gui
    gui.Parent=game.Players.LocalPlayer:WaitForChild("PlayerGui")
    self.veil=v
    return self
end
function Cinema:daylight(night)
    if night==self.night then return end
    self.night=night
    local d=self.day
    local function mix(a,b) return a+(b-a)*night end
    light.ClockTime=mix(d.ClockTime,18.76)
    light.Brightness=mix(d.Brightness,1.4)
    light.Ambient=d.Ambient:Lerp(RGB(52,73,105),night)
    light.OutdoorAmbient=d.OutdoorAmbient:Lerp(RGB(86,111,144),night)
    light.ExposureCompensation=mix(d.ExposureCompensation,.13)
    light.EnvironmentDiffuseScale=mix(d.EnvironmentDiffuseScale,.4)
    light.EnvironmentSpecularScale=mix(d.EnvironmentSpecularScale,.92)
end
local function farShip(t,cam,root,p)
    if cam==2 then
        if F.recovery and t>=R.orbitOut then
            -- Cut from the vent view to a second inboard angle before the
            -- catch rails sweep across the shoulder. Both move with Ship.
            if t>=229 then
                local eye=root:PointToWorldSpace(V(3.81,36.5,-4.72)*3.5)/3.5
                local at=root:PointToWorldSpace(V(1.2,25.6,-2.15)*3.5)/3.5
                return eye,at,67,root:VectorToWorldSpace(V(-.98,0,-1))
            end
            local eye=root:PointToWorldSpace(V(7.1,38.9,-2.5)*3.5)/3.5
            local at=root:PointToWorldSpace(V(1.8,28.21,-2.89)*3.5)/3.5
            return eye,at,51,root:VectorToWorldSpace(V(-.76,0,-1))
        end
        local pos=root:PointToWorldSpace(V(5.8,7.7,1.5)*3.5)/3.5
        local at=root:PointToWorldSpace(V(2.5,43.5,11)*3.5)/3.5
        return pos,at,67,root.XVector
    end
    local seat=A(0,math.rad((t-185)*1.52),0)
    return p+seat:VectorToWorldSpace(V(-44,17,70)),p,44
end
local function padTrack(p)
    local a=V(82,4,104)
    local span=(p-a).Magnitude
    return a,p,math.clamp(6700/span,3.2,58)
end
-- Return the ground lens to a wide tower composition while the vehicle is
-- behind the marine layer. Reacquire the descending stage before breakout.
local function groundPass(p,west)
    local eye=if west then V(-255,4,134) else V(82,4,104)
    local at=p
    local f=math.clamp(6400/(p-eye).Magnitude,3.2,58)
    local wide=E(p.Y,1270,1510)
    local pad=V(0,80,26)
    local towards=(at-eye).Unit:Lerp((pad-eye).Unit,wide).Unit
    local maxFov=if west then 43 else 77
    return eye,eye+towards*((at-eye).Magnitude*(1-wide)+(pad-eye).Magnitude*wide),f+(maxFov-f)*wide
end
local function localShot(t,mode)
    local bRoot,b=F.pose("B",t)
    local sRoot,s=F.pose("S",t)
    local b,s=b.Position/3.5,s.Position/3.5
    local function fromB(dx,dy,dz,aim,f)
        return b+V(dx,dy,dz),b+y*aim,f
    end
    local function fromS(dx,dy,dz,aim,f)
        return s+V(dx,dy,dz),s+y*aim,f
    end
    local function yard()
        if t<162.4 then
            local u=E(t,156.1,162.4)
            return fromB(-99+9*u,143-35*u,33-60*u,-13,44)
        elseif t<164.72 then
            local u=E(t,162.4,164.72)
            return fromB(-12-3*u,-33+4*u,-18,-31,52)
        end
        local u=E(t,164.72,170)
        return V(-2954-6*u,66-21*u,1081-8*u),b-y*1.35,49+5*u
    end
    if mode==1 then
        if t>=156.1 then return yard() end
        local a=.46+.23*sin(t*.082)
        if t>=129 then
            local _,az=R.convoy(t)
            a=1.02+math.rad(57)*math.cos(az)
            if t>144.3 then return fromB(-49,122,89,-10,44) end
        end
        return fromB(102*sin(a),13+16*sin(.13*t),102*cos(a),-3,48)
    elseif mode==2 or mode==4 then
        return farShip(t,mode,sRoot,s)
    elseif mode==3 then
        if t<2 then return V(147,2.4,130),V(0,73,25),54
        elseif t>=191 then return groundPass(s,true)
        elseif t<20 then return groundPass(b:Lerp(s,.41*(1-E(t,18,20))))
        elseif t<82 then return groundPass(b)
        elseif t<134 then return V(124,4.75,89),V(14,49,24),52
        elseif t<170 then return V(151,2.6,95),V(0,76,27),55
        else return V(-255,4,134),V(0,80,26),43 end
    end
    if t<24 then
        local u=E(t,18,24)
        -- Let Ship leave the frame. Do not chase the growing midpoint
        -- between stages, which crops the engines during the boostback flip.
        local track=E(t,18.55,21.23)
        local target=b:Lerp(s,.412*(1-track))-bRoot.UpVector*(6*track)
        return b+side*(176+11*u)-dir*(64+24*u)+y*(21-58*u),target,54-15*u
    elseif t<30 then
        local u=E(t,24,30)
        return b+side*116+dir*(39+41*u)-y*(66-40*u),b,35
    elseif t<36.1 then
        local u=E(t,30,36.1)
        return s+side*(79+30*u)+y*(32-79*u)-dir*(80-127*u),s-sRoot.UpVector*11,44
    elseif t<44 then
        local u=E(t,36.1,44)
        return s+dir*(96+98*u)+side*(67+34*u)+y*(46+58*u),s-sRoot.UpVector*12,33+13*u
    elseif t<50 then
        return fromB(89,130-10*(t-44),101,-7,38)
    elseif t<56.2 then
        return fromB(-114,10-7*(t-50),144,-12,35)
    elseif t<61 then
        local u=E(t,56.2,61)
        return V(142,98,72),b:Lerp(V(0,95,13),.24+.07*u),55-9*u
    elseif t<67.65 then
        local u=E(t,61,67.65)
        return V(106+12*u,154-30*u,101-11*u),V(0,95+7*u,23),58-9*u
    elseif t<77 then
        return fromB(-78,39,103-2*(t-67.65),-1,43)
    elseif t<85 then
        return V(60-(t-77)*1.45,8.6,77),V(0,math.max(8,b.Y-33),31),36
    elseif t<97 then
        local p=R.convoy(t)
        return p+V(-35,26,52),p+V(0,4,0),40
    elseif t<101.7 then
        return V(-37,12.7,52),V(0,9,29),31
    elseif t<107.1 then
        return V(63,4.28,77),V(4,22,28),45
    elseif t<116.8 then
        local u=E(t,107,116.8)
        return V(49+33*u,120,97-34*u),b:Lerp(V(0,64,0),.26),50
    elseif t<122.7 then
        local u=E(t,116.8,122.7)
        return V(42+4*u,9-3*u,31-6*u),V(21,b.Y-37,14),46
    elseif t<129.9 then
        return V(71,86,69),V(13,64,7),39
    elseif t<134.7 then
        local u=E(t,129.9,134.7)
        return V(52+26*u,2.46,57),b-y*31,54
    elseif t<144.3 then
        local _,az=R.convoy(t)
        local rel=A(0,az*.55,0)
        return b+rel:VectorToWorldSpace(V(120,91,145)),b-y*9,38
    elseif t<170 then
        return yard()
    elseif t<198 then
        local u=E(t,191,198)
        return fromS(-106+57*u,43-55*u,83+25*u,0,37+5*u)
    elseif t<206 then
        local u=E(t,198,206)
        return fromS(61-107*u,70-65*u,104-29*u,0,39)
    elseif t<213.7 then
        local u=E(t,206,213.7)
        return fromS(-78-27*u,-36+52*u,71-49*u,-3,42)
    elseif t<221.82 then
        -- Stay on the illuminated side through the overshoot. A consistent
        -- screen direction makes the reversal and the thrust line legible.
        local u=E(t,213.7,221.82)
        return fromS(-131+9*u,26-54*u,-40+18*u,-8-5*u,42)
    elseif t<225.8 then
        return V(-96,67,110),s:Lerp(V(0,97,27),.12),39+7*E(t,222,225.8)
    elseif t<234.6 then
        local u=E(t,225.8,234.6)
        return V(-92+13*u,147-22*u,85),V(0,116+11*(1-u),25),49
    elseif t<242 then
        return V(-93,56,114),V(0,s.Y-18,17),45
    elseif t<249.78 then
        return V(64,102-(t-242)*3,52),V(0,90,24),44
    else
        return V(216,21,57),V(0,77,17),45
    end
end
function Cinema:draw(cam,t,st,debris,damage)
    local mode=st.cam
    local ride=mode==0 and st.rider
    local auto=mode==0 and not ride
    local free=mode==5
    local useShip=ride=="S" or (not ride and (mode==2 or mode==4 or mode==6 or (free and st.freeFocus=="S")))
    local deploy=mode==6 or (auto and ((t>=85 and t<94.25) or (t>=124.1 and t<129.62)))
    local space=F.recovery and not st.walk and R.hidden("S",t) and
        (useShip or deploy or (auto and ((t>=72.34 and t<76.53) or (t>=144.3 and t<156.1) or (t>=161.15 and t<166.24) or t>=170)))
    st.inOrbit=space==true
    st.focus=if space then "S" elseif ride then ride elseif useShip then "S" elseif mode==1 or free then "B" else nil
    local blend=0
    if F.recovery and not (st.walk or st.pause or st.menu) then
        if useShip then blend=W(t,42.92,43.97,44.08,45.31) end
        -- Keep the vehicle visible across the cut. Scale with playback
        -- speed so the transition lasts under a second even in slow motion.
        if useShip or auto then
            local delta=(t-R.orbitOut)/st.speed
            blend+=.38*W(delta,-.41,-.035,.035,.43)
        end
    end
    -- The renderer uploads a fresh set of planet textures on entry. Cover
    -- those first few frames with the cut between the two camera feeds.
    -- Use wall time for the reveal so a paused seek cannot leave it covered.
    local dip=0
    if auto and F.recovery and not st.walk and not (st.pause or st.menu or space) then
        for _,cut in {72.34,85,124.1,144.3,161.15,170} do
            if t<cut and t>cut-.36 then dip=E(t,cut-.36,cut-.02) break end
        end
    end
    if space then
        if not self.orbit:root() then
            self.entered=os.clock()
            self.orbitFrames=0
            self.blue=useShip and t<44.6
        end
        if self.entered then
            self.orbitFrames+=1
            local cover=1-E(os.clock()-self.entered,.2,.425)*E(self.orbitFrames,6,10)
            if self.blue then blend=math.max(blend,cover) else dip=math.max(dip,cover) end
            if cover<=0 then self.entered=nil end
        end
    else
        self.entered=nil
    end
    self.veil.BackgroundColor3=if dip>blend then RGB(5,10,17) else RGB(177,208,229)
    self.veil.BackgroundTransparency=1-math.max(blend,dip)
    if space then
        local phase,alt=R.space(t)
        local outside=mode==4 or deploy or free or (auto and (t<77 or t>=144.3 and t<178.45 or t>=185.7))
        self.orbit:draw(cam,phase,outside,alt,t,deploy,free)
        return
    end
    local upper=F.recovery and not st.walk and (useShip or (auto and (t>=30 and t<44 or t>=191 and t<213.7)))
    self.orbit:hide(upper,F.recovery and R.hidden("S",t))
    local night=if st.lighting==1 then 1 elseif st.lighting==2 then 0 elseif F.recovery and not st.walk then W(t,86.2,97.9,167.5,188.35) else 0
    self:daylight(night)
    if st.walk or free or ride then return end
    if not F.recovery and (mode==2 or mode==3) then
        -- Give the damage studies the same onboard and ground choices as
        -- recovery. A single-stage pass uses the stage present in the scene.
        local k=if F.graze or F.strike then F.kind else "S"
        if mode==2 and t>=F.hit[k] then
            Director.draw(cam,t,if k=="B" then 1 else 2,debris,damage)
        else
            local root,center=F.pose(k,math.min(t,F.hit[k]))
            local eye,focus,lens,up
            if mode==3 then
                eye,focus,lens=padTrack(center.Position/3.5)
                eye=V(eye.X,F.ground(eye.X*3.5,eye.Z*3.5)/3.5+2.6,eye.Z)
            else
                eye,focus,lens,up=farShip(t,2,root,center.Position/3.5)
            end
            cam.CFrame=CFrame.lookAt(eye*3.5,focus*3.5,up or y)
            cam.Focus=C(focus*3.5) cam.FieldOfView=lens
        end
    elseif not F.recovery or (mode==0 and t<18) then
        -- The original damage director uses channel 2 for the external Ship camera.
        if not F.recovery and mode==4 then mode=2 end
        Director.draw(cam,t,if mode==6 then 4 else mode,debris,damage)
    else
        local eye,focus,fov,up=localShot(t,if mode==6 then 4 else mode)
        cam.CFrame=CFrame.lookAt(eye*3.5,focus*3.5,up or y)
        cam.Focus=C(focus*3.5) cam.FieldOfView=fov
        if upper then self.orbit:backdrop(cam,t) end
    end
end
-- Added once, after the director, rider and free cameras have all settled.
-- No displacement is fed back to the mouse, subject, pan or inertial frame.
local gui=game:GetService("GuiService")
local function coupling(load,range)
    if load<=0 or range>=650 then return 0 end
    local fall=(1-E(range,310,650))/(1+(range/168)^2)
    return fall*(load/33)^.62
end
function Cinema:vibration(cam,st,t,b,bd,s,sd)
    if gui.ReducedMotionEnabled or (b<=0 and s<=0) then return 0 end
    local contact=math.min(1,coupling(b,bd)+coupling(s,sd))
    if contact<.0002 then return 0 end
    local strength=if st.cam==5 then .64 elseif st.rider then .77 else 1
    if st.inOrbit then strength*=.63 end
    -- The angular limit tracks vertical FOV so a telephoto shot does not
    -- amplify vibration. At most ~2 vertical pixels in a 1080p view.
    local px=contact*strength*.00185
    local scale=math.min(.00185,px*2*math.tan(math.rad(cam.FieldOfView*.5)))
    local function sample(seed)
        return math.clamp(math.noise(t*14.3,seed,3.57)*1.25+
            math.noise(t*27.2,seed,17.34)*.47,-1,1)
    end
    cam.CFrame*=A(scale*sample(1),scale*.71*sample(5),scale*.19*sample(9))
    return scale
end
return Cinema
