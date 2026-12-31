-- Visual engine steering for the compressed replay. These angles are fitted
-- to animated turns. SpaceX has not published per-nozzle gimbal telemetry.
local nozzles=require(script.Parent.Nozzles)
local C,V,A=CFrame.new, Vector3.new,CFrame.Angles
local M={}
local function ease(t,a,b)
    local u=math.clamp((t-a)/(b-a),0,1)
    return u*u*(3-2*u)
end
local function pulse(t,a,b,c,d)
    return ease(t,a,b)-ease(t,c,d)
end
local function angles(k,t)
    if k=="B" then
        -- The core starts the turn, then the steering ring helps check it.
        local drive=pulse(t,18,18.88,19.64,21.35)
        local check=pulse(t,21.32,22.9,24.54,27.43)
        local trim=-.62*pulse(t,55.03,55.52,56.06,56.96)+pulse(t,56.95,57.9,60.13,61.55)
            -.88*pulse(t,61.51,62.25,62.64,63.01)+.42*pulse(t,63,63.46,63.67,64.06)
        return 1.08*drive-1.04*pulse(t,20.6,21.65,22.4,23.88)+3.2*trim,-5.25*drive+4.1*check
    end
    -- A small inward cant on a single off-centre sea-level nozzle.
    if t<191 then
        return 2.4*(pulse(t,72.5,73.04,75.54,76.2)+pulse(t,161.18,162.08,165.42,166.1)),0
    end
    -- With the pivot aft of the centre, a positive nozzle cant around
    -- body X gives negative pitch torque. Reverse the cant for arrest.
    local drive=pulse(t,214.12,215.33,216.3,217.46)
    local check=pulse(t,217,218.77,219.78,221.55)
    local trim=pulse(t,221.37,222.32,223.03,225.4)
    return 6.25*drive-6.5*check+2.15*trim,-1.02*drive+2.25*check-1.37*trim
end
function M.pose(k,id,t)
    if k=="S" and (id<4 or (t<191 and id~=5)) or k=="B" and id>13 then return CFrame.identity end
    local pitch,roll=angles(k,t)
    if k=="B" and id>3 then
        local cutoff=if id==6 or id==9 or id==13 then 61.9 else 51
        local active=pulse(t,19.86,20.65,24.65,25.32)+pulse(t,46.4,47.18,cutoff-.12,cutoff+.22)
        pitch*=active roll*=active
    end
    if pitch==0 and roll==0 then return CFrame.identity end
    local a=nozzles[k][id][1]
    local b=V(a.X,if k=="B" then a.Y+9.10 else 12.21,a.Z)
    return C(b)*A(math.rad(pitch),0,math.rad(roll))*C(-b)
end
function M.collect(model,k)
    local parts={}
    local localRoot=model:GetPivot()
    for _,p in model:GetDescendants() do
        if p:IsA("MeshPart") then
            local id=tonumber(string.match(p.Name,if k=="B" then "^B23_E(%d%d)_" else "^S43_E0([456])_SeaLevel"))
            if id and id<=13 then
                table.insert(parts,{p,id,localRoot:ToObjectSpace(p.CFrame)})
            end
        end
    end
    return {parts=parts,kind=k}
end
function M.move(set,root,t)
    local pitch,roll=angles(set.kind,t)
    if pitch==0 and roll==0 and not set.active then return end
    set.active=pitch~=0 or roll~=0
    local links={}
    for _,item in set.parts do
        local id=item[2]
        if not links[id] then links[id]=root*M.pose(set.kind,id,t) end
        item[1].CFrame=links[id]*item[3]
    end
end
return M
