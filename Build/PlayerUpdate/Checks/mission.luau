-- Only for an isolated, muted Studio Play client after loading.
assert(game:GetService("RunService"):IsStudio() and game:GetService("RunService"):IsClient())
assert(game.PlaceId==0 and game.ReplicatedStorage:FindFirstChild("SilentTest") and game.SoundService["Flight 16 mix"].Volume==0)
assert(workspace.FlightPlayback:GetAttribute("Version")=="PublishHD-2")
local m=workspace.FlightPlayback
local mix=game.SoundService["Flight 16 mix"]
assert(mix.Volume==0 and game.PlaceId==0 and game.ReplicatedStorage:FindFirstChild("SilentTest"))
local function f(...) m.Director:Fire(...) end
f('mode',8) f('speed',1) f('lighting',0) f('launch') f('hide')
local get=function(n) return m:GetAttribute(n) end
local report={version=get("Version"),materials=get("Materials"),samples=0,frames=0,ambientSilent=0,roarSilent=0,roarSamples=0,roarWraps=0,lowestCombined=9999,shakeErrors=0,maxRad=0,maxPixels1080=0,windInSpace=0,windMissing=0,released=0,transitions=0,restarts=0,phases={},peaks={},stages={},slow=0}
report.anyStopped=0 report.silentTimes={} report.windTimes={}
local pos,t1,was,stage_time,prior,at=nil,-10,nil,-10,nil,os.clock()
local now1=at
local function flush()
    report.wallt=math.floor((os.clock()-at)*10+.5)/10
    report.played=get("Playhead")
    m:SetAttribute("LocalQA",game:GetService("HttpService"):JSONEncode(report))
end
local link
link=game:GetService("RunService").Heartbeat:Connect(function(dt)
    report.frames+=1
    if dt>.085 then report.slow+=1 end
    local t=get("Playhead")
    if not t then return end
    local amp=get("ShakeLimit")
    local load=get("EngineB")+get("EngineS")
    local pixels=amp*540/math.tan(math.rad(workspace.CurrentCamera.FieldOfView*.5))
    report.maxPixels1080=math.max(report.maxPixels1080,pixels)
    report.maxRad=math.max(report.maxRad,amp)
    if ((load==0 or get("SoundDistance")>=650) and amp>.00000001) or pixels>2.01 then report.shakeErrors+=1 end
    local state=get('State')
    if state~=prior then
        report.phases[#report.phases+1]={math.floor(t*10)/10,state}
        prior=state
    end
    local space=workspace:FindFirstChild("Flight16Orbit")~=nil
    if space~=was then
        stage_time=t
        was=space
        report.transitions+=1
    end
    local function bank(n)
        local b=mix[n]
        return b.Volume>0 and b.Playing and b.PlaybackLoudness or 0
    end
    if t-t1>.049 then
        report.samples+=1
        t1=t
        if t>-8 and (not mix.Radio.Playing or not mix.Static.Playing or not mix.Airband.Playing) then report.anyStopped+=1 end
        if t>-8 and bank("Radio")+bank("Static")+bank("Airband")==0 then report.ambientSilent+=1 if #report.silentTimes<20 then table.insert(report.silentTimes,t) end end
        if t>-.44 and t<16.34 then
            local r=bank("B23 roar")+bank("B23 breakup")+bank("B23 foundation")
            report.lowestCombined=math.min(r,report.lowestCombined)
            if r==0 then report.roarSilent+=1 end
            report.roarSamples+=1
            local p=mix["B23 roar"].TimePosition
            if pos and pos>p then report.roarWraps+=1 end
            pos=p
        end
        if t-stage_time>1.65 then
            if space and (mix.Wind.Playing or mix.Gusts.Playing) then report.windInSpace+=1 if #report.windTimes<20 then table.insert(report.windTimes,t) end end
            if not space and (not mix.Wind.Playing or not mix.Gusts.Playing) then report.windMissing+=1 end
        end
        for _,name in {"Radio","Static","Wind","Gusts","B23 roar","S43 bell","Airband","Reentry","Crawler"} do
            report.peaks[name]=math.max(report.peaks[name] or 0,mix[name].Volume)
        end
        for _,name in {"EngineB","EngineS","Released","BayOpen","NightFactor"} do
            report.stages[name]=math.max(report.stages[name] or 0,get(name) or 0)
        end
        report.released=get('Released')
    end
    if os.clock()-now1>4 then
        now1=os.clock() flush()
    end
    if state=="Complete" or os.clock()-at>480 then
        link:Disconnect()
        report.ended=state
        report.gantry=workspace:FindFirstChild("Temporary boarding gantry")~=nil
        report.lastPower=load report.lastShake=amp
        flush()
    end
end)
flush()
return {get("Version"),get("Duration"),get("Playhead")}
