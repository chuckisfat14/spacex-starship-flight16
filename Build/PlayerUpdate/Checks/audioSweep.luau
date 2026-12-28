-- Only for a muted local Play session with the HD update.
assert(game:GetService("RunService"):IsStudio() and game:GetService("RunService"):IsClient())
assert(game.PlaceId==0 and game.ReplicatedStorage:FindFirstChild("SilentTest"))
local m=workspace.FlightPlayback
local mix=game.SoundService["Flight 16 mix"]
assert(mix.Volume==0 and m:GetAttribute("Version")=="PublishHD-2")
local io=game:GetService("UserInputService")
local r={frames=0,silent={},stalls=0,ambientStops=0,engineStops=0,roarChecks=0,roomChecks=0,focusChanges={},minRoar=9999,minStatic=9999}
local function time() return m:GetAttribute("Playhead") end
local gain=io.WindowFocused:Connect(function() table.insert(r.focusChanges,{time(),true}) end)
local loss=io.WindowFocusReleased:Connect(function() table.insert(r.focusChanges,{time(),false}) end)
m.Director:Fire("mode",8) m.Director:Fire("speed",1)
m.Director:Fire("launch")
local max=os.clock()+29
task.wait(.31)
while time()<16.57 and os.clock()<max do
    game:GetService("RunService").Heartbeat:Wait()
    local t=time()
    local ambient=mix.Radio.PlaybackLoudness+mix.Static.PlaybackLoudness+mix.Airband.PlaybackLoudness
    local roar=mix["B23 foundation"].PlaybackLoudness+mix["B23 roar"].PlaybackLoudness+mix["B23 breakup"].PlaybackLoudness
    local full=t>=-.44 and t<=16.39
    if ambient<1 or (full and roar<1) then
        r.stalls+=1
        if #r.silent<10 then table.insert(r.silent,{t,ambient,roar}) end
    end
    if not mix.Radio.Playing or not mix.Static.Playing or not mix.Airband.Playing then r.ambientStops+=1 end
    if full then
        r.roarChecks+=1
        if not mix["B23 roar"].Playing or not mix["B23 foundation"].Playing or not mix["B23 breakup"].Playing then r.engineStops+=1 end
        r.minRoar=math.min(roar,r.minRoar)
    end
    if t< -2.4 then r.roomChecks+=1 end
    r.minStatic=math.min(ambient,r.minStatic)
    r.frames+=1
end
gain:Disconnect() loss:Disconnect()
r.ended=time()
return r
