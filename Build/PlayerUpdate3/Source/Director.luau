local F=require(script.Parent.Flight)
local V=Vector3.new
local C=CFrame.new
local clamp=math.clamp
local ease=F.ease
local Camera={}
local track=require(script.Parent.Chase)
local lighting=game:GetService("Lighting")
local sea=Color3.fromRGB(171,218,236)
local sky=Color3.fromRGB(184,227,244)
local last
function Camera.haze(y)
    local k=ease(y,1320,3620)
    if last and math.abs(k-last)<.002 and (k==last or (k~=1 and k~=0)) then return end
    last=k
    lighting.FogStart=1080+670*k
    lighting.FogEnd=13700+7500*k
    lighting.FogColor=sea:Lerp(sky,k)
end
local function side(x,y,z) return F.bearing:VectorToWorldSpace(V(x,y,z)) end
local function mix(a,b,k) return a+(b-a)*k end
local function hit(kind,t)
    local h=F.hit[kind]
    local tt=math.min(t,h)
    local _,cf=F.pose(kind,tt)
    local p=F.contact[kind]
    local a=kind=="B" and 1 or -1
    local k=ease(t,h-.52,h+4.1)
    local elevation=math.max(0,h-t-1.35)
    local eye=p+side(274*a+math.sin((t-h)*.32)*94,16+k*92,438+k*120)
    local target=cf.Position:Lerp(p+V(0,62,0),ease(t,h-.32,h+1.85))
    local fly=ease(t,h+5,h+14)
    local fov=36+5*k+math.min(4,elevation)-4*fly
    -- Move across the debris footprint, down to the torn sheets in the final shot.
    eye=p+CFrame.Angles(0,-a*.83*fly,0):VectorToWorldSpace((eye-p)*(1-.42*fly))
    target-=V(0,39*fly,0)
    return eye,target,fov
