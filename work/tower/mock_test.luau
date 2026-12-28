local function logRow(f,name,cf,size)
    local p=cf.Position
    local a=cf.x
    local b=cf.y
    local c=cf.z
    print(f,name,p.X,p.Y,p.Z,a.X,a.Y,a.Z,b.X,b.Y,b.Z,c.X,c.Y,c.Z,size.X,size.Y,size.Z)
end
local limits = {47,21,19}
for level=0,2 do
    local model = Instance.new("Model")
    model.Parent=true
    for _,name in ipairs(filenames[level+1]) do
        local p=Instance.new("MeshPart")
        p.Name=name
        table.insert(model.desc,p)
    end
    local ctrl=Impl.new(model,CFrame.identity,{collisions="exterior"})
    assert(#ctrl.parts==limits[level+1] and #ctrl.collision==33)
    assert(ctrl:get("MZ_Contact_L").Position.Z==117.25)
    for f=1,571 do
        ctrl:frame(f)
        if level==2 then
            for _,row in ipairs(ctrl.parts) do
                logRow(f,row.part.Name,row.part.CFrame,row.part.Size)
            end
            for _,ref in ipairs({"MZ_Contact_L","MZ_Contact_R","MZ_SQD_Face","MZ_Rocket_Captured"}) do
                logRow(f,ref,ctrl:get(ref),vec(0,0,0))
            end
            if f==1 or f==111 or f==284 or f==335 or f==361 or f==540 then
                for _,row in ipairs(ctrl.collision) do
                    logRow(f,row.part.Name,row.part.CFrame,row.part.Size)
                end
            end
        else
            if f==1 or f==100 or f==301 or f==361 or f==571 then
                for _,row in ipairs(ctrl.parts) do
                    logRow(f,row.part.Name,row.part.CFrame,row.part.Size)
                end
            end
        end
    end
    ctrl:colliders("galleries")
    assert(#ctrl.collision==243)
    ctrl:colliders("none")
    assert(#ctrl.collision==0)
    ctrl:pose({height=129, left=0, right=0, swing=-103, retract=4})
    assert(math.abs(ctrl:get("MZ_B23_Captured").Position.Y-64.3*3.5)<.0001)
    ctrl:pose({left=34,right=0})
    assert(math.abs(ctrl:get("MZ_Contact_R").Position.X-16.87)<.0001)
    assert(ctrl:get("MZ_Contact_L").Position.X < -50)
    ctrl:place(CFrame.new(0,55,0))
    assert(math.abs(ctrl:get("MZ_Contact_R").Position.Y-506.5)<.0001)
    ctrl:play(true)
    fake.Heartbeat.callback(22)
    assert(ctrl.currentFrame==91)
    ctrl:reset()
    assert(not ctrl.connection)
    ctrl:play(false)
    fake.Heartbeat.callback(21)
    assert(not ctrl.connection and ctrl.currentFrame==571)
    ctrl:destroy()
end
print("PASS")
