local w=workspace.FlightPlayback
local player=game.Players.LocalPlayer
local links=player.PlayerGui:FindFirstChild("ProximityPrompts")
local list={}
if links then
    for _,q in links:GetDescendants() do
        if q:IsA("BillboardGui") then
            table.insert(list,{q.Name,tostring(q.Adornee),q.Enabled,q.AlwaysOnTop,tostring(q.AbsoluteSize),tostring(q.AbsolutePosition),q.MaxDistance})
        elseif q:IsA("GuiObject") then
            table.insert(list,{q.Name,q.Visible,tostring(q.AbsoluteSize),tostring(q.AbsolutePosition),q.BackgroundTransparency,if q:IsA("TextLabel") then q.Text.." "..q.TextTransparency else ""})
        end
    end
end
return game:GetService("HttpService"):JSONEncode(list)
