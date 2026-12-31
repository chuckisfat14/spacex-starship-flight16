-- Exercise the Explore palette after travelling to a different destination.
local run=game:GetService("RunService")
local m=workspace.FlightPlayback
assert(run:IsClient() and run:IsStudio() and game.PlaceId==0 and game.ReplicatedStorage.SilentTest.Value)
assert(m:GetAttribute("Version")=="PublishHD-7.1" and game.SoundService["Flight 16 mix"].Volume==0)
local function f(...) m.Director:Fire(...) end
local film=game.Players.LocalPlayer.PlayerGui.Pad02.Film
local controls=film.Controls
local function read()
    f("mode",8) f("walk") f("lighting",1) f("sensors",true) f("map",true) f("choice",6)
    task.wait(2.1)
    assert(m:GetAttribute("State")=="Walk" and m:GetAttribute("Illumination")=="Night")
    local map=film["Tower map"]
    assert(film["Vehicle instruments"].Visible and map.Visible)
    assert(map.Heading.TextColor3:ToHex()=="ffc26f")
    local axis,grid=0,0
    for _,obj in map.Chart.World.Coordinates:GetChildren() do
        if obj.Name~="Segment" then continue end
        if obj.Color==Color3.fromRGB(201,145,86) then axis+=1 end
        if obj.Color==Color3.fromRGB(116,83,52) then grid+=1 end
    end
    assert(axis==3 and grid>0)
    f("scenes") task.wait(.4)
    local index=controls.Index
    assert(index.Choice6.Title.TextColor3:ToHex()=="ffc26f" and index.Choice1.Title.TextColor3:ToHex()=="f6f9fb")
    assert(index.Choice6.Title.Text==m:GetAttribute("Location"))
    return {state=m:GetAttribute("State"),location=m:GetAttribute("Location"),light=controls.lighting.Text,
        axis=axis,grid=grid,selected=index.Choice6.Title.TextColor3:ToHex()}
end
local ok,result=pcall(read)
f("choice",1) f("lighting",0) f("sensors",false) f("map",false) f("mode",8)
assert(ok,result)
return game.HttpService:JSONEncode(result)
