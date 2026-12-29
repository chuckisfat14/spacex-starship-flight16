-- Fire once on a muted local QA client, then read SilentTest.Descent.Value.
local run=game:GetService("RunService")
local m=workspace.FlightPlayback
local tag=game.ReplicatedStorage.SilentTest
assert(run:IsClient() and run:IsStudio() and game.PlaceId==0 and tag.Value)
assert(m:GetAttribute("Version")=="PublishHD-6" and game.SoundService["Flight 16 engines"].Output.Volume==0)
local out=tag:FindFirstChild("Descent") or Instance.new("StringValue")
out.Name="Descent" out.Value="" out.Parent=tag
local ship=workspace.Ship43
local veil=game.Players.LocalPlayer.PlayerGui["Atmospheric passage"]["High haze"]
local f=function(...) m.Director:Fire(...) end
f("mode",8) f("speed",1) f("angle",4) f("seek",185)
local r={frames=0,losses=0,haze=0,wrongScene=0,burnFrames=0,dropouts=0,missing=0}
local monitor=game.SoundService["Flight 16 engines"].Meter
local original={}
for _,p in ship:GetDescendants() do
    if p:IsA("MeshPart") then original[p]=p:FindFirstChildOfClass("SurfaceAppearance") end
end
local conn,prev
conn=run.Heartbeat:Connect(function()
    local t=m:GetAttribute("Playhead")
    if t<185 or (r.frames==0 and t>187) then return end
    r.frames+=1
    if ship.Parent~=workspace then r.losses+=1 end
    if t>188 then
        if (t>=191)==(workspace:FindFirstChild("Flight16Orbit")~=nil) then r.wrongScene+=1 end
        r.haze=math.max(r.haze,1-veil.BackgroundTransparency)
    end
    if t>215 and t<231 then
        r.burnFrames+=1
        if monitor.RmsLevel<.0001 then r.dropouts+=1 end
    end
    if math.floor(t*4)~=prev then
        prev=math.floor(t*4)
        for p,skin in original do
            if skin.Parent~=p or not p:IsDescendantOf(ship) then r.missing+=1 end
        end
    end
    if t>233 then
        conn:Disconnect()
        r.endTime=t
        out.Value=game.HttpService:JSONEncode(r)
        f("pause")
    end
end)
return "Descent running"

