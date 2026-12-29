-- Run only in a local Studio Play client with the muted QA marker.
local m=workspace.FlightPlayback
local mix=game.SoundService["Flight 16 mix"]
assert(game:GetService("RunService"):IsStudio() and game:GetService("RunService"):IsClient())
assert(game.PlaceId==0 and game.ReplicatedStorage:FindFirstChild("SilentTest") and mix.Volume==0)
assert(m:GetAttribute("Version")=="PublishHD-5")
local function f(...) m.Director:Fire(...) end
local pl=game.Players.LocalPlayer
local root=pl.Character.HumanoidRootPart
local cam=workspace.CurrentCamera
local function state() return m:GetAttribute("State") end
-- Start once in Studio. Read the JSON result from SilentTest.RunResult
-- after the simulation reaches Complete, then stop the local Play client.
local http=game:GetService("HttpService")
local bus=game.SoundService["Flight 16 engines"]
local flag=game.ReplicatedStorage.SilentTest
assert(bus.Output.Volume==0)
f("mode",8) f("lighting",0) f("map",false) f("sensors",false) f("angle",0) f("speed",1) f("seek",-10)
local side=workspace:WaitForChild("Ship43",4).Origin
assert(not flag:FindFirstChild("RunResult"))
local result=Instance.new("StringValue")
result.Name="RunResult" result.Parent=flag
local right=side["S43 vent R"]["Pressure jet"]
local left=side["S43 vent L"]["Pressure jet"]
local record={frames=0,skips=0,leaks=0,early=0,air=0,active=0,gaps=0,maxLevel=0,orbit=0,checkpoints={},frozen=0,visibility=0,defects=0}
local times={-9.5,-1,1,8.5,16.5,18.5,19.2,27,45,58,64.1,82,91,117,141,155,170,185,191,206,213.8,214.75,216.55,217.9,221.55,224.28,228,230,231.3,232.25,234,245,251.9}
local started=os.clock()
local previous=nil
local i=1
local link
link=game:GetService("RunService").Heartbeat:Connect(function()
    local t=m:GetAttribute("Playhead")
    if not t or (previous==nil and t>-8) then return end
    if not previous then record.start=t end
    if previous and (t<previous or t>previous+.103) then record.skips+=1 end
    if previous==t then record.frozen+=1 end
    previous=t
    record.frames+=1
    if bus.Output.Volume~=0 or mix.Volume~=0 or math.abs(cam.CFrame.LookVector.Magnitude-1)>.0001 then record.defects+=1 end
    local rms=bus.Meter.RmsLevel
    local peak=bus.Meter.PeakLevel
    record.maxLevel=math.max(record.maxLevel,peak)
    if t>=91 and t<=116 and m:GetAttribute("OrbitView") then
        record.orbit+=1
        if peak>.001 then record.leaks+=1 end
    end
    if (t>-.8 and t<16.2) or (t>215 and t<231.6) then
        record.air+=1
        if rms<.0001 then record.gaps+=1 end
    end
    if right.Enabled or left.Enabled then
        record.firstVent=record.firstVent or t
        record.lastVent=t
        record.active+=1
        if t<214.09 or t>231.16 then record.early+=1 end
        if select(2,cam:WorldToViewportPoint(right.Attachment0.WorldPosition)) then record.visibility+=1 end
    end
    if times[i] and t>=times[i] then
        table.insert(record.checkpoints,{t=t,phase=state(),deployed=m:GetAttribute("Released"),
            B=m:GetAttribute("EngineB"),S=m:GetAttribute("EngineS"),orbit=m:GetAttribute("OrbitView"),
            controls=m:GetAttribute("Camera"),vent=right.Enabled,rms=rms})
        i+=1
    end
    if state()=="Complete" or os.clock()-started>375 then
        link:Disconnect()
        record.final=state() record.playhead=t
        record.elapsed=os.clock()-started
        record.deployed=m:GetAttribute("Released")
        result.Value=http:JSONEncode(record)
    end
end)
return "Full replay started"
