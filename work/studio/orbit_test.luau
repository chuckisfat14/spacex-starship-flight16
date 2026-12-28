-- Called by orbit_test.py on a private test copy during Play.
local rs=game.ReplicatedStorage
local w=workspace.FlightPlayback
local function step(t)
    w.Director:Fire("seek",t)
    w.Director:Fire("pause")
    task.wait(.12)
    assert(math.abs(w:GetAttribute("Time")-t)<.02 and w:GetAttribute("State")=="Paused",t)
end
local function orbit()
    local scene=workspace:FindFirstChild("Flight16Orbit")
    assert(scene,"Missing orbital scene")
    local ship=scene:FindFirstChild("Ship 43 in orbit")
    assert(ship and ship.PrimaryPart,"Orbital Ship")
    return scene,ship,ship:GetPivot()
end
local function deck()
    local scene,ship,frame=orbit()
    local rack=scene:FindFirstChild("Starlink V3 • deployed and stowed")
    assert(rack,"Missing payload")
    return rack,frame
end
local function serial(i)
    return string.format("Starlink_V3_%02d",i)
end
local function mat(m)
    return m:FindFirstChildOfClass("SurfaceAppearance")~=nil
end
local function pos(r,i,cf)
    return cf:PointToObjectSpace(r[serial(i)].V3Bus.Position)/3.5
