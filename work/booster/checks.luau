local map={}
local nTests=0
local function assertp(v,q)
    local d=vector.magnitude(v-q)
    assert(d<.0015,tostring(v).." and "..tostring(q).." differ by "..tostring(d))
    nTests+=1
end
for _,n in ipairs({"B23_Shell","B23_Structure","B23_Raptor"}) do
    map[n]={ColorMap=1,NormalMap=2,RoughnessMap=3,MetalnessMap=4}
end
local products=Controller.MakeSurfaceTemplates(map)
assert(#products:GetChildren()==3)
local function makeSource(set,carryZ)
    local group=Instance.new("Model")
    for name,row in pairs(set) do
        local ob=Instance.new("MeshPart")
        ob.Name=name
        local bb=row[1]
        ob.Size=(carryZ and V(bb.X,bb.Z,bb.Y) or bb)*.61
        ob.Parent=group
    end
    return group
end
local function tally(t)
    local count=0
    for _ in pairs(t) do count+=1 end
    return count
end
local results={}
local outline=Instance.new("Folder")
assert(not pcall(function() Controller.Audit(outline) end))
for _,carryZ in ipairs({true,false}) do
    for l=0,2 do
        local source=makeSource(truth[l],carryZ)
        local coll=makeSource(truth.col,not carryZ)
        local analysis=Controller.Audit(source,coll)
        assert(analysis.LOD==l and analysis.PrimaryCount==60 and analysis.CollisionMeshes==60)
        assert(analysis.LocalZUp==carryZ)
        assert(analysis.VisualMeshes==tally(truth[l]))
        local model=Controller.new(source,{Origin=Controller.LaunchOrigin,Surfaces=products,Proxies=coll})
        assert(tally(model.Components)==60 and #model.Nozzles==33)
        assert(#source:GetChildren()==tally(truth[l])) -- Input not changed
        assertp(model.Datums.B23_Ship_Interface.WorldCFrame.Position,V(0,266,117.25))
        local seen=0
        for _,ob in ipairs(model.Model:GetDescendants()) do
            if ob:IsA("MeshPart") then
                local item=truth[l][ob.Name] or truth.col[ob.Name]
                assert(item,ob.Name)
                assertp(ob.CFrame.Position,item[2]+Controller.LaunchOrigin.Position)
                assertp(ob:GetPivot().Position,item[3]+Controller.LaunchOrigin.Position)
                if truth.col[ob.Name] then
                    assert(ob.CanCollide and ob.Transparency==1)
                else
                    assert(not ob.CanCollide and ob:FindFirstChildOfClass("SurfaceAppearance"))
                    seen+=1
                end
            end
        end
        assert(seen==analysis.VisualMeshes)
        model:PivotTo(Controller.CatchOrigin)
        assertp(model.Datums.B23_Contact_L.WorldCFrame.Position,V(-16.87,451.5,117.25))
        assertp(model.Datums.B23_Contact_R.WorldCFrame.Position,V(16.87,451.5,117.25))
        for i,pt in ipairs(exits) do
            local f=model.Nozzles[i].WorldCFrame
            assertp(f.Position,Controller.CatchOrigin.Position+pt)
            assertp(-f.z,-Y)
        end
        local contact=model.Datums.B23_Contact_R
        local old=contact.WorldCFrame.Position
        model:SetFin("R",12)
        assert(vector.magnitude(contact.WorldCFrame.Position-old)>.1)
        model:SetFin("R",0);assertp(contact.WorldCFrame.Position,old)
        model:SetFin("L",-11);model:SetFin("Rudder",9)
        for i=1,13 do
            local initial=model.Nozzles[i].WorldCFrame.Position
            model:SetGimbal(i,1.5,-2)
            assert(vector.magnitude(model.Nozzles[i].WorldCFrame.Position-initial)>.12)
            model:SetGimbal(i,0,0)
            assertp(model.Nozzles[i].WorldCFrame.Position,initial)
        end
        assert(not pcall(function() model:SetGimbal(14,1,1) end))
        local obj=model:Detach("B23_E01_Core")
        local p=obj:GetPivot().Position
        model:PivotTo(CFrame.new(23,19,-37)*CFrame.Angles(.12,-.5,.25))
        assertp(obj:GetPivot().Position,p)
        assert(tally(model.Components)==59)
        local wreck=model:Detach("B23_Fin_R",{Physics=true,Velocity=X*32,Spin=Z})
        assert(not wreck.PrimaryPart.Anchored and wreck.PrimaryPart:FindFirstChildOfClass("WeldConstraint"))
        assert(wreck.Parent==workspace)
        assertp(wreck.PrimaryPart.AssemblyLinearVelocity,X*32)
        assert(not pcall(function() model:Detach("B23_E01_Core") end))
        model:Destroy();assert(wreck.Parent==workspace and obj.Parent==workspace)
        local noc=Controller.new(source)
        assert(noc.Components.B23_Fin_L.PrimaryPart.CanQuery)
        noc:Destroy()
        print("PASS",l,carryZ,seen)
    end
    local pieces=Controller.PrepareFragments(makeSource(truth.frag,carryZ),products)
    assert(#pieces:GetChildren()==36)
    for _,p in ipairs(pieces:GetChildren()) do
        assertp(p:GetPivot().Position,O)
        assert(not p.CanCollide and p.Anchored)
    end
end
print("ALL TESTS PASSED",nTests,"vector comparisons")

