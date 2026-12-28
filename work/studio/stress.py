"""Apply a known abnormal edge impulse in scratch Studio Play, then discard that simulation."""
from crashtest import *
code=r'''local w=workspace.FlightPlayback
local b=w.Director
local data=Instance.new("StringValue") data.Name="Stress" data.Parent=w
local function run()
    local t=game:GetService('RunService').PreRender
    local rate=.5
    b:Fire('speed',rate)
    b:Fire('mode',4)
    local contact=w:GetAttribute("TowerTime")
    b:Fire("seek",contact-.65)
    local function after(s)
       repeat t:Wait() until w:GetAttribute("Playhead")>=contact+s
    end
    after(1.23)
    b:Fire('pause')
    local roots=workspace["Active fragments"]
    local frozen=roots:GetAttribute('Count')
    b:Fire('speed',.25)
    b:Fire('pause')
    after(1.5)
    b:Fire('speed',1)
    after(2.9)
    local before=roots:GetAttribute("ReboundsLimited")
    local part
    for _,p in workspace["Flight debris"]:GetDescendants() do
        if p:IsA('MeshPart') and not p.Anchored and p.Position.Y>160 and p.CollisionGroup=="F16Shards" and p.AssemblyRootPart==p then
            part=p break
        end
    end
    assert(part,'No airborne shard')
    local original=part.Position
    local vy=part.AssemblyLinearVelocity.Y
    part.AssemblyLinearVelocity=Vector3.new(-23,540,38)
    part.AssemblyAngularVelocity=Vector3.new(95,-20,68)
    local peak=original.Y
    local last=w:GetAttribute("Playhead")
    local watch=0
    local corrected=nil
    local checked=0
    repeat
        t:Wait()
        checked+=1
        peak=math.max(peak,part.Position.Y)
        if w:GetAttribute('Playhead')-last>.32 and not corrected then
            corrected=part.AssemblyLinearVelocity.Y
            watch=part.AssemblyAngularVelocity.Magnitude
        end
    until w:GetAttribute('State')=='Complete'
    local ret={pauseCount=frozen,initialVy=vy,extraVy=540,correctedVy=corrected,correctedSpin=watch,
        contactsLimited=roots:GetAttribute("ReboundsLimited")-before,positionRise=peak-original.Y,checked=checked,endY=part.Position.Y,
        terminated=roots:GetAttribute('Expired'),peak=roots:GetAttribute('Peak'),releases=roots:GetAttribute('Flights')}
    b:Fire("launch")
    t:Wait() t:Wait()
    ret.afterReset=#roots:GetChildren()
    ret.gravity=workspace.Gravity
    return ret
end
task.spawn(function()
    local ok,out=pcall(run)
    data.Value=game:GetService("HttpService"):JSONEncode(if ok then out else {error=tostring(out)})
end)
return 'started' '''
def exercise(c,name):
    print(c.exec(code),flush=True)
    time.sleep(17)
    for i in range(32):
        r=c.exec("return workspace.FlightPlayback.Stress.Value")
        if '{' in r:break
        time.sleep(.5)
    print('Injected edge impulse',r[:600],flush=True)
    a=json.loads(r)
    (here/(name+'stress.json')).write_text(json.dumps(a,indent=1))
    assert not a.get('error') and a['correctedVy']<=72 and a['correctedSpin']<=52 and a['contactsLimited']>0
    assert a['endY']<108 and a['positionRise']<175 and a['afterReset']==1 and abs(a['gravity']-196.2)<.1 and a['releases']==1012
    assert a['pauseCount']==0 and a['terminated']==0
if __name__=='__main__':
    name=sys.argv[1]
    assert name in ('LocalRun29','LocalRun30')
    with Project(name+'.rbxlx') as c:
        try:
            start(c)
            exercise(c,name)
        finally:c.play(False)
