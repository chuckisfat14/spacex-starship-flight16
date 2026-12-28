-- Executed by the private Studio Play client in a local QA copy.
-- Exercise in-flight exits using the game's own inputs. This observer
-- never edits the default controller, loads tracks or plays animations.
local player=game:GetService("Players").LocalPlayer
local actor=player.Character
local humanoid=actor.Humanoid
local animator=humanoid.Animator
local root=actor.HumanoidRootPart
local animate=actor:FindFirstChild("Animate")
local run=game:GetService("RunService")
local w=workspace.FlightPlayback
local function action(name,arg,seconds)
    w.Director:Fire(name,arg)
    task.wait(seconds or .4)
end
local function clips()
    local v={}
    for _,q in animate:GetDescendants() do
        if q:IsA("Animation") then
            table.insert(v,q.Parent.Name.."/"..q.Name.."@"..q.AnimationId)
        end
    end
    table.sort(v)
    return table.concat(v,";"),#v
end
local before,configured=clips()
local out={kind=stage,configured= configured}
local model=workspace[if stage=="S" then "Ship43" else "Booster23"]
local p=model.PrimaryPart:FindFirstChild("Board",true)
assert(p and p.Enabled and p.Style==Enum.ProximityPromptStyle.Default)
p:InputHoldBegin()
task.wait(p.HoldDuration+.18)
p:InputHoldEnd()
task.wait(.25)
assert(w:GetAttribute("RiderWaiting") and w:GetAttribute("RiderStage")==stage)
action("launch",nil,.46)
action("seek",jumpTo,.73)
out.rideState=w:GetAttribute("RiderState")
out.rideSockets=w:GetAttribute("RiderSockets")
out.frame=w:GetAttribute("RiderFrame")
out.rideTime=w:GetAttribute("Time")
if restartFirst then action("reset",nil,.42) end
action("walk",nil,1)
out.returnState=w:GetAttribute("State")
out.noTether=not w:GetAttribute("RiderStage") and not workspace:FindFirstChild("Tethered R6") and not workspace:FindFirstChild("R6 frame") and not actor:GetAttribute("TetherActive")
out.noSocket=true
out.motors=0
for _,p in actor:GetDescendants() do
    if p.Name=="R6 socket" or p.Name=="Tether" then out.noSocket=false end
    if p:IsA("Motor6D") and p.Enabled and p.Part0 and p.Part1 then out.motors+=1 end
end
out.same=actor==player.Character and animate==actor:FindFirstChild("Animate") and animate.Enabled and humanoid.Animator==animator and clips()==before
out.free=humanoid.EvaluateStateMachine and not humanoid.PlatformStand and not root.Anchored and humanoid.AutoRotate and humanoid.WalkSpeed>0
local function observe(walking)
    local start=os.clock()
    local active={}
    if walking then
        run:BindToRenderStep("ReturnMotionQA",Enum.RenderPriority.Input.Value+8,function()
            humanoid:Move(Vector3.new(0,0,-1),false)
        end)
    end
    repeat
        run.Heartbeat:Wait()
        for _,t in animator:GetPlayingAnimationTracks() do
            if t.IsPlaying and t.Animation and t.WeightCurrent>=.12 then active[t.Animation.Name]=t.Animation.AnimationId end
        end
    until os.clock()-start>.52
    if walking then
        run:UnbindFromRenderStep("ReturnMotionQA")
        humanoid:Move(Vector3.zero,false)
    end
    return active
end
out.idle=observe(false)
local origin=root.Position
out.walk=observe(true)
out.distance=(root.Position-origin).Magnitude
return game:GetService("HttpService"):JSONEncode(out)