end
local function cargo()
    step(80.19)
    local scene,ship,cf=orbit()
    local ring=ship:FindFirstChild("S43OpenRing")
    local function panel(name)
        for _,part in ship:GetDescendants() do
            if part.Name==name and part:IsA("MeshPart") then return part end
        end
        error(name)
    end
    local door=panel("S43_PayloadDoor")
    local closed=cf:ToObjectSpace(door.CFrame)
    local intact=panel("S43_B20_Payload")
    assert(ring and mat(ring) and ring.Transparency==0 and intact.Transparency==1)
    assert(door.Transparency<.01 and mat(door))
    step(81.68)
    local _,_,cf1=orbit()
    local tipped=cf1:ToObjectSpace(door.CFrame)
    local tilt=math.deg(tipped.UpVector:Angle(closed.UpVector))
    step(84.62)
    local rack,frame=deck()
    local lifted=frame:ToObjectSpace(door.CFrame)
    local offset=(lifted.Position-closed.Position)/3.5
    assert(tilt>8 and offset.Y>1.12 and offset.Z>.21)
    local cams,clearances,diff={}, {}, 0
    for i=1,24 do
        local g=rack[serial(i)]
        assert(g:GetAttribute("Sequence")==i)
        assert(mat(g.V3Bus) and not g:FindFirstChild("Array L"))
        if g:FindFirstChild("V3Imager") then table.insert(cams,i) end
        table.insert(clearances,g:GetAttribute("ClearanceTime"))
        local q=pos(rack,i,frame)
        diff=math.max(diff,(q-Vector3.new(0,35.23025+(i-1)*.324,0)).Magnitude)
    end
    assert(not rack:FindFirstChild(serial(25)) and #cams==3 and diff<.007,diff)
    local checks={}
    local function check(t,n)
        step(t)
        local r,frame=deck()
        local d=r:GetAttribute("Deployed")
        assert(d==n and d==w:GetAttribute("Released"),d)
        local record={t=t,cleared=d}
        table.insert(checks,record)
        return r,frame
    end
    check(85,0)
    check(91,2)
    check(109.5,11)
    check(126.5,24)
    local r,f=check(133.56,24)
    local a=r[serial(24)]["Array L"]
    local b=r[serial(24)]["Array R"]
    local span=((a.Position-b.Position).Magnitude+(a.Size.X+b.Size.X)*.5)/3.5
    assert(math.abs(span-43.7)<.01 and mat(a) and mat(b))
    local reset=f:ToObjectSpace(door.CFrame)
    local residual=(reset.Position-closed.Position).Magnitude
    assert(residual<.012 and reset.UpVector:Angle(closed.UpVector)<.002)
    assert(not r:FindFirstChild("Follower") and not r:FindFirstChild("FeedBar"))
    local st1,f1=check(100.84,6)
    local back=pos(st1,7,f1)
    check(124.22,22)
    local st2,f2=check(100.84,6)
    local delta=(back-pos(st2,7,f2)).Magnitude
    assert(delta<.002)
    return {imagers=cams,times=clearances,doorTiltDeg=tilt,doorLiftM=offset.Y,doorClosedErrorStuds=residual,
        maxStackErrorM=diff,spanM=span,reverseSeekErrorM=delta,checks=checks}
end
local function clearance(lo,hi)
    step(85)
    local rack,frame=deck()
    local times={}
    for i=lo,hi do times[i]=rack[serial(i)]:GetAttribute("ClearanceTime") end
    local values={}
    for i=lo,hi do
        local t=times[i]
        step(t-.36)
        local r,f=deck()
        local approach=pos(r,i,f)
        assert(r:GetAttribute("Deployed")==i-1 and w:GetAttribute("Released")==i-1)
        assert(w:GetAttribute("BayOpen")>.999)
        assert(math.abs(approach.Y-35.23025)<.012 and approach.Z< -3.4 and approach.Z> -3.56)
        local nextRow=if i<24 then pos(r,i+1,f) else nil
        if nextRow then assert(nextRow.Y>35.54 and math.abs(nextRow.Z)<.005) end
        step(t+.052)
        local r2,f2=deck()
        local after=pos(r2,i,f2)
        assert(r2:GetAttribute("Deployed")==i and w:GetAttribute("Released")==i)
        assert(after.Z< -6.962 and math.abs(after.Y-35.23025)<.012 and not r2[serial(i)]:FindFirstChild("Array L"))
        local next2=if i<24 then pos(r2,i+1,f2) else nil
        if next2 then assert(math.abs(next2.Y-35.23025)<.01 and math.abs(next2.Z)<.005) end
        table.insert(values,{i=i,t=t,beforeZ=approach.Z,afterZ=after.Z,drop=if nextRow then nextRow.Y-next2.Y else nil})
    end
    return values
end
local function propulsion()
    local g=require(rs.Vectoring)
    local n=require(rs.Nozzles)
    local res={checks={},maxAxisError=0,maxExitErrorStuds=0,maxGeometryErrorStuds=0}
    local function check(t,k,count,id,space)
        step(t)
        local vehicle,scene
        if space then scene,vehicle=orbit() else vehicle=workspace[k=="S" and "Ship43" or "Booster23"] end
        local base=vehicle:GetPivot()
        local checkAxis=g.pose(k,id,t)
        local num=0
        for i=1,#n[k] do
            local u=g.pose(k,i,t)
            local expected=base*u
            local expectedP=expected:PointToWorldSpace(n[k][i][1])
            local pos,axis
            if space then
                local flame=scene:FindFirstChild(string.format("Raptor %02d exhaust",i))
                if flame then
                    pos=flame.Position+flame.CFrame.UpVector*flame.Size.Y/2
                    axis=flame.CFrame.UpVector
                end
            else
                local origin=vehicle.Origin
                local tag=k.."_"..i
                local begin=origin[tag]
                local beam=begin:FindFirstChildOfClass("Beam")
                assert(beam,"beam")
                if beam.Enabled then
                    pos=begin.WorldPosition
                    axis=(pos-origin[tag.."_Jet"].WorldPosition).Unit
                end
            end
            if pos then
                num+=1
                res.maxExitErrorStuds=math.max(res.maxExitErrorStuds,(pos-expectedP).Magnitude)
                res.maxAxisError=math.max(res.maxAxisError,(axis-expected.UpVector).Magnitude)
            end
        end
        assert(num==count,string.format("At %.2f got %d engines for %s, expected %d",t,num,k,count))
        local set=g.collect(vehicle,k)
        local moved=#set.parts
        assert(moved>0,"No gimballed meshes")
        local tilt=math.deg(checkAxis.UpVector:Angle(Vector3.yAxis))
        table.insert(res.checks,{t=t,k=k,n=num,tilt=tilt,parts=moved})
        return set
    end
    local function movement(ref,k,t,count,id,space)
        local now=check(t,k,count,id,space)
        local home={}
        for _,v in ref.parts do home[v[1]]=v[3] end
        for _,v in now.parts do
            local refPose=home[v[1]]
            assert(refPose,v[1].Name)
            local expected=g.pose(k,v[2],t)*refPose
            res.maxGeometryErrorStuds=math.max(res.maxGeometryErrorStuds,(v[3].Position-expected.Position).Magnitude)
            assert((v[3].UpVector-expected.UpVector).Magnitude<.002,v[1].Name)
        end
    end
    w.Director:Fire("angle",0)
    local b=check(10,"B",33,1)
    movement(b,"B",19.2,3,1)
    movement(b,"B",23.8,13,2)
    movement(b,"B",32,0,1)
    movement(b,"B",49,12,3)
    movement(b,"B",58.1,3,3)
    w.Director:Fire("angle",4)
    local q=check(57,"S",6,5,true)
    movement(q,"S",73.94,1,5,true)
    movement(q,"S",155.2,0,5,true)
    movement(q,"S",163.7,1,5,true)
    movement(q,"S",168.5,0,5,true)
    local s=check(209,"S",0,4)
    movement(s,"S",215.24,3,4)
    movement(s,"S",219.4,3,6)
    movement(s,"S",226,2,5)
    movement(s,"S",231.23,1,5)
    movement(s,"S",233.5,0,5)
    assert(res.maxAxisError<.002 and res.maxExitErrorStuds<.03 and res.maxGeometryErrorStuds<.03,game.HttpService:JSONEncode(res))
    return res
end
local function turns()
    local o=require(rs.Orbit)
    local r=require(rs.Recovery)
    local data={}
    for _,range in {{129,160},{161.9,165},{166,186}} do
        local peak=0
        local arc=0
        local prev
        for frame=range[1]*60,range[2]*60 do
            local t=frame/60
            local now=o.attitude(r.space(t),t)
            if prev then
                local delta=prev:ToObjectSpace(now)
                local v,a=delta:ToAxisAngle()
                local change=math.abs(math.deg(a))
                arc+=change
                peak=math.max(peak,change*60)
            end
            prev=now
        end
        table.insert(data,{start=range[1],finish=range[2],angle=arc,peak=peak})
    end
    assert(data[1].peak<9 and data[2].peak<.03 and data[3].peak<14,game.HttpService:JSONEncode(data))
    return data
end
return game.HttpService:JSONEncode(TEST_CALL)
