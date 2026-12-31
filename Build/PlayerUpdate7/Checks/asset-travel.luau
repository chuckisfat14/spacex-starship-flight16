-- Check district swaps and terrain work cancellation across all nine
-- ground destinations. Only runs on a muted local Studio test copy.
local run=game:GetService("RunService")
local rs=game:GetService("ReplicatedStorage")
assert(run:IsStudio() and run:IsClient() and game.PlaceId==0)
assert(rs:FindFirstChild("SilentTest") and game.SoundService["Flight 16 mix"].Volume==0)
local m=workspace.FlightPlayback
local city=workspace.Starbase
local ground=workspace["Starbase ground detail"]
local function f(...) m.Director:Fire(...) end
local function visible(p)
    return p:IsA("MeshPart") and p.Transparency==0 and p.LocalTransparencyModifier==0
end
local out={issues={},stops=0}
local function check(ok,what)
    if not ok then table.insert(out.issues,what.." at "..tostring(m:GetAttribute("Location"))) end
end
f("mode",8) f("seek",-6) f("walk") task.wait(1.3)
local pad=city.Current.PadTwo_L0
local apron=ground.C2110Apron
local start=workspace.CurrentCamera.CFrame.Position
for _,index in {2,3,4,5,6,7,8,9,1} do
    f("choice",index)
    task.wait(.39)
    out.stops+=1
    check(m:GetAttribute("State")=="Walk","Explore state")
    check(city.Current:FindFirstChild("PadTwo_L0")==pad and apron.Parent==ground,"Pad residency")
    check(#city.Current:GetChildren()==16,"District count")
    local seen,counts={},{0,0,0}
    for _,district in city.Current:GetChildren() do
        local name,lod=district.Name:match("^(.-)_L(%d)$")
        check(name and not seen[name],"District "..district.Name)
        if name then
            seen[name]=true
            local i=tonumber(lod)+1
            counts[i]+=1
        end
        check(#district:GetChildren()>0,"Empty district")
        for _,mesh in district:GetChildren() do check(visible(mesh),"Missing "..mesh.Name) end
    end
    for i,n in counts do check(n==city:GetAttribute("LOD"..tostring(i-1)),"LOD accounting") end
    for _,mesh in city["District cache"]:GetDescendants() do
        if mesh:IsA("MeshPart") then check(mesh.Transparency==1,"Duplicate "..mesh.Name) end
    end
end
task.wait(1.2)
check((workspace.CurrentCamera.CFrame.Position-start).Magnitude<8,"Returned to Pad 2")
check(visible(apron) and ground:GetAttribute("Problem")==nil,"Ground resolution")
out.active=ground:GetAttribute("Active")
out.lots=0
for _,mesh in ground:GetChildren() do
    if mesh:IsA("MeshPart") and mesh.Transparency<1 then out.lots+=1 end
end
return out
