-- Launch an uninterrupted double recovery, then return to Explore.
-- Run once in the muted client. Read ReplicatedStorage.SilentTest.FullRun.Value
-- after the four-minute replay has returned to the pad.
local run=game:GetService("RunService")
local m=workspace.FlightPlayback
local tag=game.ReplicatedStorage.SilentTest
assert(run:IsStudio() and run:IsClient() and game.PlaceId==0 and tag.Value)
assert(m:GetAttribute("Version")=="PublishHD-7.1" and game.SoundService["Flight 16 engines"].Output.Volume==0)
local result=tag:FindFirstChild("FullRun") or Instance.new("StringValue")
assert(not result:GetAttribute("Running"))
result.Name="FullRun" result.Value="" result.Parent=tag result:SetAttribute("Running",true)
local function f(...) m.Director:Fire(...) end
f("mode",8) f("lighting",0) f("speed",1) f("angle",0) f("seek",-10)
local hud=game.Players.LocalPlayer.PlayerGui.Pad02.Film.Telemetry.Stages
local menu=hud.Parent.Parent.Controls.Index
local stageColor={B=Color3.fromRGB(255,194,111),S=Color3.fromRGB(134,223,236)}
local engines={B={},S={}}
for k,list in engines do
    for i=1,(if k=="B" then 33 else 6) do list[i]=hud[k]["Engine"..i] end
end
local ground=workspace["Starbase ground detail"]
local pad=workspace.Starbase.Current.PadTwo_L0
local apron={ground.C2110Apron,ground.C2210Apron}
local stage={B=workspace.Booster23,S=workspace.Ship43}
local ship={}
for _,p in stage.S:GetDescendants() do
    if p:IsA("MeshPart") then ship[p]=p:FindFirstChildOfClass("SurfaceAppearance") end
end
local r={frames=0,inspections=0,issues={},released=0,orbit=0,passages=0,readings={},surfaceFog=0,spaceFog=0}
local L,R=game.Lighting,require(game.ReplicatedStorage.Recovery)
local mix=game.SoundService["Flight 16 mix"]
local hiss={mix.Static,mix.Radio,mix.Airband}
r.quietFrames={B=0,S=0}
r.firingChecks={B=0,S=0}
local prev={B=1,S=1}
local checkpoints={-7,10,21,28.5,51,64.4,70,93,116,167,193,215,224,232.4,251}
local idx=1
local last,stamp,inCloud=-11,nil,false
local function check(ok,why,t)
    if not ok and #r.issues<10 then table.insert(r.issues,why.." at "..tostring(t)) end
end
local conn
local start=os.clock()
conn=run.Heartbeat:Connect(function()
    local t=m:GetAttribute("Playhead")
    if r.frames==0 and t>-7 then return end
    r.frames+=1
    check(t>=last,"Time decreased",t)
    last=t
    -- Until reentry there is no other nearby source after the booster catch.
    -- Inspect the live channels every frame, including the exact cut to orbit.
    local landed=if t>=R.shipCatch then "S" elseif t>=R.boostCatch and t<R.orbitOut then "B" else nil
    if landed then
        r.quietFrames[landed]+=1
        for _,s in hiss do
            check(not s.Playing and s.Volume==0,"Static after "..landed.." catch "..s.Name,t)
        end
    end
    local now=math.floor(t*4)
    if stamp~=now then
        stamp=now r.inspections+=1
        check(menu.Heading.TextColor3==stageColor.S,"Launch palette",t)
        check(pad.Parent==workspace.Starbase.Current and #pad:GetChildren()==2,"Platform",t)
        check(apron[1].Parent==ground and apron[2].Parent==ground,"Apron",t)
        check(not ground:GetAttribute("Problem"),"Terrain load",t)
        check(#workspace.Starbase.Current:GetChildren()==16,"Districts",t)
        for k,vehicle in stage do
            check(vehicle.Parent==workspace,"Missing "..k,t)
            local gauge=hud[k].Propellant
            local fill=gauge.Track.Fill.Size.X.Scale
            for _,dot in engines[k] do
                if dot.BackgroundTransparency==0 then
                    check(dot.BackgroundColor3==stageColor[k],"Active engine on "..k,t)
                    r.firingChecks[k]+=1
                end
            end
            check(fill>=0 and fill<=prev[k]+.0001,k.." gauge increased",t)
            check(gauge.Remaining.TextFits and gauge.Caption.TextFits,k.." gauge clipped",t)
            prev[k]=fill
        end
        for p,s in ship do
            if s.Parent~=p or not p:IsDescendantOf(stage.S) then check(false,"Lost finish",t) break end
        end
        if m:GetAttribute("OrbitView") then
            r.orbit+=1
            check(m:GetAttribute("CloudMist")==0 and m:GetAttribute("CloudMaskS")==0,"Orbit weather",t)
        end
        -- Use the actual orbit scene because OrbitView can lag a camera cut.
        if workspace:FindFirstChild("Flight16Orbit") then
            local _,alt=R.space(t)
            local k=1-R.ease(alt,13,82)
            check(math.abs(L.FogEnd-(6250-4760*k))<.1 and math.abs(L.FogStart-(4900-4575*k))<.1,"Orbital fog changed",t)
            r.spaceFog+=1
        elseif workspace.CurrentCamera.CFrame.Y<1320 then
            check(L.FogStart==1050 and L.FogEnd==8400,"Ground visibility",t)
            r.surfaceFog+=1
        end
        local mist=m:GetAttribute("CloudMist")>.4
        if mist and not inCloud then r.passages+=1 end
        inCloud=mist
        r.released=math.max(r.released,m:GetAttribute("Released") or 0)
        if checkpoints[idx] and t>=checkpoints[idx] then
            table.insert(r.readings,{t=t,B=hud.B.Propellant.Remaining.Text,S=hud.S.Propellant.Remaining.Text})
            idx+=1
        end
    end
    if t>=252 or os.clock()-start>315 then
        conn:Disconnect()
        r.seconds=os.clock()-start r.finish=t
        check(t==252 and m:GetAttribute("State")=="Complete","Completion",t)
        check(r.released==24 and r.orbit>30,"Orbital phase",t)
        check(r.passages>=3,"Expected three cloud crossings",t)
        check(#r.readings==#checkpoints,"Missing gauge readings",t)
        f("walk")
        task.wait(2.2)
        r.returnState=m:GetAttribute("State")
        check(menu.Heading.TextColor3==stageColor.B,"Explore palette",t)
        check(L.FogStart==1050 and L.FogEnd==8400,"Explore visibility",t)
        check(r.returnState=="Walk" and pad.Parent==workspace.Starbase.Current,"Explore",t)
        for _,v in apron do check(v.Parent==ground and v.Transparency==0,"Hidden apron",t) end
        for k in stage do check(m:GetAttribute("CloudMask"..k)==0,"Stuck mask "..k,t) end
        result.Value=game.HttpService:JSONEncode(r)
        result:SetAttribute("Running",false)
    end
end)
return "Full mission started"
