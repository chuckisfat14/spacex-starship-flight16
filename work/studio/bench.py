"""Client-side playtests. Each run measures the render interval across a single impact window."""
from crashtest import *
import statistics,math
def measure(c,mode,profile,hold=None):
    pkg=f'''local mode={mode}
    local preset="{profile}"
    local w=workspace.FlightPlayback
    local b=w.Director
    local service=game:GetService('RunService')
    local stats=game:GetService('Stats')
    local old=w:FindFirstChild('Bench')
    if old then old:Destroy() end
    local node=Instance.new("StringValue")
    node.Name="Bench"
    node.Parent=w
    local function trial()
        if preset~="authored" then b:Fire('physics',preset) end
        b:Fire('mode',if mode==7 then 1 else mode)
        local t0=w:GetAttribute("TowerTime") or w:GetAttribute(if mode==1 then 'ImpactB' else 'ImpactS')
        b:Fire('seek',t0-2.47)
        local started=os.clock()
        local sampled=-3
        local frames={{}}
        local checks={{}}
        local peak=0
        local function stat(k)
            local ok,v=pcall(function()return stats[k] end)
            return if ok and type(v)=='number' then v else -1
        end
        for i=1,5500 do
            local dt=service.PreRender:Wait()
            local t=(w:GetAttribute('Playhead') or w:GetAttribute('Time') or 0)-t0
            if t< -2.49 or t>17 then if os.clock()-started>2 then break else continue end end
            if t>=-2.36 then 
                table.insert(frames,{{math.floor(t*1000+.5),math.floor(dt*100000+.5)/100}})
            end
            if t>sampled+.17 then
                sampled=t
                local live=workspace:FindFirstChild('Active fragments')
                local v=live and live:GetAttributes() or {{}}
                v.t=math.round(t*1000)/1000
                v.sim=stat("PhysicsStepTimeMs")
                v.core=stat("HeartbeatTimeMs")
                v.solids=stat("MovingPrimitivesCount")
                v.touch=stat('ContactsCount')
                table.insert(checks,v)
            end
            if t>{'7.15' if mode in [2,3] else '9.87'} or os.clock()-started>22 or w:GetAttribute("State")=='Complete' then break end
        end
        local tower=workspace:FindFirstChild('Tower damage')
        return {{mode=mode,profile=preset,selected=w:GetAttribute('DebrisMode'),elapsed=os.clock()-started,start=t0,frames=frames,checks=checks,tower=tower and tower:GetAttributes()}}
    end
    task.spawn(function()
        local ok,data=pcall(trial)
        node.Value=game:GetService("HttpService"):JSONEncode(if ok then data else {{error=tostring(data)}})
    end)
    return 'ok' '''
    r=c.exec(pkg)
    if 'ok' not in r: print('Launch issue',r[:188])
    time.sleep(8 if mode in [2,3] else 11.45)
    for i in range(14):
        d=c.exec('return workspace.FlightPlayback.Bench.Value')
        if '{' in d:break
        time.sleep(.7)
    try:
        val=json.loads(d.strip())
    except Exception:
        print('Bad JSON',d[:224],d[-80:],len(d))
        size=int(c.exec('return #workspace.FlightPlayback.Bench.Value'))
        d=''.join(c.exec('return workspace.FlightPlayback.Bench.Value:sub(%s,%s)'%(j+1,j+4700)).strip() for j in range(0,size,4700))
        val=json.loads(d)
    if 'error' in val:raise ValueError(val)
    return val
def analyze(val):
    frames=val['frames']
    summary={}
    for key,a,b in [('pre',-1980,0),('impact',0,1850),('moving',1850,5000),('tail',5000,9800),('all',0,9800)]:
        ms=sorted(row[1] for row in frames if a<=row[0]<b)
        if not ms:continue
        n=len(ms)
        summary[key]={'n':n,'fps':round(1000/statistics.mean(ms),2),'p50':ms[n//2],'p95':ms[math.floor(.95*n)],'p99':ms[math.floor(.99*n)],'max':max(ms),'over33':sum(d>33.4 for d in ms),'over50':sum(d>50 for d in ms)}
    for key in ['solids','sim','core','touch','Count','Peak','Expired','MaxRadius','PeakRise','Velocity','Grounded','Flights','Below']:
        seq=[d.get(key) for d in val['checks'] if d.get(key)!=None]
        if seq:summary[key]=round(max(seq),3)
    return summary
def batch(name,args):
    with Project(name+'.rbxlx') as c:
        try:
            start(c)
            for a in args:
                case=a.split('_')[0]
                preset,num=case[:-1],int(case[-1])
                report=measure(c,num,preset)
                metrics=analyze(report)
                print(name,a,report.get('selected'),metrics['all'],'sim',metrics.get('sim'),'moving',metrics.get('solids'),report['checks'][-1],flush=True)
                report['analysis']=metrics
                (here/(name+'_'+a+'.json')).write_text(json.dumps(report))
            print(c.log()[-880:],flush=True)
        finally:c.play(False)
if __name__=='__main__':batch(sys.argv[1],sys.argv[2:])

