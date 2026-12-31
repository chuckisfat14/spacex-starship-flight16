-- Physical consistency of the visible replay, sampled in the muted local client.
local rs,run=game:GetService("ReplicatedStorage"),game:GetService("RunService")
local m=workspace.FlightPlayback
assert(run:IsStudio() and run:IsClient() and game.PlaceId==0 and rs.SilentTest.Value)
assert(m:GetAttribute("Version")=="PublishHD-7.1" and game.SoundService["Flight 16 mix"].Volume==0)
local f=require(rs.Flight)
local r=require(rs.Recovery)
local vectoring=require(rs.Vectoring)
local nozzles=require(rs.Nozzles)
f.prepare(8)
local out={issues={},peak=-100,verticalAtPeak=0,frames=0,checks=0,jets=0,maxRate=0,sideBrake=0}
local function check(good,label,t)
    out.checks+=1
    if not good and #out.issues<12 then table.insert(out.issues,label.." @ "..string.format("%.3f",t)) end
end
local function report(k,t)
    local root,cf,v,p=f.pose(k,t)
    local thrust=Vector3.zero
    for id=1,#nozzles[k] do
        local power=f.thrust(k,id,t)
        if power>.0001 then thrust+=(root*vectoring.pose(k,id,t)).UpVector*power end
    end
    local unit=if thrust.Magnitude>0 then thrust.Unit else Vector3.zero
    return cf,v,p,unit
end
local prev,prevV,prevP=report("S",211)
for n=1,1260 do
    local t=211+n/60
    local cf,v,p,u=report("S",t)
    local _,angle=prev:ToObjectSpace(cf):ToAxisAngle()
    out.frames+=1
    out.maxRate=math.max(out.maxRate,math.abs(math.deg(angle)*60))
    check(math.abs(angle)<math.rad(1.1),"Rotation jump",t)
    check(p.Y<prevP.Y and v.Y<0,"Descent reversal",t)
    if t<232 then
        local a=(v-prevV)*60
        check(((p-prevP)*60-(v+prevV)*.5).Magnitude<.08,"Centreline slip",t)
        if t>214 and t<217 and u.Y<.2 then
            out.sideBrake=math.max(out.sideBrake,a.Y)
            check(a.Y<1,"Premature braking",t)
        end
        if t>=214.25 and a.Y>out.peak then
            out.peak=a.Y out.peakAt=t out.verticalAtPeak=u.Y
        end
        if t>214.35 and t<229 then
            check(a.Y<6 or u.Y>.67,"Brake / jet disagreement",t)
        end
        if t>220 and t<223 then check(u.Z<0 and a.Z<0,"Lateral braking",t) end
        if t>=231.3 then
            check((p*Vector3.new(1,0,1)-r.base).Magnitude<.04 and cf.UpVector.Y>.99999,"Arm alignment",t)
        end
    end
    prev,prevV,prevP=cf,v,p
end
check(out.verticalAtPeak>.94 and out.peak>12,"Peak deceleration alignment",out.peakAt)
for _,row in {{214,3.63},{215.6,9.2},{216.6,25.8},{217.38,46.67},{218.68,81.75},{221.2,56.24},{224,75.68},{226.24,87.78},{228,85.77},{232,90}} do
    local cf=report("S",row[1])
    check(math.abs(math.deg(math.asin(math.clamp(cf.UpVector.Y,-1,1)))-row[2])<.03,"Nose angle",row[1])
end
for _,k in {"S","B"} do
    local t=if k=="S" then 232 else 64
    local root=f.pose(k,t)
    local lug=if k=="S" then r.pinS else r.pinB
    local _,v=r.state(k,t)
    check(math.abs(v.Y+(if k=="S" then .95 else 1.12))<.06,k.." catch speed",t)
    local pin=root:PointToWorldSpace(Vector3.yAxis*(3.5*lug))/3.5
    check((pin-r.base-Vector3.yAxis*r.towerPose(t).height).Magnitude<.001,k.." pin",t)
end
local function fire(...) m.Director:Fire(...) end
fire("mode",8)
local counts={
    B={{18.65,3},{21,33},{23.5,13},{26,3},{29,0},{48,12},{55,5},{58,5},{62.5,2},{64.5,0}},
    S={{213.97,0},{214.36,1},{214.82,2},{215.6,3},{217.5,3},{219,3},{221.2,3},{224.4,2},{231.4,1},{232.5,0}},
}
for _,k in {"B","S"} do
    local stage=if k=="B" then workspace.Booster23 else workspace.Ship43
    for _,row in counts[k] do
        local t=row[1]
        fire("seek",t) fire("angle",0) fire("pause") task.wait(.135)
        local root=f.pose(k,t)
        local live=stage:GetPivot()
        check((live.Position-root.Position).Magnitude<.02 and live.UpVector:Dot(root.UpVector)>.9999,k.." pose",t)
        local n=0
        for j,exit in nozzles[k] do
            local a=stage.Origin[k.."_"..j]
            local jet=a["Nozzle flow"]
            if jet.Enabled then
                n+=1 out.jets+=1
                local wanted=root*vectoring.pose(k,j,t)
                local direction=(jet.Attachment0.WorldPosition-jet.Attachment1.WorldPosition).Unit
                check(direction:Dot(wanted.UpVector)>.9999,k..j.." plume angle",t)
                check((a.WorldPosition-wanted:PointToWorldSpace(exit[1])).Magnitude<.025,k..j.." nozzle exit",t)
            end
        end
        check(n==row[2],k.." engines "..n.." vs "..row[2],t)
    end
end
return game.HttpService:JSONEncode(out)
