-- Studio playtest helper, never inserted into a place.
-- Enter Explore on foot at Pad 2, then evaluate the chunk in the client.
-- Choose "B", "lift" or "stairs" with local route before this chunk.
local testRoute=route or "lift"
local run=game:GetService("RunService")
assert(run:IsStudio() and run:IsClient())
local player=game:GetService("Players").LocalPlayer
local m=workspace.FlightPlayback
assert(m:GetAttribute("State")=="Walk" and m:GetAttribute("Location")=="Pad 2","Start on foot at Pad 2")
local ch=player.Character
local root=ch.HumanoidRootPart
local h=ch.Humanoid
local V,Y=Vector3.new,Vector3.yAxis
local bind="Test boarding access"
local function near(target,distance)
    return ((root.Position-target)*V(1,0,1)).Magnitude<distance
end
assert(near(V(0,0,199),5),"Reset the Pad 2 walk spawn")
local promptSeen={}
local shown=game:GetService("ProximityPromptService").PromptShown:Connect(function(prompt)
    if prompt.Name=="Board" and prompt.Style==Enum.ProximityPromptStyle.Default then
        promptSeen[prompt]=true
        m:SetAttribute("WalkQANativeShown",prompt.ActionText)
    end
end)
local i=0
local function move(x,z)
    local goal=V(x,0,z)
    i+=1
    m:SetAttribute("WalkQAStep",i)
    local start=os.clock()
    local limit=(goal-root.Position*V(1,0,1)).Magnitude/13+2.8
    run:BindToRenderStep(bind,Enum.RenderPriority.Input.Value+8,function()
        local delta=(goal-root.Position)*V(1,0,1)
        h:Move(if delta.Magnitude<.188 then Vector3.zero else delta.Unit,false)
    end)
    repeat
        run.Heartbeat:Wait()
        assert(os.clock()-start<limit,"Path obstructed at "..tostring(root.Position).." moving towards "..tostring(goal))
    until near(goal,.694)
    run:UnbindFromRenderStep(bind)
    h:Move(Vector3.zero,false)
end
local function activate(action)
    task.wait(.25)
    local closest,dist=nil,math.huge
    local parent=if action=="Ride lift" then workspace["Temporary boarding gantry"]
        elseif testRoute=="B" then workspace.Booster23.PrimaryPart else workspace.Ship43.PrimaryPart
    for _,p in parent:GetDescendants() do
        if not p:IsA("ProximityPrompt") or p.ActionText~=action or not p.Enabled then continue end
        local here=if p.Parent:IsA("Attachment") then p.Parent.WorldPosition else p.Parent.Position
        local delta=(here-root.Position).Magnitude
        if delta<dist then dist=delta closest=p end
    end
    assert(closest and dist<closest.MaxActivationDistance,"No prompt at "..tostring(root.Position))
    assert(closest.Style==Enum.ProximityPromptStyle.Default,"Custom prompt")
    assert(closest.KeyboardKeyCode==Enum.KeyCode.E and closest.HoldDuration>0,"Hold-E prompt")
    assert(not player.PlayerGui:FindFirstChild("Boarding"),"Old prompt widget")
    m:SetAttribute("WalkQAPrompt",closest.ObjectText)
    if action=="Attach" and promptSeen[closest] then m:SetAttribute("WalkQANativeAttach",true) end
    closest:InputHoldBegin()
    task.wait(closest.HoldDuration+.24)
    closest:InputHoldEnd()
