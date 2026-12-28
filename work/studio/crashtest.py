"""Verify tower response, scene changes and restoration inside a project Studio test place."""
from control import *
def start(c):
    if 'Mode: Edit' in c.status(): c.play()
    for _ in range(90):
        time.sleep(1.25)
        log=c.log()
        if "F16 READY" in log or "F16 FAILED" in log or "Stack End" in log:break
    print(log[-1350:],flush=True)
    assert "F16 READY" in log and "F16 FAILED" not in log
    return log
def do(c,req="",after=.22):
    res=c.exec('''local w=workspace.FlightPlayback
    local b=w.Director
    local function invoke() '''+req+''' end
    invoke()
    task.wait('''+str(after)+''')
    local d=workspace:FindFirstChild('Tower damage')
    local q=w:GetAttributes()
    local f=0 local h=0
    for _,p in workspace.Tower2:GetDescendants() do if p:IsA('MeshPart') then f+=1 if p.Transparency>=.99 then h+=1 end end end
    local v=d and d:GetAttributes() or {}
    v.state=q.State v.t=q.Time v.stage=q.TowerStage v.h=q.TowerTime v.speed=q.TowerSpeedMps v.id=q.Scenario
    v.hidden=h v.visible=f-h v.location=q.Location
    v.b=workspace:FindFirstChild('Booster23')~=nil v.s=workspace:FindFirstChild('Ship43')~=nil
    return game:GetService("HttpService"):JSONEncode(v)''')
    try:return json.loads(res.strip())
    except Exception: print(res[:410],flush=True);return {}
def test(c,name,modes):
    log=start(c)
    report={'init':log[-1200:],'views':{}}
    def gather(tag,req="",after=.18,shot=True):
        obj=do(c,req,after)
        print(tag,json.dumps(obj)[:680],flush=True)
        if shot:c.shot(name+tag)
        report['views'][tag]=obj
        (here/(name+'test.json')).write_text(json.dumps(report,indent=1))
        return obj
    gather('List','b:Fire("scenes")')
    for num in modes:
        if num=='city':
            gather('walk','task.delay(.18,function() b:Fire("walk") end)',.5,False)
            gather('pad','',.9)
            gather('fly','task.delay(.1,function() b:Fire("view") end)',.5)
            gather('places','b:Fire("scenes")')
            continue
        i=int(num)
        o=gather(num+'Start','b:Fire("mode",'+num+')',.37)
        if i==1:continue
        if not o.get('h'):break
        def at(offset):return 'b:Fire("seek",w:GetAttribute("TowerTime")+('+str(offset)+'))'
        gather(num+'Pre',at(-.93),.34)
        gather(num+'Hit',"",.81)
        gather(num+'Fall',"",1.56)
        gather(num+'Floor',"",2.34)
        gather(num+'Pile',at(9.04 if i>3 else 6.7),.28)
        gather(num+'Back',at(-.53),.14,False)
        gather(num+'After',at(9.1 if i>3 else 7.8),.24,False)
        gather(num+'Clean','b:Fire("mode",1)',.26,False)
    report['log']=c.log()[-3500:]
    print(report['log'][-900:],flush=True)
    (here/(name+'test.json')).write_text(json.dumps(report,indent=1))
if __name__=='__main__':
    name=sys.argv[1]
    with Project(name+'.rbxlx') as c:
        try:test(c,name,sys.argv[2:] or ['2','3','4','5','city'])
        finally:c.play(False)
