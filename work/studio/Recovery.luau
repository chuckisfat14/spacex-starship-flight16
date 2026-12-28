--!optimize 2
-- A seekable compressed double recovery. The horizon and tower survey share
-- the same tangent frame: +X east, +Y above the apron, +Z south. Metres here.
local Orbit=require(script.Parent.Orbit)
local payload=require(script.Parent.Payload)
local road=require(script.Parent.Road)
local steering=require(script.Parent.RoadTime)
local C,V,A=CFrame.new,Vector3.new,CFrame.Angles
local sin,cos,pi,rad,deg,sqrt=math.sin,math.cos,math.pi,math.rad,math.deg,math.sqrt
local K,TAU,earth=3.5,2*pi,6371200
local Y,origin=Vector3.yAxis,V(0,0,33.5)
local bearing=A(0,-rad(12),0)
local dir,side=bearing.RightVector,bearing.ZVector
local R={
    boostCatch=64,shipCatch=232,orbitIn=44,orbitOut=191,away=170,finish=252,
    radius=earth,bearing=bearing, course=dir,base=origin,roadEnd=road[#road][1],
    pinB=64.70,pinS=38.55,deck=2.96,
}
local function ease(t,a,b)
    local x=math.clamp((t-a)/(b-a),0,1)
    return x*x*(3-2*x)
end
local function band(t,a,b,c,d)
    return ease(t,a,b)-ease(t,c,d)
end
R.ease=ease
R.band=band
-- Cubic Hermite positions and their analytic derivatives. Every camera and
-- vehicle queries the same clock, so pause, skip and reverse remain repeatable.
local function curve(keys,t)
    if t<=keys[1][1] then return keys[1][2],keys[1][3] end
    local start=2
    if #keys>28 then
        local l,h=1,#keys
        while h-l>1 do
            local j=(l+h)//2
            if keys[j][1]<t then l=j else h=j end
        end
        start=h
    end
    for i=start,#keys do
        local a,b=keys[i-1],keys[i]
        if t>b[1] then continue end
        local dt=b[1]-a[1]
        local x=(t-a[1])/dt
        local w=x*x*(3-2*x)
        return a[2]*(1-w)+b[2]*w+(a[3]*(x-1)+b[3]*x)*(x*(x-1)*dt),
            (b[2]-a[2])*(6*x*(1-x)/dt)+a[3]*((3*x-4)*x+1)+b[3]*(x*(3*x-2))
    end
    return keys[#keys][2],keys[#keys][3]
end
R.curve=curve

-- Twin transporter. Outbound yaw is the tangent of the same centreline used
-- by the two independent escort vehicles. The load stays level on the ramp.
local function point(s)
    local lo,hi=1,#road
    while hi-lo>1 do
        local m=math.floor((lo+hi)*.5)
        if road[m][1]<=s then lo=m else hi=m end
    end
    local a,b=road[lo],road[hi]
    local x=(s-a[1])/(b[1]-a[1])
    return V(a[2]+(b[2]-a[2])*x,a[4]+(b[4]-a[4])*x,a[3]+(b[3]-a[3])*x),a[5]+(b[5]-a[5])*x
end
function R.track(s,base)
    local h=base or 5.8
    local p,guide=point(s)
    local d=point(s+h)-point(s-h)
    local a=math.atan2(d.X,d.Z)
    a+=TAU*math.round((guide-a)/TAU)
    local slope=math.atan2(d.Y,sqrt(d.X*d.X+d.Z*d.Z))
    return p,a,slope
end
local pickup,roadYaw=R.track(0)
local loadYaw=math.atan2(pickup.X,pickup.Z-10.8)
R.loadYaw=loadYaw R.roadYaw=roadYaw
local miles={
    {85,111,0},{95,36,-7.5},{100,7,-3.75},{104,0,0},{129,0,0}
}
function R.station(t) return curve(if t<129 then miles else steering,t) end
function R.convoy(t)
    local s,rate=R.station(t)
    local p,a,slope=R.track(s)
    return p,a,slope,s,rate
end
function R.loadHeight(s)
    if s<28 or s>124 then return 0 end
    local p=point(s)
    return math.max(0,point(s-5.9).Y-p.Y,point(s+5.9).Y-p.Y)
end
local function swing(t)
    local u=ease(t,107,117)
    local yaw=loadYaw*u
    local r=22.7+(sqrt(pickup.X^2+(pickup.Z-10.8)^2)-22.7)*u
    return V(sin(yaw)*r,0,10.8+cos(yaw)*r),yaw
end
local function settle(t,hit)
    local dt=t-hit
    if dt<=0 then return 0 end
    -- Carry the incoming downward speed into compression. Rebound stays
    -- below the upper carriage stop, including the first four frames.
    local v=if hit==64 then 1.12 else .95
    return -.36*ease(dt,0,.54)-(v/9.8)*math.exp(-1.84*dt)*sin(dt*9.8)*(1-ease(dt,1.3,2.5))
end
local function seatB(t)
    local y=64.30+settle(t,64)
    y+=(3.70-y)*ease(t,69,83)
    y+=10.84*ease(t,101,107)
    y+=(pickup.Y+R.deck-14.54)*ease(t,117,122)
    return y
end
local function seatS(t)
    local y=93.45+settle(t,232)
    return y+(76-y)*ease(t,237,246)
end
-- Solve the two independent arm angles from the catch lugs, not from a
-- common carousel axis. Both contact references can be checked in Studio.
local function arms(p,yaw,k)
    local lug=p+A(0,yaw,0).RightVector*(k*4.82)
    local dx,dz=lug.X-k*5.65,lug.Z-10.8
    local ang=math.atan2(dx,dz)+math.asin(k*.83/sqrt(dx^2+dz^2))
    return k*deg(ang),dx*sin(ang)+dz*cos(ang)-22.7
end
function R.towerPose(t)
    local h=114.55+14.45*ease(t,10,34)
    if t>=64 then
        h=seatB(t)+R.pinB-1.64*ease(t,122.25,124.5)
        h+=(132-h)*ease(t,136,162)
    end
    if t>=232 then h=seatS(t)+R.pinS end
    local x,yaw=swing(t)
    local l,dl=arms(x,yaw,-1)
    local r,dr=arms(x,yaw,1)
    local open=1-ease(t,58.5,63.35)
    local reset=ease(t,126,133)
    local wide=1-ease(t,226,231.28)
    -- The loaded vehicle remains on the east side until the road clears.
    -- Open the inboard truss first and hold the outboard truss outside it.
    l=l+(34-l)*reset+34*open
    r=r+(122-r)*ease(t,124.15,127.85)+34*open
    r+=(34-r)*ease(t,133,140)
    l*=wide r*=wide
    local release=1-ease(t,123.8,130)
    dl*=release dr*=release
    local lock=band(t,63.7,65.5,122,123.7)+ease(t,231.75,233.7)
    local shoes=.32*(1-lock)
    local function sled(d)
        return math.clamp(4.70*lock+d, -6.73,9.4),math.clamp(3.00*lock-d,-.37,13.6)
    end
    local sl,pl=sled(dl)
    local sr,pr=sled(dr)
    return {height=h,left=l,right=r,railL=dl,railR=dr,shoeL=shoes,shoeR=shoes,
        sledL=sl,sledR=sr,pushL=pl,pushR=pr,
        swing=-103*band(t,0,1.47,245.9,249.1),retract=4*band(t,-.56,-.02,249.3,251.2)}
end
function R.mount(t)
    return ease(t,-.19,.48)-band(t,82.92,84.1,99.24,100.25),
        ease(t,-.75,-.04)-band(t,83.61,85.54,97.36,99.06)
end

-- Orbital arc in the tower's east/up/south geocentric tangent frame.
-- The accelerated lap is a visual edit, not a replay of 22.5 h of telemetry.
local lap={
    {44,.00032,.000024},{52,.0095,.0026},{68,.111,.0082},
    {122,.544,.00804},{163,.876,.00795},{175,.966,.0050},
    {183,.994,.00155},{191,.99972,.000020}
}
local heights={
    {44,14.8,.70},{51,65,9.5},{64,206,8.2},{71,250,3.2},{78,275,0},
    {163,275,0},{170,263,-4.4},{178,171,-15.5},{184,75,-13.6},{189,17.4,-6.6},{191,12.80,-.71},
}
-- Near the tangent-frame handoffs the lap clock is changing by a factor
-- of more than ten. Parameterise height by along-track position so both
-- velocity components accelerate together. The outer arc and its derivatives
-- are matched at both ends of each patch.
local function handoff(originKey,joinKey,sign)
    local a,b=lap[originKey],lap[joinKey]
    local h0,v0=curve(heights,a[1])
    local h1,v1=curve(heights,b[1])
    local p,q=sign*v0/a[3],sign*v1/b[3]
    local span=sign*(b[2]-a[2])
    local lo,hi=span*.02,span
    -- Solve a monotone exponential slope with the specified altitude gain.
    for _=1,34 do
        local k=(lo+hi)*.5
        local rise=q*span+(p-q)*(k-span/(math.exp(span/k)-1))
        if rise<h1-h0 then lo=k else hi=k end
    end
    local k=(lo+hi)*.5
    local b1=(p-q)/(1-math.exp(-span/k))
    local b0=p-b1
    return function(phase,dp)
        local x=sign*(phase-a[2])
        local f=math.exp(-x/k)
        return phase,h0+b0*x+b1*k*(1-f),dp,dp*sign*(b0+b1*f)
    end
end
local upLink=handoff(1,2,1)
local downLink=handoff(#lap,#lap-1,-1)
function R.space(t)
    local phase,dp=curve(lap,t)
    if t<52 then return upLink(phase,dp) elseif t>183 then return downLink(phase,dp) end
    local alt,dh=curve(heights,t)
    return phase,alt,dp,dh
end
function R.hidden(key,t)
    return key=="S" and t>=R.orbitIn and t<R.orbitOut
end
local function orbital(t)
    local phase,h,dp,dh=R.space(t)
    local a=phase*TAU
    local sn,cs=sin(a),cos(a)
    local forward=dir*cs-Y*sn
    local up=dir*sn+Y*cs
    local r=earth+h*1000
    -- Avoid subtracting nearly equal 6,371 km float vectors at the joins.
    local p=origin+dir*(r*sn)+Y*(cs*r-earth)
    local v=forward*(r*dp*TAU)+up*(dh*1000)
    local rot=CFrame.fromMatrix(Vector3.zero,forward,up,side)*Orbit.attitude(phase,t)
    return p,v,rot
end
R.orbital=orbital

-- The separation state is shared with Flight's first 18 s of powered ascent.
local b0,v0,tilt=nil,nil,nil
local booster,outbound,entry
local leave,velOut,rotOut=orbital(R.orbitIn)
local enter,velIn,rotIn=orbital(R.orbitOut)
local function polar(d,y,cross)
    return origin+dir*d+Y*y+side*(cross or 0)
end
local function rate(d,y,cross)
    return dir*d+Y*y+side*(cross or 0)
end
function R.initialize(p,v,q)
    b0=origin+bearing:VectorToWorldSpace(p-origin)
    v0=bearing:VectorToWorldSpace(v)
    tilt=deg(q)
    local ship0=b0+(dir*sin(q)+Y*cos(q))*62.2
    booster={
        {18,b0,v0},
        {22,polar(210,1310,4),rate(21,73,2)},
        {27,polar(245,1570,25),rate(-8,36,5)},
        {31,polar(190,1678,47),rate(-15,17,6)},
        {37,polar(109,1661,78),rate(-12,-23,4)},
        {43,polar(51,1325,92),rate(-7,-88,0)},
        {47,V(13,900,120),V(-3,-118,-3.2)},
        {52,V(4,442,95),V(-1.1,-65,-6.2)},
        {56,V(.5,232,69),V(-.32,-40,-7.5)},
        {59,V(-.4,144,45.3),V(-.12,-18,-7.1)},
        {61,V(-.31,115.2,35.62),V(.22,-9.6,-2.1)},
        {62.75,V(0,103.34,33.5),V(0,-3.4,0)},
        {64,V(0,100.45,33.5),V(0,-1.12,0)},
    }
    outbound={
        {18,ship0,v0},
        {22,polar(279.9,1620),rate(83.81,211.38)},
        {28,polar(1525,3601.5),rate(339.12,451.78)},
        {34,polar(4403.9,7040.5),rate(621.68,691.78)},
        {40,polar(8997.2,11671.8),rate(910.26,816.29)},
        {44,leave,velOut}
    }
    entry={
        {191,enter,velIn},
        -- A continuous-curvature deceleration through the WNW bank.
        -- Tangents agree at each knot through to the start of closure.
        {196,polar(-7269.6,9010.7,141.1),rate(736.66,-769.24,55.50)},
        {201,polar(-4076.7,5413.5,434.1),rate(542.61,-640.41,38.42)},
        {206,polar(-1841.8,2755.9,453.6),rate(349.58,-421.99,-21.71)},
        {210,polar(-752.2,1413.4,337),rate(197.40,-251.06,-30.69)},
        {214,V(-251,706,195),V(89.30,-111.22,-19.97)},
        {217,V(-64,459,119),V(36.92,-67.33,-20.96)},
        {220,V(-7,275,84),V(7.02,-50.47,-7.18)},
        {223,V(1.27,168,61.7),V(.26,-21.78,-7.6)},
        {226,V(.65,132.22,41.6),V(-.42,-5.2,-4.8)},
        {228.6,V(.06,123.22,33.77),V(-.08,-1.65,-.51)},
        {230,V(0,121.46,33.50),V(0,-1.15,0)},
        {232,V(0,119.50,33.50),V(0,-.95,0)},
    }
end
local flipB={{18,11.91,0},{19,5.75,-13},{21.15,-50.2,-31.5},{23,-103,-21},
    {24.74,-121.4,0},{27.32,-102,13.8},{31.8,-28,13.7},{36,2.5,.2},
    {42,-1.6,0},{51,1.2,0},{56,0,0}}
local function boostRot(t)
    local q=curve(flipB,t)+(tilt-11.91)*(1-ease(t,18,19))
    local climb=band(t,20,24,27,40)
    local steer=band(t,30,40,46,61.9)
    local roll=climb*rad(-15)+rad(2.4)*sin(.43*t)*steer
    local pitch=rad(q)
    local nudge=rad(-4.8*band(t,35,46,55,58)+8.5*band(t,55,59,59.3,62.8)-1.35*band(t,61.3,62.5,62.6,63.85))
    return A(nudge,0,0)*bearing*A(0,0,-pitch)*A(0,roll,0)*bearing:Inverse()
end
local function departRot(t)
    local lean=rad(tilt+(56-tilt)*ease(t,18.1,32))
    return (bearing*A(0,0,-lean)*bearing:Inverse()):Lerp(rotOut,ease(t,28,44))
end
local function entryRot(t)
    local aero=band(t,191,197,212,220)
    local pitch=rad(48+39*ease(t,191,207)+1.9*sin((t-201)*.43)*aero)
    local bank=rad((9*sin((t-190)*.37)+4)*aero)
    local yaw=rad(78-31*ease(t,200,213)-47*ease(t,213,220))
    local belly=A(0,yaw,0)*A(pitch,0,0)*A(0,bank,0)
    local burn=A(rad(-9.4*band(t,214,219.5,219.85,222.8)+
        4.7*band(t,220.12,223,223.4,228.8)-.6*band(t,227,228.6,229,230)),0,
        rad(10.3*band(t,215,219.3,219.6,222.9)-2.1*band(t,220.05,223,223.6,227)))
    return rotIn:Lerp(belly,ease(t,191,197.4)):Lerp(burn,ease(t,215,220.25))
end
local function carried(t)
    if t<122 then
        local x,yaw=swing(t)
        return x+Y*(seatB(t)+36.15),A(0,yaw,0)
    end
    local v,a,_,s=R.convoy(t)
    return v+Y*(R.deck+36.15+R.loadHeight(s)),A(0,a-roadYaw+loadYaw,0)
end
local function caught(t)
    return V(0,seatS(t)+26.05,33.50),CFrame.identity
end
function R.state(k,t)
    if k=="B" and t<64 then
        local p,v=curve(booster,t)
        return p,v,boostRot(t)
    elseif k=="S" and t<44 then
        local p,v=curve(outbound,t)
        return p,v,departRot(t)
    elseif k=="S" and t<191 then return orbital(t)
    elseif k=="S" and t<232 then
        local p,v=curve(entry,t)
        return p,v,entryRot(t)
    end
    local fn=k=="B" and carried or caught
    local p,rot=fn(t)
    local h=.02
    if k=="B" and t>=129 and t<170 then
        local _,rate=R.station(t)
        h=math.min(.02,.325/math.max(.1,rate))
    end
    local v=(fn(t+h)-fn(t-h))/(2*h)
    return p,v,rot
end
function R.pose(k,t)
    local p,v,rot=R.state(k,t)
    local c=C(p*K)*rot
    return c*C(0,-K*(if k=="B" then 36.15 else 26.05),0),c,v,p
end
function R.thrust(k,id,t)
    if k=="B" then
        if id>13 then return 0 end
        local boost=(if id<=3 then 1 else ease(t,20.13+(id%5)*.037,20.58+(id%5)*.037))*(1-ease(t,27.6,28.18))
        -- One centre relight was missed. The physical slot is illustrative.
        if id==1 then return boost end
        local final=id==2 or id==3 or id==4
        local land=ease(t,46.65+(id%4)*.055,47.15+(id%4)*.055)*(1-ease(t,
            if final then 63.90 else 53.1+(id%3)*.11,if final then 64.24 else 53.52+(id%3)*.11))
        local throttle=.96-.32*ease(t,49,53)+.29*ease(t,53,53.65)-.48*ease(t,54,60.25)
        return boost+land*throttle
    end
    if t<=44 then return ease(t,17.81+(id%3)*.035,18.17) end
    if t<191 then
        if t<68 then return 1-ease(t,67.72,68) end
        if id==5 then return band(t,73,73.35,75.25,75.6)+Orbit.thrust(R.space(t)) end
        return 0
    end
    if id<4 then return 0 end
    local close=if id==4 then 224 elseif id==6 then 231 else 232
    return band(t,214+(id-4)*.06,214.52,close-.15,close+.12)*(.97-.33*ease(t,217,224))
end
local cues={
    {18,"Hot staging"},{19.7,"Separation"},{20.2,"Boostback burn"},{28.2,"Booster coast"},{36,"Ship ascent"},
    {44,"Booster descent"},{46.65,"Landing burn"},{53.61,"Final approach"},{61,"Arms closing"},
    {64,"Super Heavy caught"},{69,"Lowering to mount"},{83,"Reconnecting booster"},{86,"Propellant offload"},
    {97.36,"Quick disconnect"},{101,"Lifting clear"},{107,"Moving to transporter"},
    {117,"Seating on stand"},{122,"Releasing booster"},{129,"Leaving Pad 2"},{139,"Transport to Starbase"},
    {158,"Production site"},{165,"Mega Bay 1"},{170,"Ship in orbit"},{178,"Atmospheric entry"},
    {191,"Return from WNW"},{201,"Guided descent"},{210,"Belly descent"},{214,"Landing burn"},
    {215,"Flip to vertical"},{220,"Tower approach"},{226,"Arms closing"},{232,"Starship caught"},
    {237,"Lowering to service"},{245.9,"Connecting Ship"},{251.2,"Double recovery complete"}
}
function R.phase(t)
    for i=#cues,1,-1 do if t>=cues[i][1] then return cues[i][2] end end
    return "Ascent"
end
R.released=payload.count
R.door=payload.open
function R.shipPhase(t)
    if t<44 then return "Powered ascent" elseif t<68 then return "Orbital ascent"
    elseif t<73 then return "Coasting" elseif t<75.6 then return "Insertion burn"
    elseif t<80 then return "Low Earth orbit" elseif t<85.8 then return "Opening payload bay"
    elseif t<126.4 then return "Starlink deploy" elseif t<129 then return "Closing payload bay"
    elseif t<159.8 then return "Retrograde turn"
    elseif Orbit.thrust(R.space(t))>.001 then return "Deorbit burn"
    elseif t<166.14 then return "Retrograde hold" elseif t<178 then return "Entry attitude"
    elseif t<191 then return "Atmospheric entry" else return R.phase(t) end
end
return R

