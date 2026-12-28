-- Playtest helper only. Run near the existing rope or lift prompt.
local player=game:GetService("Players").LocalPlayer
local ch=player.Character
local service=game:GetService("ProximityPromptService")
local status={enabled=service.Enabled, maximum=service.MaxPromptsVisible}
local trigger
local root=ch.HumanoidRootPart
local cam=workspace.CurrentCamera
for _,v in workspace:GetDescendants() do
    if v:IsA("ProximityPrompt") and v.Enabled and v.Style==Enum.ProximityPromptStyle.Default then
        local a=v.Parent
        local p=if a:IsA("Attachment") then a.WorldPosition else a.Position
        local dist=(root.Position-p).Magnitude
        if not status.distance or dist<status.distance then
            trigger=v
            status.distance=dist
            status.parent=a:GetFullName()
            status.onScreen=select(2,cam:WorldToViewportPoint(p))
            status.maxRange=v.MaxActivationDistance
            status.cameraDistance=(cam.CFrame.Position-p).Magnitude
            status.action=v.ActionText
        end
    end
end
assert(trigger,"No enabled default prompt")
local seen=service.PromptShown:Connect(function(p,k)
    if p==trigger then status.event=tostring(k) end
end)
trigger.Enabled=false
task.wait(.12)
trigger.Enabled=true
task.wait(.58)
seen:Disconnect()
status.adornees={}
for _,v in player.PlayerGui:GetDescendants() do
    if v:IsA("BillboardGui") then
        local entry={name=v:GetFullName(),adornee=v.Adornee and v.Adornee:GetFullName(),
            enabled=v.Enabled,top=v.AlwaysOnTop,dimensions=tostring(v.Size),
            hideForViewer=v.PlayerToHideFrom==player,maximum=tostring(v.MaxDistance),labels={}}
        local layer=v:FindFirstAncestorOfClass("ScreenGui")
        if layer then entry.layerEnabled=layer.Enabled end
        for _,q in v:GetDescendants() do
            if q:IsA("TextLabel") and q.Text~="" then
                local active=q.Visible
                local ancestor=q.Parent
                while ancestor~=v do
                    if ancestor:IsA("GuiObject") and not ancestor.Visible then active=false end
                    ancestor=ancestor.Parent
                end
                table.insert(entry.labels,{text=q.Text,visible=active,size=tostring(q.AbsoluteSize),
                    transparency=q.TextTransparency})
            end
        end
        table.insert(status.adornees,entry)
    end
end
return game:GetService("HttpService"):JSONEncode(status)
