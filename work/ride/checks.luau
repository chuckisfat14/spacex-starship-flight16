local st={walk=true,place="Pad 2",cam=0,speed=1,hide=false,t=-10}
local models={}
for kind,cf in stages do
    local rig=node("Model",kind,workspace)
    rig.PrimaryPart=node("Part","Origin",rig)
    rig.PrimaryPart.CFrame=cf
    models[kind]=rig
end
local shirt=node("Shirt","Classic shirt",ch)
local pants=node("Pants","Classic pants",ch)
local tool=node("Tool","Inactive tool",ch)
node("Part","Handle",tool)
local accessory=node("Accessory","Hat example",ch)
local handle=node("Part","Handle",accessory)
handle.CFrame=ch.Head.CFrame+vec(0,.65,0)
node("Attachment","HatAttachment",handle)
node("Attachment","HatAttachment",ch.Head)
local marker=node("Folder","FlightPlayback",workspace)
local shipInSpace=node("Model","Orbit ship",workspace)
shipInSpace.PrimaryPart=node("Part","Origin",shipInSpace)
local orbit={cf=nil,vehicle=shipInSpace}
function orbit:root() return self.cf end
function orbit:refresh(cam) self.calls=(self.calls or 0)+1 end
local r
local function restart()
    assert(r:beginLaunch())
    st.walk=false
    st.t=-10
end
r=Rider.new(st,models,marker,nil,orbit)
local function step(dt)
    if orbit.cf then shipInSpace.PrimaryPart.CFrame=orbit.cf end
    run.PreSimulation:Fire(dt)
    r:step(dt)
end
step(.02)
assert(r.group and r.group.Parent==workspace)
assert(not r:active())
-- Sweep the tether's conservative 7.75-stud radius plus 3.7 studs to
-- the far corner of an R6 foot around the landing and transport ring.
-- Dimensions of the rails and the four lamps are from make_catwalk().
do
    local attach=stages.B:ToObjectSpace(r.docks.B.home)
    local railGap,lampGap=math.huge,math.huge
    local reach=7.75+3.7
    for b=117*10,171*10 do
        local t=b/10
        local p,a,_,s=R.convoy(t)
        local frame=CFrame.new((p+VY*R.loadHeight(s))*3.5)*CFrame.Angles(0,a,0)
        local world=(R.pose("B",t)*attach).Position
        local clip=frame:PointToObjectSpace(world)
        railGap=math.min(railGap,clip.Y-6.99*3.5-reach)
        for i=0,3 do
            local lamp=CFrame.Angles(0,i*math.pi*.5,0):PointToObjectSpace(clip)
            local delta=lamp-vec(0,7.85*3.5,5.805*3.5)
            local d=vec(math.max(math.abs(delta.X)-.263*3.5,0),
                math.max(delta.Y-.163*3.5,0),math.max(math.abs(delta.Z)-.155*3.5,0))
            lampGap=math.min(lampGap,d.Magnitude-reach)
        end
    end
    assert(railGap>1 and lampGap>.25,tostring(railGap)..", "..tostring(lampGap))
    print("PASS","Minimum B23 full-body reach clearance above transporter rails and lamps (studs)",railGap,lampGap)
end
r:attach("B") -- too far
assert(not r:active())
for _,v in r.group:GetDescendants() do
    if v.kind=="Part" and v.CanCollide then
        local p=v.Position
        local s=v.Size
        local f=v.CFrame
        print("OBB",v.Name,p.X,p.Y,p.Z,s.X,s.Y,s.Z,
            f.x.X,f.x.Y,f.x.Z,f.y.X,f.y.Y,f.y.Z,f.z.X,f.z.Y,f.z.Z)
    end
end
for i=1,2 do
    local base=i==1 and 35 or 282.8
    local final=i==1 and 282.8 or 35
    ch:PivotTo(CFrame.new(58,base+3,19))
    r.lift.prompt.Triggered:Fire(player)
    assert(r.lift.time==0 and ch.PrimaryPart.Anchored)
    for j=1,61 do step(.1) end
    assert(not ch.PrimaryPart.Anchored and not r.lift.time)
    assert(math.abs(ch.PrimaryPart.Position.Y-final-3.072)<.001)
