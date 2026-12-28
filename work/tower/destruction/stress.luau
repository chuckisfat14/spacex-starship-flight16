local dummy=setmetatable({},Damage)
local C,A=CFrame.new,CFrame.Angles
local function line(kind,name,a,b,velocity,must)
    local dt=(b.Position-a.Position).Magnitude/velocity/3.5
    local hit=dummy:sweep(kind,a,b,0,dt)
    if must==false then assert(not hit,name) return end
    assert(hit,kind.." "..name)
    assert(hit.collapse==(velocity>=40),name)
    assert(math.abs(hit.speed-velocity)<.001,name)
    print(kind,name,hit.surface,hit.cell,hit.speed,hit.point)
    return hit
end
for _,kind in ipairs({"S","B"}) do
    local length=if kind=="S" then 182.35 else 253.05
    local facing=A(-math.pi*.5,0,0)
    local function z(x,y,p) return C(x,y,length+p)*facing end
    local function x(p,y,u) return C(length+p,y,u)*A(0,0,math.pi*.5) end
    line(kind,"zoom",z(0,160,1000),z(0,160,-1000),7500)
    local graze=line(kind,"slow",z(0,158,165),z(0,158,-40),7)
    local fast=line(kind,"fast",z(0,158,165),z(0,158,-40),175)
    assert((graze.point-fast.point).Magnitude<.0001)
    line(kind,"under",z(0,190,165),z(0,190,-40),39.98)
    line(kind,"over",z(0,190,165),z(0,190,-40),40.02)
    line(kind,"whisper",z(0,190,165),z(0,190,-40),.55,false)
    line(kind,"right",x(250,393,103),x(0,393,103),13)
    line(kind,"left",z(-54,395,255),z(-54,395,15),22)
    line(kind,"base",z(2,15,150),z(2,15,-10),19)
    line(kind,"head",z(4,502,180),z(4,502,-30),29)
    line(kind,"SQD",z(-100,273,170),z(-100,273,-40),9)
    line(kind,"miss",z(-220,370,290),z(-220,370,-340),130,false)
    line(kind,"high",z(4,553,290),z(4,553,-340),160,false)
    line(kind,"open",z(0,390,210),z(0,390,77),23,false)
    local c=C(0,182,125)
    local p=c*A(-.15,0,0)
    local q=c*A(-3.04,0,0)
    local e=dummy:sweep(kind,p,q,0,.8)
    assert(e and e.time>0 and e.time<.78,"rot")
    print(kind,"pure rotation",e.cell,e.time,e.speed,e.point)
end
print("SWEEP PASS")
