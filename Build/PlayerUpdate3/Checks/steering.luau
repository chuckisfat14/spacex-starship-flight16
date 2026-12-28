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
local r={}
f("mode",8) f("walk") task.wait(.33)
r.enter=double()
if r.enter~="Fly" then return r end
-- Open air outside Pad 2, safely above the buildings.
pl.Character:PivotTo(CFrame.new(680,1160,1550))
task.wait(.39)
local function aim(degrees)
    local angle=math.rad(degrees)
    local target=root.Position+Vector3.new(0,1.6,0)
    local direction=Vector3.new(math.cos(angle),math.sin(angle),0)
    cam.Focus=CFrame.new(target)
    cam.CFrame=CFrame.lookAt(target-direction*15,target)
    task.wait(.27)
    local a=root.Position local look=cam.CFrame.LookVector
    v:SendKey(true,Enum.KeyCode.W,false)
    task.wait(.52)
    local axis=root.FlyVelocity.VectorVelocity
    local facing=cam.CFrame.LookVector
    v:SendKey(false,Enum.KeyCode.W,false)
    task.wait(.39)
    local delta=root.Position-a
    return {vertical=delta.Y,camY=look.Y,align=axis.Unit:Dot(facing),travel=delta.Magnitude,speed=axis.Magnitude}
end
r.up=aim(49)
r.down=aim(-55)
r.flat=aim(0)
local a=root.Position
v:SendKey(true,Enum.KeyCode.W,false)
v:SendKey(true,Enum.KeyCode.D,false)
task.wait(.55)
r.diagonal=root.FlyVelocity.VectorVelocity.Magnitude
v:SendKey(false,Enum.KeyCode.W,false)
v:SendKey(false,Enum.KeyCode.D,false)
task.wait(.49)
r.stop=double()
r.gone=not (root:FindFirstChild("FlyVelocity") or root:FindFirstChild("FlyUpright") or root:FindFirstChild("FlyCentre"))
r.falling=root.AssemblyLinearVelocity.Y
r.back=double()
r.launch=click(controls.walk)
r.viewer=buttons()
r.afterLaunch=root:FindFirstChild("FlyVelocity")==nil
key("Space") task.wait(.24)
r.pause=state()
key("Space") task.wait(.21)
r.resume=state()
return r
