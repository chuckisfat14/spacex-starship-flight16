-- Inspect the actual HUD and the three static sources upstream of the local mute.
local run=game:GetService("RunService")
local rs=game:GetService("ReplicatedStorage")
local m=workspace.FlightPlayback
local mix=game.SoundService["Flight 16 mix"]
assert(run:IsStudio() and run:IsClient() and game.PlaceId==0 and rs.SilentTest.Value)
assert(m:GetAttribute("Version")=="PublishHD-7.1" and mix.Volume==0)
local hud=game.Players.LocalPlayer.PlayerGui.Pad02.Film.Telemetry.Stages
local F,R=require(rs.Flight),require(rs.Recovery)
local slots=require(rs.Nozzles)
local report={issues={},active=0,idle=0,checks=0,readings={},colors={}}
local function f(...) m.Director:Fire(...) end
local function check(ok,why)
    if not ok and #report.issues<12 then table.insert(report.issues,why.." @ "..m:GetAttribute("Playhead")) end
end
f("mode",8) f("speed",1)
F.prepare(8)
local blue=hud.S.Propellant.Track.Fill.BackgroundColor3
local orange=hud.B.Propellant.Track.Fill.BackgroundColor3
assert(blue==Color3.fromRGB(134,223,236))
assert(orange==Color3.fromRGB(255,194,111))
local function sample(label,t,view,sound)
    f("seek",t) f("angle",view) f("pause")
    task.wait(.26)
    local row={time=t}
    for _,k in {"B","S"} do
        local on=0
        for id in ipairs(slots[k]) do
            local dot=hud[k]["Engine"..id]
            local firing=F.thrust(k,id,t)>.05
            local color=if firing then hud[k].Propellant.Track.Fill.BackgroundColor3 else Color3.fromRGB(188,210,221)
            check(dot.BackgroundColor3==color,k.." engine "..id.." color")
            check(math.abs(dot.BackgroundTransparency-(if firing then 0 else .59))<.001,k.." opacity")
            if firing then
                on+=1 report.active+=1
                row[k.."Color"]=dot.BackgroundColor3:ToHex()
                report.colors[k]=row[k.."Color"]
            else report.idle+=1 end
        end
        row[k]=on
    end
    for _,name in {"Static","Airband","Radio"} do
        local s=mix[name]
        if sound~=nil then
            check(s.Playing==sound and (s.Volume>0)==sound,label.." "..name)
            report.checks+=1
        end
        row[name]=s.Volume
    end
    report.readings[label]=row
end
sample("pad",-5,1,true)
sample("launch",3,1,true)
sample("both",21,1,nil)
sample("shipAscent",33,4,true)
sample("boosterCamera",52.802,1,true)
sample("shipCamera",52.802,4,false)
sample("groundCamera",52.802,3,nil)
sample("onboardCamera",52.802,2,false)
sample("boosterBurn",R.boostCatch-.5,1,true)
sample("boosterFade",R.boostCatch-.06,1,true)
sample("boosterCaught",R.boostCatch,1,false)
sample("mount",83,1,false)
sample("convoy",139,1,false)
sample("orbit",151,4,false)
sample("shipBurn",218,4,true)
sample("shipFinal",R.shipCatch-.5,4,true)
sample("shipFade",R.shipCatch-.06,4,true)
sample("shipCaught",R.shipCatch,4,false)
sample("service",249,4,false)
sample("rewind",62,1,true)
sample("restart",-5,1,true)
local rows=report.readings
check(rows.boosterFade.Static<rows.boosterBurn.Static and rows.shipFade.Static<rows.shipFinal.Static,"Catch fade")
check(rows.launch.B==33 and rows.shipAscent.S==6 and rows.service.S==0,"Engine counts")
local controls=hud.Parent.Parent.Controls
local idle=Color3.fromRGB(246,249,251)
report.buttons={}
report.panels={}
local function panels(name,exploring)
    local index=controls.Index
    local sensors=controls.Parent["Vehicle instruments"]
    local chart=controls.Parent["Tower map"]
    local color=if exploring then orange else blue
    local head=if exploring then orange else Color3.fromRGB(244,248,252)
    local function themed(c) return if exploring then c.R>c.B else c.B>c.R end
    local choices=0
    check(index.Visible and not sensors.Visible and not chart.Visible,"Menu stacking")
    check(index.Heading.TextColor3==color and themed(index.BackgroundColor3),"Menu palette")
    for _,row in index:GetChildren() do
        if row:IsA("TextButton") and row.Visible and row.Name:match("^Choice%d+$") then
            check(themed(row.BackgroundColor3) and themed(row.Hint.TextColor3),"Row tint")
            if row.BackgroundTransparency<.7 then
                choices+=1
                check(row.Title.TextColor3==color,"Choice accent")
            end
        end
    end
    check(choices==1,"Highlighted destination")
    f("scenes") task.wait(.23)
    check(not index.Visible and sensors.Visible and chart.Visible,"Instrument stacking")
    for _,sheet in {sensors,chart} do
        check(sheet.Heading.TextColor3==head and themed(sheet.BackgroundColor3),"Sheet title")
        check(themed(sheet.Divider.BackgroundColor3),"Separator")
        for _,button in sheet:GetChildren() do
            if button:IsA("TextButton") then
                check(themed(button.BackgroundColor3) and button.TextColor3==head,"Sheet controls")
            end
        end
    end
    check(themed(chart.Chart.BackgroundColor3),"Chart tint")
    check(sensors.B23.Online.BackgroundColor3==orange and sensors.S43.Online.BackgroundColor3==blue,"Stage identity")
    check(chart.B23.TextColor3==orange and chart.S43.TextColor3==blue,"Map identity")
    report.panels[name]={menu=index.Heading.TextColor3:ToHex(),choices=choices,
        sensors=sensors.Heading.TextColor3:ToHex(),chart=chart.Chart.BackgroundColor3:ToHex(),
        reset=chart.Reset.TextColor3:ToHex(),button=chart.Reset.BackgroundColor3:ToHex()}
end
local function inspect(name,exploring,selected)
    task.wait(.16)
    local color=if not selected then idle elseif exploring then orange else blue
    for _,key in {"scenes","sensors","map"} do
        check(controls[key].TextColor3==color,key.." in "..name)
    end
    check(controls.walk.Text==(if exploring then "Launch" else "Explore"),"Mode")
    check(controls.walk.TextColor3==Color3.fromRGB(255,112,114),"Action red")
    check(controls.audio.TextColor3==idle and controls.lighting.TextColor3==idle,"Neutral controls")
    check(controls.free.Visible~=exploring and controls.view.Visible~=exploring,"Camera controls")
    report.buttons[name]=controls.map.TextColor3:ToHex()
    if selected then panels(name,exploring) end
end
f("walk") f("sensors",false) f("map",false)
inspect("exploreIdle",true,false)
f("sensors",true) f("map",true) f("scenes")
inspect("explore",true,true)
f("launch") f("scenes")
inspect("launch",false,true)
f("sensors",false) f("map",false)
inspect("launchIdle",false,false)
f("free") task.wait(.16)
check(controls.free.TextColor3==blue,"Free camera")
f("walk") f("sensors",true) f("map",true) f("scenes")
inspect("return",true,true)
f("sensors",false) f("map",false)
return game.HttpService:JSONEncode(report)
