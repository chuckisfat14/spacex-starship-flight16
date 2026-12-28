"""Run one take with no time jumps or changes to the vehicle or camera."""
from mission_test import *
def sample(n,rider='auto',photos=False):
    key=f'continuous{n}_{rider}'
    with Project(f'LocalRun{n}.rbxlx') as c:
        start(c)
        print('Preparing',key,flush=True)
        a=fire(c,"f('mode',8) f('speed',1) f('angle',0) f('lighting',0) jump(-10)",.38)
        assert a['Scenario']=='Double catch' and not a['Map'] and not a['Instruments']
        if rider in ('B','S'):
            c.exec("task.delay(.12,function() workspace.FlightPlayback.Director:Fire('walk') end)")
            time.sleep(.89)
            a=fire(c,f"clip('{rider}',true)",.79)
            check=c.exec(f"""
local w=workspace.FlightPlayback
local p=workspace.{('Ship43' if rider=='S' else 'Booster23')}.PrimaryPart:FindFirstChild('Board',true)
assert(p and p.Enabled and p.ActionText=='Attach' and p.Style==Enum.ProximityPromptStyle.Default)
task.delay(.06,function()
 p:InputHoldBegin()
 task.wait(p.HoldDuration+.24)
 p:InputHoldEnd()
end)
return 'Testing hold'""")
            print(check,flush=True)
            time.sleep(1.05)
            a=fire(c,'',.04)
            assert a.get('RiderStage')==rider and a.get('RiderSockets')==5 and a['Time']==-10 and a['RiderWaiting'],a
            if photos:c.shot(key+'Hang')
            begin="workspace.FlightPlayback.Director:Fire('launch')"
        else:begin="workspace.FlightPlayback.Director:Fire('pause')"
        result=c.exec((here/'flight_pass.luau').read_text().replace('return "Logging"',begin+'\nreturn "Logging"'))
        print('instrumentation',result,flush=True)
        assert "Logging" in result
        ticks=[-1,2,12,19,30,39,45,51,59,62,65,74,81,88,94,101,107,112,118,121,126,132,139,147,157,163,166,173,181,186,192,201,211,216,220,227,232,235,241,248,252]
        t0=time.monotonic();previous=-11
        last=0
        while time.monotonic()-t0<470:
            time.sleep(2.75 if photos else 8)
            status=c.exec("local w=workspace.FlightPlayback return game.HttpService:JSONEncode({t=w:GetAttribute('Time'),s=w:GetAttribute('State'),done=w.FlightQA:GetAttribute('Done'),ride=w:GetAttribute('RiderStage'),fix=w:GetAttribute('RiderCorrections'),length=w:GetAttribute('RiderLength')})")
            try:q=json.loads(status)
            except:print(status[:320]);print(c.log()[-730:]);raise
            t=q['t']
            if t>=last or q.get('done'):
                print(key,round(t,2),q['s'],q.get('ride','-'),q.get('fix','-'),flush=True)
                last=t+19
            if photos and ticks and t>=ticks[0]:
                c.shot(f'{key}_{round(t*100):05d}')
                while ticks and t>=ticks[0]:ticks.pop(0)
            if q.get('done'):break
            if t==previous and q['s'] in ('Menu','Paused','Walk','Fly'):raise RuntimeError(status)
            previous=t
        size=int(c.exec('return #workspace.FlightPlayback.FlightQA.Value'))
        pieces=[c.exec('return workspace.FlightPlayback.FlightQA.Value:sub(%d,%d)'%(j+1,j+5700)).strip() for j in range(0,size,5700)]
        result=json.loads(''.join(pieces))
        t=npStats(result['regions'])
        result['timing']=t
        print(t,result['gaps'],result['errors'],result.get('corrections'),result.get('maxLength'),flush=True)
        (here/(key+'.json')).write_text(json.dumps(result,indent=1))
        print(c.log()[-900:],flush=True)
        assert not result['errors'] and result['finish']>251.9
        assert result['gaps']['B']>0 and result['gaps']['S']>0
        if rider in ('S','B'):assert result.get('rider')==rider and result['maxLength']<9
def npStats(reg):
    data=[]
    for a in reg.values():
        for dt,n in a[5].items():data.extend([int(dt)]*n)
    data.sort()
    return dict(fps=round(len(data)/sum(v[1] for v in reg.values()),2),medianMs=data[len(data)//2],p95Ms=data[round(len(data)*.95)],p99Ms=data[round(len(data)*.99)],over50ms=sum(v[4] for v in reg.values()))
if __name__=='__main__':sample(sys.argv[1],sys.argv[2],'shots' in sys.argv)

