-- The supplied StarterCharacter normally spawns directly. A Studio draft
-- can still contain a previously spawned R15 avatar at startup. Replace it
-- at its current position using the local template, including on respawn.
local Players=game:GetService("Players")
local storage=game:GetService("ReplicatedStorage")
local starter=game:GetService("StarterPlayer")
local template=starter:WaitForChild("StarterCharacter",10)
assert(template and template:IsA("Model"),
    "Missing Flight 16 R6 StarterCharacter")
local function compatible(ch)
    local h=ch:FindFirstChildOfClass("Humanoid")
    local torso=ch:FindFirstChild("Torso")
    local root=ch:FindFirstChild("HumanoidRootPart")
    if not h or h.RigType~=Enum.HumanoidRigType.R6 or not torso or not root then return false end
    local function motor(part,name)
        local joint=part:FindFirstChild(name)
        return joint and joint:IsA("Motor6D") and joint.Part0 and joint.Part1
    end
    if not motor(root,"RootJoint") then return false end
    for _,name in {"Neck","Left Shoulder","Right Shoulder","Left Hip","Right Hip"} do
        if not motor(torso,name) then return false end
    end
    return true
end
assert(compatible(template),"Malformed Flight 16 R6 StarterCharacter")
-- Anchoring a cinematic avatar can return its simulation to the server.
-- Reassert ownership only on the caller's own unanchored R6 assembly.
-- The client supplies no part references, transforms or other players.
local ownership=Instance.new("RemoteEvent")
ownership.Name="RiderOwnership"
local function assign(player,free)
    if free~=nil and type(free)~="boolean" then return end
    local ch=player.Character
    if not ch or not ch:IsDescendantOf(workspace) or not compatible(ch) then return end
    local h=ch.Humanoid
    if h.Health<=0 then return end
    if free==nil then free=ch:GetAttribute("TetherActive")==true end
    -- A client-only split keeps the server's five limbs in the original
    -- root assembly. Make the assembly boundaries agree before assigning
    -- the six physical bodies. Always rejoin the neck before enabling it.
    if free then
        h.RequiresNeck=false
        h.PlatformStand=true
        h.AutoRotate=false
        h.EvaluateStateMachine=false
    end
    for _,name in {"Neck","Left Shoulder","Right Shoulder","Left Hip","Right Hip"} do
        ch.Torso[name].Enabled=not free
    end
    if not free and ch:GetAttribute("TetherActive") then
        h.EvaluateStateMachine=true
        h.RequiresNeck=true
        h.PlatformStand=false
        h.AutoRotate=true
    end
    ch:SetAttribute("TetherActive",free)
    local function own(p)
        if p:CanSetNetworkOwnership() then p:SetNetworkOwner(player) end
    end
    own(ch.HumanoidRootPart)
    if free then
        for _,name in {"Torso","Head","Left Arm","Right Arm","Left Leg","Right Leg"} do own(ch[name]) end
    end
end
ownership.OnServerEvent:Connect(assign)
ownership.Parent=storage
local function setup(player)
    local cached
    local function appearance(ch)
        -- A StarterCharacter locks R6 in both local places. Apply Roblox's
        -- current account description to that exact rig instead of imposing
        -- a uniform or replacing individually equipped clothing and hats.
        if player.UserId<=0 then
            ch:SetAttribute("AvatarSource","Classic")
            return
        end
        ch:SetAttribute("AvatarSource","Loading")
        local ok,desc=pcall(function()
            return cached or Players:GetHumanoidDescriptionFromUserIdAsync(player.UserId)
        end)
        if player.Character~=ch or not player.Parent then return end
        if ok and desc then
            cached=desc
            while player.Character==ch and (not ch.Parent or ch:GetAttribute("TetherActive")) do
                task.wait(.2)
            end
            if player.Character~=ch or ch.Humanoid.Health<=0 then return end
            local success=pcall(function() ch.Humanoid:ApplyDescriptionResetAsync(desc) end)
            if success then
                ch:SetAttribute("AvatarSource","Account")
                assign(player)
                return
            end
        end
        ch:SetAttribute("AvatarSource","Classic")
    end
    local function check(ch)
        ch:WaitForChild("HumanoidRootPart",8)
        ch:WaitForChild("Humanoid",8)
        if player.Character~=ch or not player.Parent then return end
        if not compatible(ch) then
            local fresh=template:Clone()
            fresh.Name=player.Name
            fresh:PivotTo(ch:GetPivot())
            fresh.Parent=workspace
            player.Character=fresh
            ch:Destroy()
            return
        end
        ch.Humanoid.DisplayDistanceType=Enum.HumanoidDisplayDistanceType.None
        ch:SetAttribute("AvatarRig","R6")
        task.defer(assign,player,false)
        task.defer(appearance,ch)
    end
    player.CharacterAdded:Connect(check)
    if player.Character then task.defer(check,player.Character) end
end
Players.PlayerAdded:Connect(setup)
for _,p in Players:GetPlayers() do task.defer(setup,p) end
