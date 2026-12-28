-- Studio-only observer for Roblox's built-in R6 Animate controller.
-- No track is loaded, played, stopped or modified here.
local w=workspace.FlightPlayback
local run=game:GetService("RunService")
local player=game.Players.LocalPlayer
local ch=player.Character
local h=ch.Humanoid
local root=ch.HumanoidRootPart
local animator=h.Animator
local stock=ch:FindFirstChild("Animate")
local result={rig=h.RigType.Name,defaultController=stock~=nil and stock:IsA("LocalScript") and stock.Enabled,clips={},states={}}
local walks={}
local function observe(phase)
    local list=result.clips[phase] or {}
    local states=result.states[phase] or {}
    local state=h:GetState().Name
    if not table.find(states,state) then table.insert(states,state) end
    result.states[phase]=states
    for _,t in animator:GetPlayingAnimationTracks() do
        local a=t.Animation
        if not a or not t.IsPlaying or t.WeightCurrent<.1 then continue end
        local key=a.Name
        list[key]=a.AnimationId
    end
    result.clips[phase]=list
end
local function record(phase,duration,move,jump)
    local from=os.clock()
    local origin=root.Position
    if move or jump then
        run:BindToRenderStep("StockMotionQA",Enum.RenderPriority.Input.Value+8,function()
            if jump and os.clock()-from < .058 then h.Jump=true end
            if move then h:Move(move,false) end
        end)
    end
    repeat run.Heartbeat:Wait() observe(phase) until os.clock()-from>duration
    if move or jump then run:UnbindFromRenderStep("StockMotionQA") end
    if move then h:Move(Vector3.zero,false) end
    return (root.Position-origin).Magnitude
end
record('idle',.41)
result.travelStuds=record('walking',.63,Vector3.new(0,0,-1))
task.wait(.3)
record('jump',1.23,nil,true)
task.wait(.18)
local function anchor()
    local p=assert(workspace.Booster23.PrimaryPart:FindFirstChild('Board',true))
    assert(p.Style==Enum.ProximityPromptStyle.Default and p.Enabled)
    p:InputHoldBegin() task.wait(p.HoldDuration+.18) p:InputHoldEnd()
end
w.RiderTest:Fire('B',true)
task.wait(.84)
anchor()
result.inTether={waiting=w:GetAttribute("RiderWaiting"),state=w:GetAttribute("RiderState"),sockets=w:GetAttribute("RiderSockets")}
task.wait(.35)
anchor()
task.wait(.42)
result.restored=not w:GetAttribute("RiderStage") and h.EvaluateStateMachine and not h.PlatformStand and not root.Anchored and h.AutoRotate
result.sameController=animator==h.Animator and ch:FindFirstChild('Animate')==stock
result.activeMotors=0
for _,q in ch:GetDescendants() do
    if q:IsA("Motor6D") and q.Enabled and q.Part0 and q.Part1 then result.activeMotors+=1 end
end
record('releasedIdle',.35)
result.returnStuds=record('releasedWalk',.52,Vector3.new(0,0,1))
task.wait(.21)
record('releasedJump',1.12,nil,true)
record('settled',.37)
task.delay(.11,function() w.Director:Fire('mode',8) end)
return game.HttpService:JSONEncode(result)
