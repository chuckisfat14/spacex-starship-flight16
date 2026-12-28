"""Inspect movement envelopes and freeze & restore state from the integrated client."""
from crashtest import *
stats='''local w=workspace.FlightPlayback
local kin=workspace["Active fragments"]
local amounts=kin:GetAttributes()
amounts.clock=w:GetAttribute("Time")
amounts.state=w:GetAttribute("State")
amounts.mode=w:GetAttribute("DebrisMode")
amounts.location=w:GetAttribute("Location")
amounts.gravity=workspace.Gravity
amounts.dynamic=0
amounts.actual=0
amounts.below=0
local seen={}
local byGroup={}
local profile={}
local function add(o)
    if not o:IsA("BasePart") then return end
    if not o.Anchored then amounts.dynamic+=1 end
    if o.Position.Y< -66 and o.Name~='Backup grade' then amounts.below+=1 end
    local root=o.AssemblyRootPart
    if not root or seen[root] or root.CollisionGroup=="Default" then return end
    seen[root]=true
    local p=root.Position
    if not root.Anchored then amounts.actual+=1 end
    local gr=root.CollisionGroup
    if not byGroup[gr] then byGroup[gr]={count=0,sleeping=0,fast=0,barely=0,high=0,near=0,mid=0,distant=0,rad=0,layers=0,ymax=-200,xmin=5000,xmax=-5000,zmin=5000,zmax=-5000} end
    local g=byGroup[gr]
    g.count+=1
    local v=root.AssemblyLinearVelocity
    local r=(p*Vector3.new(1,0,1)).Magnitude
    if root.Anchored then g.sleeping+=1 end
    if v.Magnitude<3 then g.barely+=1 end
    if v.Magnitude>28 then g.fast+=1 end
    if p.Y>80 then g.high+=1 end
    if r<88 then g.near+=1 g.layers+=p.Y
    elseif r<225 then g.mid+=1
    else g.distant+=1 end
    g.rad=math.max(g.rad,math.round(r))
    g.ymax=math.max(g.ymax,math.round(p.Y))
    g.xmin=math.min(g.xmin,math.round(p.X)) g.xmax=math.max(g.xmax,math.round(p.X))
    g.zmin=math.min(g.zmin,math.round(p.Z)) g.zmax=math.max(g.zmax,math.round(p.Z))
end
for _,f in {"Tower damage","Flight debris","Active fragments"} do
    local group=workspace:FindFirstChild(f)
    if group then for _,p in group:GetDescendants() do add(p) end end
end
amounts.categories=byGroup
return game:GetService("HttpService"):JSONEncode(amounts)'''
def test(c,name,args):
    history={'intro':start(c)[-500:],'views':{}}
    def record(tag,shot=True):
        data=c.exec(stats)
        try:obj=json.loads(data)
        except Exception:print('failed',data[:500],flush=True);raise
        print(tag,round(obj['clock'],2),obj.get('state'),obj.get('actual'),obj.get('dynamic'),obj.get('below'),obj.get('MaxRadius'),obj.get('location'),flush=True)
        history['views'][tag]=obj
        if shot:c.shot(name+tag)
        (here/(name+'physics.json')).write_text(json.dumps(history,indent=2))
        return obj
    for a in args:
        i=int(a)
        q=do(c,"b:Fire('mode',"+a+");b:Fire('seek',(w:GetAttribute('TowerTime') or w:GetAttribute('ImpactB'))-1.02);b:Fire('hide')",.05)
        ht=q.get('h',44.744)
        guess=q['t']-ht
        startTime=time.perf_counter()-guess
        for off,tag in [(.47,'Ign'),(1.61,'Burst'),(3.29,'Rain'),(5.3,'Drop'),(8.64 if i>3 else 6.76,'Rest')]:
            time.sleep(max(0,off+startTime-time.perf_counter()))
            data=record(a+tag)
            startTime=time.perf_counter()-(data['clock']-ht)-.75
        if i in [1,4,5]:time.sleep(2.65);record(a+'Late')
        do(c,'b:Fire("walk")',.4)
        record(a+'Watch')
        do(c,'b:Fire("scenes")',.3)
        record(a+'Targets')
        do(c,'b:Fire("walk")',.3)
        do(c,'b:Fire("mode",1)',.25)
        record(a+'Reload',False)
    history['log']=c.log()[-1400:]
    print(history['log'][-670:],flush=True)
    (here/(name+'physics.json')).write_text(json.dumps(history,indent=2))
if __name__=='__main__':
    name=sys.argv[1]
    with Project(name+'.rbxlx') as c:
        try:test(c,name,sys.argv[2:] or ['4','5','1','3'])
        finally:c.play(False)

