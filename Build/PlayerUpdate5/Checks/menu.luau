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
local controls=pl.PlayerGui.Pad02.Film.Controls
local menu=controls.CameraMenu
local r={angles={},bad=0,smallest=999,match=true}
local function click(b)
    local p=b.AbsolutePosition+b.AbsoluteSize*.5+game:GetService('GuiService'):GetGuiInset()
    v:SendMousePosition(p)
    task.wait(.053)
    v:SendMouseButton(p,Enum.UserInputType.MouseButton1,true,0)
    task.wait(.056)
    v:SendMouseButton(p,Enum.UserInputType.MouseButton1,false,0)
    task.wait(.155)
end
local function space()
    v:SendKey(true,Enum.KeyCode.Space,false) task.wait(.06)
    v:SendKey(false,Enum.KeyCode.Space,false) task.wait(.19)
end
local function check(parent)
    local d=controls.walk.AbsoluteSize
    local a={}
    for _,b in parent:GetChildren() do
        if not b:IsA('TextButton') or not b.Visible then continue end
        if b.AbsoluteSize~=d or not b.TextFits then r.bad+=1 end
        r.smallest=math.min(r.smallest,(b.AbsoluteSize.X-b.TextBounds.X)/2)
        table.insert(a,b)
    end
    table.sort(a,function(x,y)
        local p,q=x.AbsolutePosition,y.AbsolutePosition
        return p.Y<q.Y or (p.Y==q.Y and p.X<q.X)
    end)
    local list={}
    for i,b in a do
        if i>1 and i%3~=1 then
            local prev=a[i-1]
            if b.AbsolutePosition.Y~=prev.AbsolutePosition.Y or b.AbsolutePosition.X<=prev.AbsolutePosition.X+prev.AbsoluteSize.X then r.bad+=1 end
        end
        table.insert(list,b.Text)
    end
    return table.concat(list,' / ')
end
f("mode",8) f("seek",5) f("angle",0) f("lighting",0) f("sensors",false) f("map",false)
task.wait(.25)
r.play=check(controls)
r.size=tostring(controls.scenes.AbsoluteSize)
local red=controls.walk.TextColor3
local white=controls.scenes.TextColor3
local normal=controls.free.BackgroundColor3
local alpha=controls.free.BackgroundTransparency
local bus=game.SoundService["Flight 16 engines"]
local function audioToggle()
    local list={}
    for _=1,2 do
        click(controls.audio)
        table.insert(list,controls.audio.Text)
        if controls.audio.TextColor3~=white or bus.Output.Volume~=0 or mix.Volume~=0 then r.bad+=1 end
        if (controls.audio.Text=="Unmute")~=(bus.Mission.Volume==0) then r.bad+=1 end
    end
    return table.concat(list," / ")
end
r.sound=audioToggle()
click(controls.view)
r.open=menu.Visible
r.running=state()~="Paused" and state()~="Menu"
r.picker={}
local last=0
for i=0,4 do
    local b=menu["Angle"..i]
    local l=b:FindFirstChildWhichIsA("TextLabel")
    table.insert(r.picker,l.Text)
    if not l.TextFits or not b.Visible or b.AbsolutePosition.Y<=last then r.bad+=1 end
    last=b.AbsolutePosition.Y+b.AbsoluteSize.Y
end
r.fits=menu.AbsolutePosition.Y+menu.AbsoluteSize.Y<=cam.ViewportSize.Y
click(menu.Angle1)
space()
r.paused=state()
for _,i in {2,3,4,0} do
    click(controls.view)
    if not menu.Visible then r.bad+=1 break end
    click(menu["Angle"..i])
    if menu.Visible or m:GetAttribute('Camera')~=i or state()~="Paused" or controls.view.Text~="Camera" then r.bad+=1 end
    table.insert(r.angles,m:GetAttribute("Camera"))
end
click(controls.free)
r.free=check(controls)
r.noReset=controls:FindFirstChild("center")==nil
local view=cam.CFrame
f("framing",{67,34,6,Vector3.new(50,4,7)})
task.wait(.26)
r.moved=(cam.CFrame.Position-view.Position).Magnitude
click(controls.free) click(controls.free)
r.reset=(cam.CFrame.Position-view.Position).Magnitude
local target=m:GetAttribute("FreeTarget")
click(controls.target)
r.switched=target~=m:GetAttribute("FreeTarget")
click(controls.map)
r.selection=controls.free.TextColor3==controls.map.TextColor3 and controls.free.TextColor3~=white and controls.free.BackgroundColor3==normal and controls.free.BackgroundTransparency==alpha
click(controls.map)
click(controls.view)
r.inFree=menu.Visible
click(menu.Angle4)
r.fromFree=not menu.Visible and m:GetAttribute("Camera")==4 and controls.free.TextColor3==white and not controls.target.Visible
space()
r.resume=state()
click(controls.scenes)
r.scenes=controls.Index.Visible
click(controls.view)
r.switchMenu=not controls.Index.Visible and menu.Visible
click(controls.view)
click(controls.sensors) click(controls.map)
r.instrument=m:GetAttribute("Instruments") and m:GetAttribute("Map")
click(controls.view)
r.tucked=not m:GetAttribute("Instruments") and not m:GetAttribute("Map")
click(controls.view)
r.back=m:GetAttribute("Instruments") and m:GetAttribute("Map")
click(controls.sensors) click(controls.map)
click(controls.lighting) r.night=controls.lighting.Text
click(controls.lighting) r.day=controls.lighting.Text
click(controls.lighting)
click(controls.walk)
r.explore=check(controls)
r.red=red==controls.walk.TextColor3 and red.R>red.B*1.6
r.exploreSound=audioToggle()
click(controls.scenes)
r.places=controls.Index.Visible
click(controls.scenes)
click(controls.walk)
f("seek",6.2) f("pause") task.wait(.3)
click(controls.view)
return r
