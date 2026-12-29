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
local v=game:GetService('UserInputService'):CreateVirtualInput()
local function toggle()
    for i=1,2 do
        v:SendKey(true,Enum.KeyCode.Space,false)
        task.wait(.04)
        v:SendKey(false,Enum.KeyCode.Space,false)
        if i==1 then task.wait(.06) end
    end
    task.wait(.39)
    return state()
end
local function bridge() return workspace:FindFirstChild("Temporary boarding gantry") end
f("mode",8) f("seek",-9) f("walk")
task.wait(.52)
local g=assert(bridge())
local report={lost=0,samples=0,catwalks=0,states={},disabled=true,restored=true}
local first=g:FindFirstChild('Catwalk',true)
for _,p in g:GetDescendants() do
    if p.Name=="Catwalk" and p.CanCollide and p.Transparency==0 then report.catwalks+=1 end
end
local listener=game:GetService("RunService").RenderStepped:Connect(function()
    report.samples+=1
    if g~=bridge() or not first:IsDescendantOf(workspace) or not first.CanCollide then report.lost+=1 end
end)
local function snap()
    local mode=toggle()
    table.insert(report.states,mode)
    local enabled=g["Service lift"]:FindFirstChildWhichIsA('ProximityPrompt',true).Enabled
    if mode=="Fly" and enabled then report.disabled=false end
    if mode=="Walk" and not enabled then report.restored=false end
end
snap()
if state()~="Fly" then listener:Disconnect() return report end
f("scenes") task.wait(.1) f("scenes") task.wait(.11)
f("choice",8) task.wait(.27)
report.village=bridge()==g
f("choice",1) task.wait(.24)
pl.Character:PivotTo(CFrame.new(38.5,46,91))
task.wait(.1)
snap() task.wait(.62)
report.floor=root.Position.Y
report.grounded=pl.Character.Humanoid.FloorMaterial.Name
snap() snap() task.wait(.38)
listener:Disconnect()
f("launch") task.wait(.36)
report.removedAtLaunch=bridge()==nil
f("mode",8) f("seek",-9) f("walk") task.wait(.34)
report.back=bridge()==g
snap()
report.visibleNow=bridge()==g and root:FindFirstChild("FlyVelocity")~=nil
return report