end
function Camera.draw(cam,t,mode,debris,damage)
    local hb,hs=F.hit.B,F.hit.S
    local br,b,vel=F.pose("B",math.min(t,hb))
    local sr,u=F.pose("S",math.min(t,hs))
    local bp,up=b.Position,u.Position
    local midpoint=bp:Lerp(up,.428)
    local eye,at,fov,angle
    local phase=F.phase(t)
    local function shot(p,a,f) eye,at,fov=p,a,f end
    local ev=F.events[1]
    local dt=if ev then t-ev.time else -100
    local picked,point,lens
    if mode==4 then
        picked,point,lens=track(t,debris,damage)
        mode=0
    end
    if picked then
        shot(picked,point,lens)
    elseif mode==3 then
        -- Keep a little parallax and a fixed azimuth so the landing footprint stays readable.
        local k=if F.graze then F.kind elseif t<hs-4.1 then "B" else "S"
        local p=if k=="B" then bp else up
        local h=F.hit[k]
        if F.graze then
            local a=p:Lerp(ev and ev.point or p,.47)
            shot(a+V(112,325,79),a,38)
        elseif t<F.sep then
            local a=midpoint:Lerp(V(0,32,78),.27*(1-ease(t,1,5)))
            shot(a+side(145,768,260),a,49)
        elseif F.tower[k] and t>h-2.14 then
            local v=ease(t,h+.34,h+5.32)
            local a=p:Lerp(V(7,53,12),ease(t,h-.33,h+4.16))
            shot(a+V(-127,549+148*v,165-67*v),a,49+4*v)
        else
            local kick=ease(t,h-.33,h+3)
            local settle=ease(t,h+6,h+13)
            local a=p:Lerp(F.contact[k]+V(0,32,0),ease(t,h-.22,h+1.53))
            local reach=543+211*kick-288*settle
            shot(a+side(64,reach,159-113*kick+134*settle),a,43+8*kick)
        end
    elseif F.graze then
        local contact=if ev then ev.point else V(0,187,34)
        local obj=F.kind=="B" and bp or up
        local k=ease(dt,-2.8,-.49)*(1-ease(dt,1.51,5.74))
        local a=contact:Lerp(obj,.27*(1-k))
        if mode==1 then shot(contact+V(96,18,108),contact,39)
        elseif mode==2 then shot(contact+V(-320,164,329),a,49)
        elseif dt<2.27 then
            shot(contact+V(295-188*k,38-28*k,168-104*k),a,45-14*k)
        elseif dt<4.37 then
            local s=ease(dt,2.27,4.37)
            shot(V(-144-29*s,68+62*s,269+29*s),contact*V(1,.26+s*.43,1),52-4*s)
        else
            local s=ease(dt,4.37,8.27)
            shot(contact+V(-86-41*s,18-19*s,75+13*s),contact,32+7*s)
        end
    elseif ev and ev.collapse and dt>=-4.41 and (ev.kind=="S" or dt<9.28) then
        local obj=ev.kind=="B" and bp or up
        local flip=if ev.kind=="B" then -1 else 1
        local target=ev.point
        local pan=ease(dt,-.49,.23)
        local down=ease(dt,1.96,5.65)
        local dir=if mode==1 then V(-524,128,-407) elseif mode==2 then V(504,122,289) else V(523*flip,146,480)
        if dt< -1.31 then
            local s=ease(dt,-4.5,-1.31)
            shot(obj+V(363*flip,91+249*s,395+77*s),obj,42+4*s)
        elseif dt<-.32 then
            local pa=target:Lerp(obj,.49)
            local dist=math.max(471,1.22*((obj-target).Magnitude+240))
            shot(pa+(dir.Unit-V(0,.57,0)).Unit*dist,pa,46)
        elseif dt<.99 then
            local pa=target:Lerp(obj,.465*(1-pan))
            shot(target+dir*.66+V(0,dt*12,0),pa,43+6*pan)
        else
            local arc=CFrame.Angles(0,(dt-.99)*.071*flip,0)
            local a=V(0,261-226*down,8+9*down)
            local pass=ease(dt,6.6,13.8)
            shot(arc:VectorToWorldSpace(dir)*(1.18-.54*down-.16*pass)+V(0,75-33*down-45*pass,0),a,51-11*down)
        end
    elseif mode~=0 then
        local k=if mode==1 and t<hb+3 then "B" else "S"
        local a=k=="B" and bp or up
        local after=t-F.hit[k]
        if after>-.45 then shot(hit(k,t))
        else
            local target=(if t<F.sep then midpoint else a)
            local range=(if t<F.sep then 594 else 352)
            local q=.0067*t+.043
            shot(target+V(math.cos(q)*range,34,math.sin(q)*range+.31*range),target,49)
        end
    elseif t< -6.25 then
        local k=(t+10)/3.75
        shot(V(-639+33*k,217+45*k,-341-49*k),V(0,252,65),49-1.1*k)
    elseif t< -3 then
        local k=(t+6.25)/3.25
        shot(V(-75-6*k,22+6*k,188+7*k),V(0,24,116),36.5-3*k)
    elseif t<3.45 then
        local k=ease(t,-.7,3.45)
        shot(V(561+24*k,95+18*k,-472-22*k),V(2,231+56*k,79+24*k),43+2*k)
    elseif t<8.75 then
        local k=(t-3.45)/5.3
        shot(V(-470-160*k,24+93*k,484+88*k),midpoint-V(0,34,0),51-11*k)
    elseif t<12.35 then
        local k=(t-8.75)/3.6
        local mount=br:PointToWorldSpace(V(-25,194,-20))
        shot(mount,br:PointToWorldSpace(V(-29,-31,-26-36*k)),70)
        angle=-.105
    elseif t<16.48 then
        local k=(t-12.35)/4.13
        shot(midpoint+side(-477+155*k,-242+168*k,575+73*k),midpoint-V(0,48,0),48-6*k)
    elseif t<20.06 then
        local gap=math.max(0,t-F.sep)
        local k=(t-16.48)/3.58
        local seam=sr.Position:Lerp((br*C(0,253.05,0)).Position,.5)
        shot(seam+side(-209+99*k,10-62*k,241+46*k),seam,26+gap*6.4)
    elseif t<24.4 then
        local k=(t-20.06)/4.34
        local span=(bp-up).Magnitude
        shot(up+side(-385+212*k,48-250*k,566+53*k),up:Lerp(bp,.25-.238*k),47-8*k)
    elseif t<30.5 then
        local k=(t-24.4)/6.1
        local line=(up-bp).Unit
        if t<27.08 then
            shot(bp-line*(292+95*k)+side(152-54*k,0,44+88*k),bp:Lerp(up,.112-.064*k),44-2*k)
        else
            shot(up+line*(309+105*k)+side(-102-58*k,0,97-72*k),up:Lerp(bp,.152-.061*k),39-2*k)
        end
    elseif t<36.25 then
        local k=(t-30.5)/5.75
        shot(bp+side(-248+104*k,204+82*k,381-48*k),bp,42.4)
    elseif t<hb-3.55 then
        local k=(t-36.25)/(hb-3.55-36.25)
        shot(bp+side(279+80*k,-131+86*k,446-80*k),bp,35+2*k)
    elseif t<hb+4.02 then
        shot(hit('B',t))
    elseif t<hs-3.12 and not (F.strike and F.kind=="B") then
        local k=(t-hb-4.02)/(hs-3.12-hb-4.02)
        shot(up+side(214-76*k,385-98*k,289+21*k),up,31+2*k)
    else
        shot(hit("S",t))
    end
    -- Separation and debris impacts are distinct from engine vibration.
    local shake=0
    if t>=F.sep then shake+=.0031*math.exp(-(t-F.sep)*3) end
    for _,ht in pairs(F.hit) do
        if t>=ht then shake+=.0114*math.exp(-1.76*(t-ht)) end
    end
    if ev and dt>=0 then
        if ev.collapse then shake+=.0029*ease(dt,1,3)*(1-ease(dt,4.5,7.4))
        else shake+=.005*math.exp(-dt*3.6) end
    end
    if game:GetService("GuiService").ReducedMotionEnabled then shake=0 end
    local function tremor(n) return (math.noise(t*16,n,1)*1.3+math.noise(t*39,n,17)*.58)*shake end
    cam.CFrame=CFrame.lookAt(eye,at)*CFrame.Angles(tremor(1),tremor(2),tremor(3)*.46+(angle or 0))
    Camera.haze(eye.Y)
    cam.Focus=CFrame.new(at)
    cam.FieldOfView=fov
    return phase
end
return Camera
