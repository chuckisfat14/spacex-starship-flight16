-- Unmodified play simulation diagnostics. Only loaded by Studio MCP.
local w=workspace.FlightPlayback
local run=game:GetService('RunService')
local service=game:GetService("HttpService")
local id="Body and contact sampler"
local box=w:FindFirstChild("FlightQA")
if box then run:UnbindFromRenderStep(id) box:Destroy() end
box=Instance.new("StringValue")
box.Name="FlightQA" box.Parent=w
local now,prev,last=os.clock(),-11,-11
local record={version=w:GetAttribute("Version"),start=w:GetAttribute("Time"),rider=w:GetAttribute("RiderStage"),
    samples={},errors={},regions={},frames=0,maxDt=0,pair={},inputs={},orbit={},gaps={B=0,S=0},minLength=80,maxLength=0,transitions={}}
local tg=workspace.Tower2.MZ2_Runtime.TowerOrigin
local previousFrame,previousPhase=nil,nil
local function fail(k,t)
    if record.errors[k] then return end
    record.errors[k]=t
end
local function row(k,t)
    local body=workspace:FindFirstChild(if k=="B" then "Booster23" else "Ship43")
    if k=="B" and not body then fail("booster missing",t) end
    if k=="S" and body~=nil and t>=44.1 and t<190.9 then fail("orbital ship on ground",t) end
    if k=="S" and body==nil and (t<43.9 or t>191.1) then fail("absent returning ship",t) end
    if not body then return end
    if k=="B" and t>=64.02 and t<=122.23 or k=="S" and t>=232.02 then
        local p=body:GetPivot()
        for _,side in {-1,1} do
            local pin=p:PointToWorldSpace(Vector3.new(side*4.82,if k=="B" then 64.7 else 38.55,0)*3.5)
            local rail=tg[if side==-1 then "MZ_Contact_L" else "MZ_Contact_R"].WorldPosition
            local gap=(pin-rail).Magnitude/3.5
            record.gaps[k]=math.max(gap,record.gaps[k])
            if gap>.002 then fail("contact "..k,t) end
        end
    end
end
local lastpost=now
local thresholds={0,18,28,44,55,67,85,93,107,122,134,144,156,170,191,214,226,237,252}
run:BindToRenderStep(id,Enum.RenderPriority.Camera.Value+5,function(dt)
    local t=w:GetAttribute("Playhead") or w:GetAttribute("Time")
    record.frames+=1
    if t<prev-.02 then fail("backwards",t) end
    record.maxDt=math.max(record.maxDt,dt)
    local interval="252"
    for _,v in thresholds do if t<v then interval=tostring(v) break end end
    local a=record.regions[interval]
    if not a then a={0,0,0,0,0,{}} record.regions[interval]=a end
    a[1]+=1 a[2]+=dt a[3]=math.max(a[3],dt)
    if dt>.0335 then a[4]+=1 end
    if dt>.05 then a[5]+=1 end
    local ms=tostring(math.min(999,math.round(dt*1000)))
    a[6][ms]=(a[6][ms] or 0)+1
    row("B",t) row("S",t)
    local phase=w:GetAttribute("State")
    if phase~=previousPhase then table.insert(record.transitions,{t,phase}) previousPhase=phase end
    local orbit=w:GetAttribute("OrbitView") and 1 or 0
    if orbit~=previousFrame then table.insert(record.orbit,{t,orbit}) previousFrame=orbit end
    if w:GetAttribute("Map") or w:GetAttribute("Instruments") then fail("panels visible",t) end
    if record.rider then
        local length=w:GetAttribute("RiderLength")
        if not length or w:GetAttribute("RiderState")~="Ragdoll" or w:GetAttribute("RiderSockets")~=5 then fail("ragdoll",t) end
        if length then record.minLength=math.min(record.minLength,length) record.maxLength=math.max(record.maxLength,length) end
        record.corrections=w:GetAttribute("RiderCorrections")
    end
    if t-last>=1.925 or phase=="Complete" then
        local convoy=workspace:FindFirstChild("Flight 16 convoy")
        table.insert(record.samples,{math.round(t*100)/100,orbit,w:GetAttribute("RailHeight"),w:GetAttribute("ArmL"),w:GetAttribute("ArmR"),
            if convoy and convoy:GetAttribute("Loaded") then 1 else 0,if w:GetAttribute("NightFactor") then math.round(w:GetAttribute("NightFactor")*100) else 0})
        last=t
    end
    prev=t
    if os.clock()-lastpost>3 then lastpost=os.clock() box:SetAttribute("Clock",t) end
    if phase=="Complete" or os.clock()-now>438 or record.errors.backwards then
        run:UnbindFromRenderStep(id)
        record.finish=t record.elapsed=os.clock()-now
        box.Value=service:JSONEncode(record)
        box:SetAttribute("Done",true)
    end
end)
return "Logging"
