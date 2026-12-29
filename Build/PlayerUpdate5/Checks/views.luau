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
local controls=pl.PlayerGui.Pad02.Film.Controls
local picker=controls.CameraMenu
local r={defects=0,samples=0,skipped=0,modes={}}
for _,mode in {1,2,3,4,5,8} do
    f("mode",mode) f("seek",if mode==2 or mode==3 then 25 elseif mode==8 then 216.55 else 17) f("pause")
    task.wait(.15)
    local count=0
    for i=0,4 do
        local available=not ((mode==2 and i==1) or (mode==3 and i==4))
        if picker["Angle"..i].Interactable~=available then r.defects+=1 end
        if not available then r.skipped+=1 continue end
        f("angle",i) task.wait(.12)
        local x=cam.CFrame.Position
        local y=cam.Focus.Position
        if not ((x-y).Magnitude>.1 and x.Magnitude<1e6 and math.abs(cam.CFrame.LookVector.Magnitude-1)<.0001 and state()=="Paused" and m:GetAttribute("Camera")==i) then r.defects+=1 end
        r.samples+=1 count+=1
    end
    r.modes[tostring(mode)]=count
end
f("mode",8) f("pause")
return r
