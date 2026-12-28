-- Starbase, Texas | exterior scenery and launch-side clock
-- Map data © OpenStreetMap contributors. https://www.openstreetmap.org/copyright
local rs = game:GetService("ReplicatedStorage")
local asset = game:GetService("AssetService")
local run = game:GetService("RunService")
local city = workspace:WaitForChild("Starbase")
local reserve = rs:WaitForChild("CityReserve")
local current = city:WaitForChild("Current")
local packed = rs:WaitForChild("Packed")
local limits = game:GetService("HttpService"):JSONDecode(reserve:WaitForChild("Extents").Value)
local v = Vector3.new
local groups = {}
for district, q in limits do
    groups[district] = {lo=v(q[1],q[2],q[3]), hi=v(q[4],q[5],q[6]), level=3}
end
local function setupClock()
    local clock = city:WaitForChild("Countdown")
    local gui = Instance.new("SurfaceGui")
    gui.Name = "Board"
    gui.Face = Enum.NormalId.Back
    gui.SizingMode = Enum.SurfaceGuiSizingMode.FixedSize
    gui.CanvasSize = Vector2.new(1024,276)
    gui.MaxDistance = 2600
    gui.LightInfluence = .36
    gui.Brightness = .88
    local text = Instance.new("TextLabel")
    text.Name = "Digits"
    text.Font = Enum.Font.Code
    text.TextColor3 = Color3.fromRGB(242,182,107)
    text.Text = "T-00:00:10"
    text.TextScaled = true
    text.BackgroundTransparency = 1
    text.Position = UDim2.fromScale(.05,.06)
    text.Size = UDim2.fromScale(.90,.88)
    text.Parent = gui
    gui.Parent = clock
    local flight = workspace:WaitForChild("FlightPlayback",90)
    if not flight then return end
    local function redraw()
        local t = flight:GetAttribute("Time") or -10
        local s = math.abs(math.floor(t))
        text.Text = string.format("T%s%02d:%02d:%02d",if t < 0 then "-" else "+",math.floor(s/3600),math.floor(s/60)%60,s%60)
    end
    redraw()
    flight:GetAttributeChangedSignal("Time"):Connect(redraw)
end
local function update()
    local camera = workspace.CurrentCamera
    local p = if camera then camera.CFrame.Position else Vector3.zero
    local count = {0,0,0}
    for name,g in groups do
        local d = (p-v(math.clamp(p.X,g.lo.X,g.hi.X),math.clamp(p.Y,g.lo.Y,g.hi.Y),math.clamp(p.Z,g.lo.Z,g.hi.Z))).Magnitude
        -- Hysteresis in studs. The whole silhouette remains intact on each swap.
        local near = if g.level == 0 then 2350 else 1950
        local middle = if g.level <= 1 then 5380 else 4630
        local level = if d < near and g[0] then 0 elseif d < middle and g[1] then 1 else 2
        if not g[level] then level = if g[0] then 0 else 1 end
        if g[level] and level ~= g.level then
            g[level].Parent = current
            if g[g.level] then g[g.level].Parent = reserve end
            g.level = level
        end
        if g.level < 3 then count[g.level+1]+=1 end
    end
    city:SetAttribute("LOD0",count[1])
    city:SetAttribute("LOD1",count[2])
    city:SetAttribute("LOD2",count[3])
end
local function register(model,level,tex)
    for _,district in model:GetChildren() do
        local g = groups[district.Name]
        if g and district:IsA("Folder") then
            if tex then
                for _,mesh in district:GetChildren() do
                    mesh.TextureContent = tex
                    mesh.CastShadow = level < 2
                end
            end
            g[level] = district
            district.Name = district.Name.."_L"..level
            district.Parent = reserve
        end
    end
    model:Destroy()
    update()
end
local function portable()
    local p = require(rs:WaitForChild("Portable"))
    reserve.CityBase.Parent = packed.Maps
    for _,key in {"City2","City1","City0"} do reserve[key].Parent=packed end
    local im = p.image("CityBase")
    local result, tex = asset:CreateDataModelContentAsync(Content.fromObject(im))
    im:Destroy()
    assert(result.Name=="Success",tostring(result))
    for _,level in {2,1,0} do
        local key = "City"..level
        local function progress(a) city:SetAttribute("Progress",if level==2 then .1*a elseif level==1 then .1+.55*a else .65+.35*a) end
        local model = p.model(key,key,Vector3.zero,progress,2)
        register(model,level,tex)
    end
end
local function start()
    city:SetAttribute("Status","Loading")
    task.spawn(setupClock)
    if packed then
        portable()
    else
        register(current:WaitForChild("City0"),0,nil)
        register(reserve:WaitForChild("City1"),1,nil)
        register(reserve:WaitForChild("City2"),2,nil)
    end
    for name,g in groups do
        assert(g[1] and g[2] and (packed or g[0]),"Missing district "..name)
    end
    local elapsed = 0
    run.Heartbeat:Connect(function(dt)
        elapsed+=dt
        if elapsed < .18 then return end
        elapsed=0
        update()
    end)
    city:SetAttribute("Progress",1)
    city:SetAttribute("Status","Ready")
    print("F16 city",city:GetAttribute("LOD0"),city:GetAttribute("LOD1"),city:GetAttribute("LOD2"))
end
local success,message = pcall(start)
if not success then
    city:SetAttribute("Status","Error")
    city:SetAttribute("Issue",tostring(message))
    warn("F16 city",message)
end

