-- Exercise real mesh transforms, chapter jumps and switches into the damage studies.
local rs=game:GetService("ReplicatedStorage")
local run=game:GetService("RunService")
local m=workspace.FlightPlayback
assert(run:IsStudio() and run:IsClient() and game.PlaceId==0 and rs.SilentTest.Value)
assert(m:GetAttribute("Version")=="PublishHD-7.1" and game.SoundService["Flight 16 mix"].Volume==0)
local out={issues={},axes=0,maxError=0,poses=0,studies=0}
local function f(...) m.Director:Fire(...) end
local function check(good,label)
    if not good and #out.issues<12 then table.insert(out.issues,label) end
end
local function seek(t,c)
    f("seek",t) f("angle",c) f("pause")
    task.wait(.19)
end
local vector=require(rs.Vectoring)
f("mode",8) f("lighting",0)
seek(-8,0)
local b,s=workspace.Booster23,workspace.Ship43
local links={B=vector.collect(b,"B"),S=vector.collect(s,"S")}
for k,item in links do
    local ids={}
    for _,row in item.parts do ids[row[2]]=true end
    for id=if k=="B" then 1 else 4,if k=="B" then 13 else 6 do
        check(ids[id],k..id.." missing steering hardware")
        if ids[id] then out.axes+=1 end
    end
end
local function compare(k,t)
    local root=(if k=="B" then b else s):GetPivot()
    for _,row in links[k].parts do
        local desired=root*vector.pose(k,row[2],t)*row[3]
        local real=row[1].CFrame
        local delta=(real.Position-desired.Position).Magnitude
        out.maxError=math.max(out.maxError,delta)
        out.poses+=1
        check(delta<.05 and real.UpVector:Dot(desired.UpVector)>.99999 and
            real.RightVector:Dot(desired.RightVector)>.99999,k..row[2].." misaligned at "..t)
    end
end
for _,t in {19,21,22.3,23.6,26,58.2,62.2,64.3} do seek(t,1) compare("B",t) end
for _,t in {215.4,217,219,222.8,232.8,221,214.5} do seek(t,4) compare("S",t) end
local ui=game.Players.LocalPlayer.PlayerGui.Pad02.Film.Telemetry.Stages
for _,mode in {1,2,3,4,5} do
    f("mode",8)
    if mode%2==1 then seek(26,3) else seek(106,4) end
    f("mode",mode)
    local graze=mode==2 or mode==3
    seek(if graze then 24 else 10,0)
    check(m:GetAttribute("CloudMist")==0 and not m:GetAttribute("OrbitView"),"Scene leak "..mode)
    for k,stage in {B=b,S=s} do
        local visible=not graze or (if mode==2 then k=="S" else k=="B")
        check((stage.Parent==workspace)==visible and ui[k].Visible==visible,"Visibility "..k..mode)
        check(m:GetAttribute("CloudMask"..k)==0,"Cloud occlusion "..k..mode)
        if visible then
            local expect=if graze then "—" elseif k=="S" then "100%" else "47%"
            check(ui[k].Propellant.Remaining.Text==expect,"Gauge "..k..mode)
            compare(k,10)
        end
    end
    out.studies+=1
end
f("choice",14) task.wait(.3)
check(m:GetAttribute("Playhead")>206 and b.Parent==workspace and s.Parent==workspace,"Ship catch chapter")
f("walk") task.wait(1.1)
check(m:GetAttribute("State")=="Walk" and not ui.Visible,"Explore")
check(#workspace.Starbase.Current.PadTwo_L0:GetChildren()==2,"Apron")
return game.HttpService:JSONEncode(out)
