-- Muted local client only. Remove individual visible copies and make one
-- packet fail twice. The player does not move or re-enter the simulation.
local run=game:GetService("RunService")
local rs=game:GetService("ReplicatedStorage")
assert(run:IsStudio() and run:IsClient() and game.PlaceId==0)
assert(rs:FindFirstChild("SilentTest") and game.SoundService["Flight 16 mix"].Volume==0)
local m=workspace.FlightPlayback
local function f(...) m.Director:Fire(...) end
local function waitFor(test,limit)
    local deadline=os.clock()+limit
    repeat
        task.wait(.06)
        if test() then return true end
    until os.clock()>deadline
    return false
end
local current=workspace.Starbase.Current
local ground=workspace["Starbase ground detail"]
local function visible(p)
    return p and p:IsA("MeshPart") and p.Transparency<.01 and p.LocalTransparencyModifier==0
end
local function ready()
    local pad=current:FindFirstChild("PadTwo_L0")
    local approach=current:FindFirstChild("Approach_L0")
    return m:GetAttribute("State")=="Walk" and #current:GetChildren()==16
        and pad and #pad:GetChildren()==2 and approach and #approach:GetChildren()==4
        and visible(pad:FindFirstChild("City0_PadTwo_001")) and visible(pad:FindFirstChild("City0_PadTwo_002"))
        and visible(approach:FindFirstChild("City0_Approach_001"))
        and visible(ground:FindFirstChild("C2110Apron")) and visible(ground:FindFirstChild("C2210Apron"))
        and not ground:GetAttribute("Problem")
end
f("mode",8) f("seek",-6) f("walk")
assert(waitFor(ready,5),"QA must start with a complete pad")
-- The Studio command environment has its own require cache. Exercise the
-- live client by briefly withdrawing a real local packet from that client.
local data=rs.MissionDetails.GroundPackets
local input=data.C2110Apron
local report={observed=false,issues={}}
local before=workspace.CurrentCamera.CFrame.Position
local old=current.PadTwo_L0.City0_PadTwo_001
local other=current.PadTwo_L0.City0_PadTwo_002
local packet=ground.C2110Apron
local t=os.clock()
local conn=ground:GetAttributeChangedSignal("Problem"):Connect(function()
    local problem=ground:GetAttribute("Problem")
    if problem and problem:find("C2110Apron",1,true) then report.observed=true end
end)
local ok,issue=pcall(function()
    input.Parent=nil
    old:Destroy()
    other.LocalTransparencyModifier=1
    current.Approach_L0:Destroy()
    packet:Destroy()
    ground.C2210Apron.Transparency=1
    assert(waitFor(function() return report.observed end,4),"No failed load was observed")
    task.wait(.53)
    input.Parent=data
    assert(waitFor(ready,7),"Pad recovery timed out")
    report.elapsed=os.clock()-t
    report.movement=(before-workspace.CurrentCamera.CFrame.Position).Magnitude
    assert(current.PadTwo_L0.City0_PadTwo_001~=old and other==current.PadTwo_L0.City0_PadTwo_002)
    assert(ground.C2110Apron~=packet and #current:GetChildren()==16)
    assert(report.movement<6,"Camera moved enough to force a refresh")
end)
input.Parent=data
conn:Disconnect()
if not ok then table.insert(report.issues,tostring(issue)) end
return report
