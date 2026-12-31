-- Standalone with the Luau CLI. Also exercises the live HUD on a muted v7 QA client.
local studio=game~=nil
if studio then
    local run=game:GetService("RunService")
    assert(run:IsClient() and run:IsStudio() and game.PlaceId==0)
    assert(game.ReplicatedStorage.SilentTest.Value and workspace.FlightPlayback:GetAttribute("Version")=="PublishHD-7.1")
end
local P=if studio then require(game.ReplicatedStorage.Propellant) else require("../Source/Propellant")
local function near(a,b,limit)
    assert(a~=nil and math.abs(a-b)<=limit,string.format("Got %s, expected %.3f within %.3f",tostring(a),b,limit))
end
local r={reference=0,samples=0,studios=0}
-- Independent samples from the recorded bars, including handoff, late coasts
-- and landing. Allow one displayed percentage point of smoothing.
for _,v in {
    {"B",2.53,98.01},{"B",19.13,89.86},{"B",47.47,70.22},
    {"B",90.83,41.38},{"B",119,22.57},{"B",140.50,11.91},
    {"B",146.7,13.17},{"B",155.9,7.73},{"B",163.33,4.18},
    {"B",174.77,1.04},{"B",191.43,.63},{"B",379.2,.42},{"B",395.70,.42},
    {"S",142.6,98.01},{"S",167.63,92.16},{"S",190.2,85.48},
    {"S",231.57,73.77},{"S",316.8,49.11},{"S",359.8,36.99},
    {"S",391.80,28},{"S",461.1,8.15},{"S",483.13,2.30},
    {"S",1541.37,1.04},{"S",77699.2,1.04},{"S",81089.67,1.04},
} do
    near(P.gauge(v[1],v[2]),v[3],1)
    r.reference+=1
end
local f={recovery=true,graze=false,hit={B=312,S=312},boosterOff=19,shipOff=22}
for _,k in {"B","S"} do
    local last=100
    for frame=-600,15120 do
        local level=P.sample(k,frame/60,f)
        assert(level>=0 and level<=last+1e-8,"Gauge jumped up or became negative")
        last=level
        r.samples+=1
    end
end
local seek={
    {-5,"100%","100%"},{10,"47%","100%"},{16.6,"12%","100%"},
    {22.76,"6%","90%"},{28.18,"<1%","79%"},{48,"<1%","40%"},
    {61,"<1%","15%"},{68,"<1%","1%"},{74,"<1%","1%"},
    {94,"<1%","1%"},{116,"0%","1%"},{163,"0%","1%"},
    {215,"0%","1%"},{232,"0%","1%"},{10,"47%","100%"},
}
for _,x in seek do
    for i,k in {"B","S"} do
        local q=P.text(P.sample(k,x[1],f))
        assert(q==x[i+1],k.." at "..x[1].." expected "..x[i+1]..", got "..q)
    end
end
f.recovery=false
f.hit={B=44,S=55}
for _,k in {"B","S"} do
    local cut=if k=="B" then f.boosterOff else f.shipOff
    near(P.sample(k,40,f),P.sample(k,cut,f),1e-6)
    assert(P.sample(k,f.hit[k],f)==nil)
    f.graze=true
    assert(P.sample(k,27,f)==nil)
    f.graze=false
end
if not studio then
    print("PASS",r.samples,"samples",r.reference,"references",#seek,"seeks")
    return r
end
local m=workspace.FlightPlayback
-- Studio's assistant and the running client can cache separate copies of
-- Flight. Use the mode requested below as the comparison state.
f.recovery=true
f.hit={B=312,S=312}
local gui=game.Players.LocalPlayer.PlayerGui.Pad02.Film.Telemetry.Stages
m.Director:Fire("mode",8)
task.wait(.1)
for _,x in seek do
    m.Director:Fire("seek",x[1])
    m.Director:Fire("pause")
    task.wait(.14)
    assert(gui.Visible and gui.Parent.Parent.Visible,"Hidden playback HUD")
    for i,k in {"B","S"} do
        local widget=gui[k].Propellant
        local amount=widget.Remaining
        assert(amount.Text==x[i+1],k.." at "..x[1].." displayed "..amount.Text)
        assert(amount.TextFits and widget.Caption.TextFits and not amount.TextWrapped,"Clipped gauge")
        assert(widget.Caption.AbsolutePosition.X+widget.Caption.AbsoluteSize.X<=amount.AbsolutePosition.X+1)
        local level=P.sample(k,x[1],f)
        local bar=widget.Track.Fill
        near(bar.Size.X.Scale,level*.01,.00001)
        assert(bar.Visible==(level>0))
        r.studios+=1
    end
end
r.viewport=tostring(workspace.CurrentCamera.ViewportSize)
return game.HttpService:JSONEncode(r)
