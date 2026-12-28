-- Only for an isolated, muted Studio Play client after loading.
assert(game:GetService("RunService"):IsStudio() and game:GetService("RunService"):IsClient())
assert(game.PlaceId==0 and game.ReplicatedStorage:FindFirstChild("SilentTest") and game.SoundService["Flight 16 mix"].Volume==0)
assert(workspace.FlightPlayback:GetAttribute("Version")=="PublishHD-2")
local cinema=require(game.ReplicatedStorage.Cinema)
local reduced=game:GetService("GuiService").ReducedMotionEnabled
local cam={FieldOfView=47}
local rows={}
local function measure(b,s,d,free,orbit,fov)
    cam.FieldOfView=fov
    local peak,rms,limit=0,0,0
    local coeff=540/math.tan(math.rad(fov/2))
    local st={cam=if free then 5 else 0,inOrbit=orbit}
    for i=1,1200 do
        cam.CFrame=CFrame.identity
        limit=cinema.vibration({},cam,st,i/60,b,d,s,d)*coeff
        local v=cam.CFrame.LookVector.Y*coeff
        peak=math.max(peak,math.abs(v))
        rms+=v*v
    end
    assert(peak<=2 and rms>=0 and peak<=limit+.001)
    if (b+s==0 or d>=650 or reduced) then assert(peak==0) end
    table.insert(rows,{load=b+s,ship=s,metres=d,free=free,orbit=orbit,peak=peak,rms=math.sqrt(rms/1200),limit=limit,fov=fov})
end
for _,p in {0,1,3,6,13,33} do measure(p,0,16,false,false,47) end
for _,d in {0,63,100,200,350,500,650,1200} do measure(33,0,d,true,false,47) end
for _,f in {8,26,87,120} do measure(33,0,16,false,false,f) end
measure(0,6,16,false,false,47)
measure(0,6,16,true,true,47)
return {reducedMotion=reduced,results=rows}
