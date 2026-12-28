-- Only for an isolated, muted Studio Play client after loading.
assert(game:GetService("RunService"):IsStudio() and game:GetService("RunService"):IsClient())
assert(game.PlaceId==0 and game.ReplicatedStorage:FindFirstChild("SilentTest") and game.SoundService["Flight 16 mix"].Volume==0)
assert(workspace.FlightPlayback:GetAttribute("Version")=="PublishHD-2")
local m=workspace.FlightPlayback
local function f(...) m.Director:Fire(...) end
f("mode",8) f("lighting",2) f("hide")
local flares,clouds={},{}
for _,x in workspace:GetDescendants() do
    if x:IsA("Beam") then
        if x.Name=="Nozzle flow" then table.insert(flares,x) end
        if x.Attachment0 and x.Attachment0.Name=="Recovery cloud" then table.insert(clouds,x) end
    end
end
local out={nozzles=#flares,sheets=#clouds,rows={}}
for _,t in {-4,1.5,5.7,12,18.95,23,48.42,55,65,217,235,2.63} do
    f("seek",t) f("pause")
    task.wait(.23)
    local n,s,c=0,0,0
    for _,x in flares do
        if x.Enabled then
            n+=1
            if x.Attachment0 and x.Attachment1 and x.Width0>0 and x.Width1>0 and (x.Attachment0.WorldPosition-x.Attachment1.WorldPosition).Magnitude>0 then c+=1 end
        end
    end
    for _,x in clouds do if x.Enabled then s+=1 end end
    table.insert(out.rows,{t=t,flow=n,valid=c,spray=s,shake=m:GetAttribute("ShakeLimit")})
end
return out
