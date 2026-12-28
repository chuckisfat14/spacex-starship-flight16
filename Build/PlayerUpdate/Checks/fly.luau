-- Only for an isolated, muted Studio Play client after loading.
assert(game:GetService("RunService"):IsStudio() and game:GetService("RunService"):IsClient())
assert(game.PlaceId==0 and game.ReplicatedStorage:FindFirstChild("SilentTest") and game.SoundService["Flight 16 mix"].Volume==0)
assert(workspace.FlightPlayback:GetAttribute("Version")=="PublishHD-2")
local m=workspace.FlightPlayback
local u=game:GetService("UserInputService")
local v=u:CreateVirtualInput()
local pl=game.Players.LocalPlayer
local controls=pl.PlayerGui.Pad02.Film.Controls
local function hit(b,t)
    local p=b.AbsolutePosition+b.AbsoluteSize*.5+game:GetService('GuiService'):GetGuiInset()
    v:SendMousePosition(p)
    task.wait(.14)
    v:SendMouseButton(p,Enum.UserInputType.MouseButton1,true,0)
    task.wait(t or .107)
    v:SendMouseButton(p,Enum.UserInputType.MouseButton1,false,0)
    task.wait(.42)
    return m:GetAttribute("State")
end
local d={}
if m:GetAttribute("State")~='Walk' then
    m.Director:Fire('mode',8) task.wait(.25)
    d.explore=hit(controls.walk)
    if d.explore~="Walk" then return d end
end
d.fly=hit(controls.view)
if d.fly~="Fly" then return d end
local root=pl.Character.HumanoidRootPart
local cam=workspace.CurrentCamera
local function key(k,t)
    local from=root.Position local view=cam.CFrame
    v:SendKey(true,k,false)
    task.wait(t or .5)
    v:SendKey(false,k,false)
    task.wait(.3)
    local delta=root.Position-from
    return {delta:Dot(view.LookVector),delta:Dot(view.RightVector),delta.Y,(cam.CFrame.Position-view.Position).Magnitude}
end
d.up=key(Enum.KeyCode.Space,.9)
d.move=key(Enum.KeyCode.W,.6)
d.descent=key(Enum.KeyCode.LeftShift,.22)
d.lockAfterDown=tostring(u.MouseBehavior)
d.control=key(Enum.KeyCode.LeftControl,.19)
d.ret=hit(controls.view)
d.after=tostring(u.MouseBehavior)
if d.ret~="Walk" then return d end
task.wait(.45)
key(Enum.KeyCode.LeftShift,.14)
d.walkLock=tostring(u.MouseBehavior)
key(Enum.KeyCode.LeftShift,.14)
d.walkDefault=tostring(u.MouseBehavior)
d.again=hit(controls.view)
if d.again~="Fly" then return d end
key(Enum.KeyCode.Space,.9)
local pad=pl.PlayerGui.Pad02:FindFirstChild("FlyControls",true)
local a=root.Position
hit(pad.Fly4,.52)
d.tap=(root.Position-a):Dot(cam.CFrame.RightVector)
hit(pad.Fly7) d.speed=pad.Fly7.Text
local hold=root.Position
task.wait(.54) d.hover=(root.Position-hold).Magnitude
d.launch=hit(controls.walk)
d.off=root:FindFirstChild("FlyVelocity")==nil and root:FindFirstChild("FlyUpright")==nil and root:FindFirstChild("FlyCentre")==nil
key(Enum.KeyCode.Space,.1)
d.state=m:GetAttribute("State")
local p=m:GetAttribute("Playhead")
key(Enum.KeyCode.W,.13) key(Enum.KeyCode.K,.07)
d.respectsPause=(m:GetAttribute("Playhead")==p and m:GetAttribute("Instruments")==false)
return d