end
print("PASS","Lift serves both decks and releases avatar")
local centres={}
for _,kind in {"B","S"} do
    st.walk=true
    st.t=-10
    step(.03)
    local event=marker.RiderTest.Event
    event:Fire(kind,true)
    assert(not r:active())
    step(.06)
    assert(not r.card and not player.PlayerGui:FindFirstChild("Boarding"))
    local prompt=r.docks[kind].prompt
    assert(prompt.Enabled and prompt.Style==Enum.ProximityPromptStyle.Default)
    assert(prompt.KeyboardKeyCode==Enum.KeyCode.E and prompt.HoldDuration>0)
    assert(prompt.ActionText=="Attach rope")
    prompt.Triggered:Fire({})
    assert(not r:active())
    prompt.Triggered:Fire(player)
    assert(st.walk and st.riderWaiting and r:active()==kind)
    assert(marker.RiderState=="Ragdoll" and marker.RiderSockets==5)
    assert(r.ride.rope.Enabled and not ch.PrimaryPart.Anchored)
    assert(prompt.Enabled and prompt.ActionText=="Let go")
    for i=1,26 do step(.02) end
    assert(st.walk and st.t==-10)
    assert(marker.RiderWaiting==true and marker.RiderState=="Ragdoll")
    assert((prompt.Parent.WorldPosition-ch.PrimaryPart.Position).Magnitude<prompt.MaxActivationDistance)
    st.menu=true
    step(.02)
    assert(not prompt.Enabled and r.ride.locked)
    prompt.Triggered:Fire(player)
    assert(r:active()==kind)
    st.menu=false
    step(.02)
    assert(prompt.Enabled and not r.ride.locked)
    prompt.Triggered:Fire(player)
    step(.03)
    assert(st.walk and not st.riderWaiting and not r:active() and not ch.PrimaryPart.Anchored)
    assert(not h.PlatformStand and h.EvaluateStateMachine and h.WalkSpeed>0)
    assert((ch.PrimaryPart.Position-r.docks[kind].home.Position).Magnitude<9.98)
    assert(prompt.Enabled and prompt.ActionText=="Attach rope")
    prompt.Triggered:Fire(player)
    assert(r:active()==kind)
    assert(marker.RiderState=="Ragdoll" and marker.RiderWaiting)
    assert(r.group.Parent==nil and marker.RiderRig=="R6")
    assert(ch.Torso.Transparency==1 and not ch.PrimaryPart.Anchored)
    assert(h.PlatformStand and not h.RequiresNeck and not h.EvaluateStateMachine)
    assert(#r.ride.parts==8)
    assert(r.ride.display:FindFirstChildOfClass("Shirt"))
    assert(r.ride.display:FindFirstChildOfClass("Pants"))
    assert(not r.ride.display:FindFirstChildOfClass("Tool"))
    assert(r.ride.display:FindFirstChild("Hat example"):FindFirstChild("Handle"))
    assert(r.ride.sources[8]==ch.Head)
    assert(r.ride.web.Color.Magnitude==0)
    assert(r.ride.anchor.Parent==models[kind].PrimaryPart)
    assert(r.ride.rope.Length==7.6)
    centres[kind]=r.ride.base
    local base=r.ride.base
    print("CENTER",kind,base.X,base.Y,base.Z)
    local solver=r.ride.rope
    restart()
    step(.03)
    assert(r.ride.rope==solver and not marker.RiderWaiting and not prompt.Enabled)
    assert(marker.RiderState=="Ragdoll" and marker.RiderSockets==5)
    print("PASS",kind,"native E prompt, prelaunch physics, release, reattach and continuous launch")
    for _,t in {-1.31,0,1,19,43.98,44,50,66,130,179,190.999,191,206,232,252} do
        st.t=t
        if t>0 and kind=="B" then
            for _,p in r.ride.bodies do p.CFrame+=vec(.013,0,0) end
        end
        orbit.cf=if kind=="S" and t>=44 and t<191 then CFrame.new(0,5600,0) else nil
        step(.032)
        assert(marker.RiderCorrections==0)
        assert(marker.RiderLength<7.61)
        if t>=0 then
            assert((not ch.PrimaryPart.Anchored or r.ride.original) and r.ride.rope.Enabled)
            for _,m in r.ride.motors do assert(not m.Enabled) end
            for _,s in r.ride.sockets do assert(s.Enabled) end
            assert(marker.RiderSockets==5 and marker.RiderState=="Ragdoll")
            for _,force in r.ride.forces do
                assert(force.Enabled and force.Force.Magnitude<1000)
            end
        end
        if orbit.cf then
            assert(marker.RiderFrame=="Orbit" and orbit.calls>0)
            assert(workspace.CurrentCamera.CFrame.Position.Y>5500)
            assert(r.ride.anchor.Parent==shipInSpace.PrimaryPart)
        else assert(marker.RiderFrame=="Pad") end
        local cf=workspace.CurrentCamera.CFrame
        local dot=cf.LookVector:Dot((r.ride.parts[1].Position-cf.Position).Unit)
        assert(dot>.96)
    end
    if kind=="S" then
        assert(marker.RiderSolver=="Local","Mocked suspended body should activate local solver")
        assert(r.ride.rope.Attachment1.Parent==r.ride.bodies[1])
        for _,body in r.ride.bodies do assert(not body.Anchored and body.Parent==r.ride.well) end
    else
        assert(marker.RiderSolver=="Character","Moving body should retain the native solver")
        assert(r.ride.rope.Attachment1.Parent==ch.Torso)
    end
    st.pause=true
    step(.04)
    for _,p in r.ride.bodies do assert(p.Anchored or p.Name=="Torso") end
    st.pause=false
    step(.04)
    for _,p in r.ride.bodies do assert(not p.Anchored) end
    if kind=="S" then
        local cam=workspace.CurrentCamera
        local bound=0
        local function lens(t)
            st.t=t
            if t>=44 and t<191 then
                local phase,alt=R.space(t)
                orbit.cf=CFrame.new(0,17400,0)*Orbit.attitude(phase)*CFrame.new(0,-91.175,0)
                setLens(orbit,alt)
            else orbit.cf=nil end
            step(.01666)
            return (orbit.cf or stages.S):ToObjectSpace(cam.CFrame)
        end
        for _,t in {44,191} do
            local before=lens(t-.0001)
            local after=lens(t+.0001)
            assert((before.Position-after.Position).Magnitude<.001,"orbit handoff position")
            assert(before.LookVector:Dot(after.LookVector)>.999999,"orbit handoff rotation")
        end
        local minimumMargin=math.huge
        for j=49*8,185*8 do
            lens(j/8)
            local actual=math.asin(-cam.CFrame.LookVector.Y)
            local target=orbit.dip-math.rad(13.5)
            bound=math.max(bound,math.abs(math.deg(target-actual)))
            minimumMargin=math.min(minimumMargin,cam.FieldOfView*.5-math.abs(math.deg(orbit.dip-actual)))
        end
        print("PASS","Minimum centre-to-edge clearance of horizon (degrees)",minimumMargin)
        assert(minimumMargin>13)
        print("PASS","Maximum deviation from rider limb lock (degrees)",bound)
        assert(bound<2.2)
        orbit.cf=nil
    end
    st.t=-1
    step(.01)
    assert(marker.RiderState=="Ragdoll" and marker.RiderSockets==5)
    assert(r.ride.rope==solver)
    st.t=70
    step(.01)
    local q=r.ride
    r:cancel()
    assert(h.EvaluateStateMachine and not h.PlatformStand and h.RequiresNeck)
    assert(ch.Torso.Transparency==0 and ch.PrimaryPart.Anchored)
    for _,m in q.motors do assert(m.Enabled) end
    assert(not q.well.Parent and not q.display.Parent)
    print("PASS",kind,"clip, liftoff, sockets, pause, resume, backward seek, cancel")
end
local tower=node("Model","Tower2",workspace)
node("Part","MZ2_L0_Car",tower)
local controller=Tower.new(tower,CFrame.identity,{collisions="exterior",strict=false})
assert(#controller.collision==33)
local minimum={B=math.huge,S=math.huge}
for j=-50,1260 do
    controller:pose(R.towerPose(j/5))
    for _,rec in controller.collision do
        local p=rec.part
        for kind,base in centres do
            local v=p.CFrame:PointToObjectSpace(base)
            local q=p.Size*.5
            local delta=vec(math.max(0,math.abs(v.X)-q.X),math.max(0,math.abs(v.Y)-q.Y),math.max(0,math.abs(v.Z)-q.Z))
            minimum[kind]=math.min(minimum[kind],delta.Magnitude)
        end
    end
end
for name,d in minimum do
    assert(d>15,"Tower collision near solver "..name)
    print("PASS","Minimum tower proxy distance from "..name.." solver",d)
end
print("PASS","Studio client command surface (physics solve is tested separately in Studio)")
