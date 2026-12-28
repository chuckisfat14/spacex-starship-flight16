-- Run only in a local Studio Play client with the muted QA marker.
local m=workspace.FlightPlayback
local mix=game.SoundService["Flight 16 mix"]
assert(game:GetService("RunService"):IsStudio() and game:GetService("RunService"):IsClient())
assert(game.PlaceId==0 and game.ReplicatedStorage:FindFirstChild("SilentTest") and mix.Volume==0)
assert(m:GetAttribute("Version")=="PublishHD-3")
local function f(...) m.Director:Fire(...) end
local pl=game.Players.LocalPlayer
local root=pl.Character.HumanoidRootPart
local cam=workspace.CurrentCamera
local function state() return m:GetAttribute("State") end
local u=game:GetService("UserInputService")
local v=u:CreateVirtualInput()
local controls=pl.PlayerGui.Pad02.Film.Controls
local function click(b)
    local p=b.AbsolutePosition+b.AbsoluteSize*.5+game:GetService('GuiService'):GetGuiInset()
    v:SendMousePosition(p)
    task.wait(.1)
    v:SendMouseButton(p,Enum.UserInputType.MouseButton1,true,0)
    task.wait(.075)
    v:SendMouseButton(p,Enum.UserInputType.MouseButton1,false,0)
    task.wait(.27)
    return state()
end
local function key(k,t)
    v:SendKey(true,Enum.KeyCode[k],false)
    task.wait(t or .047)
    v:SendKey(false,Enum.KeyCode[k],false)
end
local function double()
    key("Space") task.wait(.067) key("Space") task.wait(.28)
    return state()
end
local function buttons()
    local hits={}
    for _,child in controls:GetChildren() do
        if child:IsA("TextButton") and child.Visible then
            table.insert(hits,child.Text)
            assert(child.TextFits,child.Name)
        end
    end
    table.sort(hits)
    return table.concat(hits,",")
end
f("mode",8) f("lighting",0) task.wait(.3)
local report={viewer=buttons()}
report.walk=click(controls.walk)
if report.walk~="Walk" then return report end
report.explore=buttons()
report.pad=pl.PlayerGui.Pad02:FindFirstChild("FlyControls",true)~=nil
report.open=click(controls.scenes)
report.menu=controls.Index.Visible
local a=root.Position
key("D",.45) task.wait(.1)
report.walkMotion=(root.Position-a).Magnitude
click(controls.scenes)
key("Space",.51) task.wait(.48)
report.single=state()
report.enter=double()
if report.enter~="Fly" then return report end
report.flight=buttons()
report.anchored=root.Anchored
report.mode=tostring(cam.CameraType)
report.body=cam.CameraSubject==pl.Character.Humanoid
report.openFlying=click(controls.scenes)
report.duringFly=controls.Index.Visible
local a=root.Position
local c=cam.CFrame.Position
-- Move away from the tower before exercising the pitch controls.
v:SendKey(true,Enum.KeyCode.S,false)
task.wait(.62)
report.speed=root.FlyVelocity.VectorVelocity.Magnitude
report.studSpeed=root.AssemblyLinearVelocity.Magnitude
v:SendKey(false,Enum.KeyCode.S,false)
task.wait(.45)
report.flyMotion=(root.Position-a).Magnitude
report.cameraMotion=(cam.CFrame.Position-c).Magnitude
local b=root.Position
key("Space",.5) task.wait(.43)
key("LeftControl",.32) task.wait(.23)
key("LeftShift",.22) task.wait(.2)
key("LeftShift",.1) task.wait(.18)
report.idleY=root.Position.Y-b.Y
report.hover=(root.Position-b).Magnitude
report.stillFly=state()
report.stillOpen=controls.Index.Visible
return report
