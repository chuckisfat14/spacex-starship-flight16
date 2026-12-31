-- Run with a muted local client. Use the same camera controls as the viewer.
local rs,run=game:GetService("ReplicatedStorage"),game:GetService("RunService")
local m=workspace.FlightPlayback
assert(run:IsStudio() and run:IsClient() and game.PlaceId==0 and rs.SilentTest.Value)
assert(m:GetAttribute("Version")=="PublishHD-7.1" and game.SoundService["Flight 16 mix"].Volume==0)
local L,R=game.Lighting,require(rs.Recovery)
local cam=workspace.CurrentCamera
local out={surface=0,orbit=0,air=0,issues={},nearMetres=300,farMetres=2400}
local function f(...) m.Director:Fire(...) end
local function check(ok,label)
    if not ok then table.insert(out.issues,label.." @ "..tostring(m:GetAttribute("Playhead"))) end
end
local function settings(start,finish,color)
    check(math.abs(L.FogStart-start)<.01,"Start "..L.FogStart)
    check(math.abs(L.FogEnd-finish)<.01,"End "..L.FogEnd)
    local v=L.FogColor
    check(math.max(math.abs(v.R-color.R),math.abs(v.G-color.G),math.abs(v.B-color.B))<.0001,"Tint "..tostring(v))
end
local function seek(t,view)
    f("seek",t) f("angle",view) f("pause")
    task.wait(.24)
end
local function ground(dark)
    check(not m:GetAttribute("OrbitView") and cam.CFrame.Y<1320,"Ground view")
    settings(1050,8400,if dark then Color3.fromRGB(34,36,55) else Color3.fromRGB(169,213,229))
    out.surface+=1
end
f("mode",8) f("lighting",2)
seek(-5,3) ground(false)
f("lighting",1) task.wait(.2) ground(true)
f("lighting",2) task.wait(.2) ground(false)
seek(30,4)
check(cam.CFrame.Y>1514*3.5,"High air")
settings(1750,21200,Color3.fromRGB(184,227,244))
out.air+=1
-- Change the camera height without moving the vehicle.
seek(14,1) f("free") task.wait(.24)
local function pan(dy,steps)
    f("framing",{0,dy,steps}) task.wait(.22)
    local y=cam.CFrame.Y
    local lift=R.ease(y,1320,3620)
    check(m:GetAttribute("Camera")==5 and m:GetAttribute("CloudMist")==0,"Free camera")
    settings(1050+700*lift,8400+12800*lift,Color3.fromRGB(169,213,229):Lerp(Color3.fromRGB(184,227,244),lift))
    out.air+=1
    return L.FogEnd
end
out.peakPan=pan(190,-15)
out.highPan=pan(0,11)
out.lowPan=pan(-350,4)
check(out.peakPan==21200 and out.highPan<out.peakPan,"Above deck to lower air")
check(out.highPan-out.lowPan>3000,"Fog did not follow camera")
for _,p in {{45,4},{67.6,4},{104,4},{107,4,true},{157,2},{187,4},{190.2,4}} do
    seek(p[1],p[2])
    if p[3] then f("free") task.wait(.26) check(m:GetAttribute("Camera")==5,"Free orbit") end
    local _,km=R.space(p[1])
    local k=1-R.ease(km,13,82)
    check(m:GetAttribute("OrbitView") and m:GetAttribute("CloudMist")==0,"Orbit view")
    settings(4900-4575*k,6250-4760*k,Color3.fromRGB(3,5,10):Lerp(Color3.fromRGB(130,176,216),k))
    out.orbit+=1
    f("angle",3) task.wait(.21) ground(false)
end
f("lighting",0)
seek(103,3) ground(true)
seek(221,3) ground(false)
seek(104,4) f("walk") task.wait(.55) ground(false)
check(m:GetAttribute("State")=="Walk","Explore")
return game.HttpService:JSONEncode(out)