end
local function path()
    move(0,149.5)
    if testRoute=="B" then
        move(0,138.5)
    else
        move(38.5,149.5)
        move(38.5,19)
        if testRoute=="stairs" then
            for n=1,12 do
                move(38.5,19)
                move(38.5,-10)
                move(47.5,-10)
                move(47.5,19)
            end
        else
            move(58,19)
            activate("Ride lift")
            local start=os.clock()
            repeat
                task.wait(.1)
                assert(os.clock()-start<10.5,"Lift stalled at "..tostring(root.Position))
            until root.Position.Y>285 and not root.Anchored
            move(47.5,19)
        end
        move(47.5,134.25)
        move(12.75,134.25)
    end
    m:SetAttribute("WalkQADock",root.Position)
    activate("Attach")
    assert(m:GetAttribute("RiderStage")==(if testRoute=="B" then "B" else "S"),"Prompt failed to attach")
    assert(m:GetAttribute("State")=="Walk" and m:GetAttribute("RiderWaiting"),"Expected prelaunch walk mode")
    assert(m:GetAttribute("RiderState")=="Ragdoll" and m:GetAttribute("RiderSockets")==5,"Prelaunch physics")
    local time=m:GetAttribute("Time")
    local torso=workspace["Tethered R6"].Torso
    local start=torso.Position
    task.wait(.65)
    assert((torso.Position-start).Magnitude>.01,"Ragdoll did not move")
    assert(m:GetAttribute("Time")==time and time<0,"Clock advanced on attachment")
    m:SetAttribute("WalkQAPrelaunch",true)
    activate("Detach")
    task.wait(.32)
    assert(not m:GetAttribute("RiderStage") and not root.Anchored and h.WalkSpeed>0 and not h.PlatformStand,"Failed to restore walking")
    assert((root.Position-m:GetAttribute("WalkQADock")).Magnitude<4,"Lost the gangway")
    m:SetAttribute("WalkQARelease",true)
    activate("Attach")
    local display=assert(workspace:FindFirstChild("Tethered R6"),"Missing ride avatar")
    local line=assert(display:FindFirstChild("Rope"),"Missing black line")
    local vehicle=if testRoute=="B" then workspace.Booster23 else workspace.Ship43
    assert(line.Attachment0.Parent==vehicle.PrimaryPart and line.Attachment1.Parent==display.Torso,"Rope endpoints")
    for _,key in line.Color.Keypoints do assert(key.Value==Color3.new(0,0,0),"Rope colour") end
    assert(not display:FindFirstChild("FlightSuit"),"Unexpected suit")
    assert(display.Humanoid.RigType==Enum.HumanoidRigType.R6,"Wrong displayed rig")
    assert(#display.Humanoid:GetAccessories()==#h:GetAccessories(),"Mismatched accessories")
    for _,class in {"Shirt","Pants","ShirtGraphic"} do
        local original=ch:FindFirstChildOfClass(class)
        assert(not original or display:FindFirstChildOfClass(class),"Missing "..class)
    end
    m:SetAttribute("WalkQARope","Black, original hull to torso")
    m:SetAttribute("WalkQARideAccessories",#display.Humanoid:GetAccessories())
    local constraint=workspace["R6 frame"]["Safety line"]
    m.Director:Fire("launch")
    task.wait(.4)
    assert(not m:GetAttribute("RiderWaiting") and m:GetAttribute("Time")>time,"Launch action failed")
    assert(constraint.Parent and constraint.Enabled and display.Parent and m:GetAttribute("RiderSockets")==5,"Launch reset ragdoll")
end
m:SetAttribute("WalkQA","Moving")
m:SetAttribute("WalkQAPrompt",nil)
m:SetAttribute("WalkQADock",nil)
m:SetAttribute("WalkQARope",nil)
m:SetAttribute("WalkQARideAccessories",nil)
m:SetAttribute("WalkQARelease",nil)
m:SetAttribute("WalkQAPrelaunch",nil)
m:SetAttribute("WalkQANativeAttach",nil)
m:SetAttribute("WalkQANativeShown",nil)
task.defer(function()
    local ok,msg=pcall(path)
    shown:Disconnect()
    run:UnbindFromRenderStep(bind)
    h:Move(Vector3.zero,false)
    m:SetAttribute("WalkQA",if ok then "Passed" else tostring(msg))
end)
return "Started "..testRoute..". Check FlightPlayback.WalkQA and WalkQAStep attributes."
