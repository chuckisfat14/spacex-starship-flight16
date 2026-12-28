"""One uninterrupted normal-speed playthrough. Does not change sound or use recording."""
from crashtest import *
code="""local w=workspace.FlightPlayback
local b=w.Director
local motion=workspace["Active fragments"]
local fullLog=Instance.new('StringValue')
fullLog.Name="Journey"
fullLog.Parent=w
local sound=game.SoundService["Flight 16 mix"]
local service=game:GetService("RunService")
local function run()
    b:Fire('launch')
    local times={}
    local started=os.clock()
    local span=-100
    local last=''
    local frames=0
    local worst=0
    local signals,classes,active={},{},{}
    local function sample()
        local h=w:GetAttribute("Playhead")
        local status=w:GetAttribute("State")
        if h-span<.18 and status==last then return end
        span=h last=status
        local peak=motion:GetAttribute("Peak") or 0
        local n=motion:GetAttribute("Count") or 0
        local b=workspace:FindFirstChild("Booster23")
        local s=workspace:FindFirstChild("Ship43")
        local shown=0
        for _,part in workspace.Tower2:GetDescendants() do
            if part:IsA('MeshPart') and part.Transparency<.1 then shown+=1 end
        end
        local voices=0
        for _,o in sound:GetChildren() do
            if o:IsA("Sound") and o.Playing and o.Volume>.0001 then
                voices+=1
                signals[o.Name]=true
            end
        end
        classes[status]=true
        local track=workspace.CurrentCamera.CFrame.Position
        table.insert(times,{playhead=h,phase=status,travelling=n,launched=motion:GetAttribute('Flights') or 0,
            peak=peak,grounded=motion:GetAttribute("Grounded") or 0,expired=motion:GetAttribute('Expired') or 0,gravity=workspace.Gravity,
            booster=b and b:GetPivot().Y or false,ship=s and s:GetPivot().Y or false,tower=shown,voices=voices,city=workspace.Starbase:GetAttribute("Status")})
    end
    repeat
        local dt=service.PreRender:Wait()
        frames+=1
        if frames>3 then worst=math.max(worst,dt) end
        sample()
    until w:GetAttribute('State')=='Complete' or os.clock()-started>110
    local info={elapsed=os.clock()-started,frames=frames,maxMs=worst*1000,states=classes,cues=signals,samples=times}
    b:Fire("reset")
    service.PreRender:Wait()
    service.PreRender:Wait()
    info.replay={booster=workspace.Booster23:GetPivot().Y,ship=workspace.Ship43:GetPivot().Y,roots=#motion:GetChildren(),
        gravity=workspace.Gravity,t=w:GetAttribute('Playhead')}
    b:Fire("pause")
    return info
end
task.spawn(function()
    local ok,v=pcall(run)
    fullLog.Value=game:GetService("HttpService"):JSONEncode(if ok then v else {error=tostring(v)})
end)
return 'go'"""
def tour(c,name):
    print(c.exec(code),flush=True)
    time.sleep(78)
    for i in range(45):
        d=c.exec('return #workspace.FlightPlayback.Journey.Value')
        if d.strip().isdigit() and int(d)>0:break
        time.sleep(1.1)
    n=int(d.strip())
    assert n>0,d
    print("Telemetry",n,flush=True)
    chunks=[c.exec(f"return workspace.FlightPlayback.Journey.Value:sub({i+1},{i+9500})").strip() for i in range(0,n,9500)]
    a=json.loads(''.join(chunks))
    (here/(name+'journey.json')).write_text(json.dumps(a,indent=1))
    assert 'error' not in a,a.get('error')
    print({k:v for k,v in a.items() if k!='samples'},flush=True)
    samples=a["samples"]
    assert all(r['tower']>0 and r['city']=='Ready' and r['expired']==0 for r in samples)
    assert len({r['tower'] for r in samples})==1
    assert all(abs(r["ship"]-r["booster"]-253.05)<.02 for r in samples if r["playhead"]<=4.99)
    assert a['replay']['roots']==1 and abs(a['replay']['gravity']-196.2)<.1
    assert 'Complete' in a['states'] and 'Hot staging' in a['states'] and 'All engines off' in a['states']
    assert len(a['cues'])==7,a['cues']
    assert samples[-1]['launched']==965 and samples[-1]['travelling']==0,samples[-1]
    assert abs(samples[-1]['gravity']-196.2)<.1
    print('Full playback verified',samples[-1],flush=True)
if __name__=='__main__':
    name=sys.argv[1]
    with Project(name+'.rbxlx') as c:
        try:
            start(c)
            tour(c,name)
            if len(sys.argv)>2:
                from fieldqa import run
                for arg in sys.argv[2:]:run(c,name,arg)
            print(c.log()[-620:],flush=True)
        finally:c.play(False)

