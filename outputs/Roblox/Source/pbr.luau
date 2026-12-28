local Asset = game:GetService("AssetService")
local tuning=script.Parent:WaitForChild("ScalarMaps")
local Portable=require(script.Parent.Portable)
local PBR = { images={}, skins={} }
local maps = {ColorMap="BaseColor",NormalMap="Normal",RoughnessMap="Roughness",MetalnessMap="Metallic"}
function PBR.make(name,decode)
    local key=string.gsub(name,"^S43_","")
    if PBR.skins[name] then return PBR.skins[name] end
    local params={}
    local scratch=PBR.images
    for prop,suffix in pairs(maps) do
        local path=key.."_"..suffix
        local image
        if tuning:FindFirstChild(path) then image=Portable.image(path,tuning)
        elseif decode then image=decode(path)
        else image=Asset:CreateEditableImageAsync(Content.fromUri("rbxasset://Flight16_Stack/Realtime/"..path..".png")) end
        assert(image,"No memory for "..path)
        table.insert(scratch,image)
        params[prop]=Content.fromObject(image)
    end
    local ok,skin=pcall(function() return Asset:CreateSurfaceAppearanceAsync(params) end)
    -- SurfaceAppearance retains a live reference to each editable image.
    if not ok then error(skin) end
    skin.Name=name
    PBR.skins[name]=skin
    return skin
end
function PBR.paint(models,decode,progress)
    local groups={}
    for _,m in ipairs(models) do
        for _,part in m:GetDescendants() do
            if part:IsA('MeshPart') and part:FindFirstChild("Finish") then
                local key=part.Finish.Value
                groups[key]=groups[key] or {}
                table.insert(groups[key],part)
            end
        end
    end
    local count,total=0,0
    local keys={}
    for key in pairs(groups) do table.insert(keys,key) end
    table.sort(keys)
    for i,key in ipairs(keys) do
        local ok,skin=pcall(PBR.make,key,decode)
        if ok then
            for _,part in ipairs(groups[key]) do
                skin:Clone().Parent=part
                count+=1
            end
        else warn("F16 finish",key,skin) end
        total+=#groups[key]
        if progress then progress(i/#keys,key) end
        task.wait()
    end
    return count,total
end
return PBR
