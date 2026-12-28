-- Verification chunk. Executes in the test client and does not ship in the game.
local rs=game:GetService("ReplicatedStorage")
local R=require(rs.Recovery)
local F=require(rs.Flight)
local Sensors=require(rs.Sensors)
local w=workspace.FlightPlayback
if not F.recovery then F.prepare(8) end
local report={n=0,clock=-10,extrema={},examples={},engines={},motion={},zeroG=0}
local round=math.round
local function r(x) return round(x*1e5)/1e5 end
local function tuple(v) return {r(v.X),r(v.Y),r(v.Z)} end
local function peak(name,t,v)
    if not report.extrema[name] or report.extrema[name][1]<v then report.extrema[name]={r(v),r(t)} end
end
local times={-5,15,21,31,44,49,58,64,77,88,104,116,122,136,147,155,163,170,185,191,209,216,222,231,232,240,252}
for _,t in times do
    local o={t}
    for _,k in {"B","S"} do
        local n=0
        for i=1,k=="B" and 33 or 6 do if F.thrust(k,i,t)>.05 then n+=1 end end
        table.insert(o,n)
    end
    table.insert(report.engines,o)
end
for _,k in {"B","S"} do
    local last
    for i=-200,5040 do
        local t=i/20
        local d=Sensors.read(k,t)
        local p=d.PositionM
        for name,a in d do
            if typeof(a)=="Vector3" then assert(a.Magnitude<1e8,name.." invalid at "..t) end
            if typeof(a)=="number" then assert(math.abs(a)<1e8,name.." invalid at "..t) end
        end
        peak(k.."gyro",t,d.GyroDegS.Magnitude)
        peak(k.."accel",t,d.AccelMps2.Magnitude)
        peak(k.."speed",t,d.SpeedMps)
        peak(k.."range",t,d.SpanM)
        peak(k.."B",t,d.FieldUT.Magnitude)
        peak(k.."scale",t,d.TimeScale)
        peak(k.."fieldError",t,(d.Attitude:VectorToWorldSpace(d.FieldUT)-d.FieldWorldUT).Magnitude)
        if k=="S" and t>=78.1 and t<162.95 then report.zeroG=math.max(report.zeroG,d.AccelMps2.Magnitude) end
        if last then
            local expected=(d.VelocityMps*d.TimeScale+last.VelocityMps*last.TimeScale)*.025
            local err=(p-last.PositionM-expected).Magnitude
            local region=if k=="S" and t>=44 and t<=191 then "space" elseif k=="B" and t>=129 then "convoy" else "local"
            peak(region.."StepError",t,err)
            local axis,angle=d.Attitude:ToObjectSpace(last.Attitude):ToAxisAngle()
            peak(k.."maxTurn5cs",t,math.deg(angle))
        end
        last=d
        if i%800==0 then task.wait() end
        report.n+=1
    end
end
local function poseTime(k,t)
    local d=Sensors.read(k,t)
    return {k,t,tuple(d.PositionM),tuple(d.VelocityMps),tuple(d.AccelMps2),tuple(d.GyroDegS),tuple(d.FieldUT),r(d.TimeScale)}
end
for _,t in {-5,21,63,87,111,143,163.4,192,216.2,252} do
    for _,k in {"B","S"} do table.insert(report.examples,poseTime(k,t)) end
end
for _,t in {44,191} do
    local pos=select(4,F.pose("S",t))
    table.insert(report.motion,tuple(pos))
end
return game:GetService("HttpService"):JSONEncode(report)
