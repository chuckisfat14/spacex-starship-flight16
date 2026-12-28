"""Check returning to walk from orbit, a moving carrier, and a completed catch in Studio."""
from mission_test import *
def check(c,n):
    stock=json.loads((here/f'stockTracks{n}.json').read_text())['clips']
    results={}
    for k,t,restart,label in [('S',135,False,'orbit'),('B',151,True,'truckReset'),('S',252,False,'postCatch')]:
        fire(c,"f('mode',8) f('speed',1) f('angle',0) jump(-10)",.36)
        c.exec("task.delay(.09,function() workspace.FlightPlayback.Director:Fire('walk') end)")
        time.sleep(.82)
        a=fire(c,f"clip('{k}',true)",.83)
        assert a['State']=='Walk' and a['Location']=='Pad 2'
        src=f"local stage,jumpTo,restartFirst='{k}',{t},{str(restart).lower()}\n"+(here/'ride_return.luau').read_text()
        raw=c.exec(src)
        print(label,raw[:690],flush=True)
        d=results[label]=json.loads(raw)
        (here/f'return{n}.json').write_text(json.dumps(results,indent=1))
        assert d['same'] and d['free'] and d['motors']>=6 and d['noSocket'] and d['noTether']
        assert d['rideSockets']==5 and d['rideState']=='Ragdoll' and abs(d['rideTime']-t)<2
        assert d['frame']==('Orbit' if label=='orbit' else 'Pad')
        assert d['returnState']=='Walk' and d['distance']>2 and d['idle']
        assert d['walk']['WalkAnim']==stock['walking']['WalkAnim']
    print('All three ride exits returned to default locomotion',flush=True)
if __name__=='__main__':
    n=int(sys.argv[1])
    assert n in (59,60)
    with Project(f'LocalRun{n}.rbxlx') as c:
        assert 'Mode: Edit' in c.status()
        try:
            start(c)
            check(c,n)
        finally:
            c.play(False)
