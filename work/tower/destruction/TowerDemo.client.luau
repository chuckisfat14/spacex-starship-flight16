-- Optional tower-only test for a fresh place. The integrated launch place has its own controls.
-- Put this LocalScript under StarterPlayerScripts. Set Mode to 2, 3, 4 or 5.
local rs=game:GetService("ReplicatedStorage")
local run=game:GetService("RunService")
local kit=rs:WaitForChild("TowerKit")
local Flight=require(kit:WaitForChild("Flight"))
local Tower=require(kit:WaitForChild("MechazillaController"))
local Stock=require(kit:WaitForChild("TowerStock"))
local Damage=require(kit:WaitForChild("TowerDamage"))
local model=workspace:WaitForChild("Tower2")
local controller=Tower.new(model,CFrame.identity,{collisions="exterior"})
controller:pose({height=114.55,left=34,right=34,shoeL=.32,shoeR=.32,swing=-103,retract=4})
local stock=Stock.bind(kit:WaitForChild("Stock"),controller.level)
local damage=Damage.new({DF=stock},controller)
-- A fresh baseplate has no raised apron or flame trench. Set UsePad=true for the launch pad.
if script:GetAttribute("UsePad")~=true then Flight.ground=function() return 0 end end
local mode=script:GetAttribute("Mode") or 4
Flight.prepare(mode)
Flight.resolve(damage:scan())
local ev=assert(Flight.events[1],"Use mode 2/3 for a scrape or 4/5 for a strike")
local camera=workspace.CurrentCamera
local auto=script:GetAttribute("FrameCamera")~=false
if auto then camera.CameraType=Enum.CameraType.Scriptable camera.FieldOfView=47 end
local t=ev.time-3
local link
link=run.RenderStepped:Connect(function(dt)
    t+=math.min(dt,.1)
    damage:step(t)
    if auto then
        local age=t-ev.time
        if ev.collapse then
            local u=Flight.ease(age,1.4,7.6)
            local point=Vector3.new(-4,253-222*u,16)
            camera.CFrame=CFrame.lookAt(point+Vector3.new(117-232*u,107,692-407*u),point)
        else
            local target=ev.point
            local u=Flight.ease(age,.85,2.3)*(1-Flight.ease(age,5.2,7))
            local point=target:Lerp(Vector3.new(20,100,31),u)
            camera.CFrame=CFrame.lookAt(point+Vector3.new(28,18,74+241*u),point)
        end
    end
    if t>=ev.time+11 then
        link:Disconnect()
        if auto and camera.CameraSubject then camera.CameraType=Enum.CameraType.Custom end
    end
end)
