from mission_test import *
def walk(c,route,version):
    w=fire(c)
    if w["State"]=="Walk":
        c.exec("task.delay(.11,function() workspace.FlightPlayback.Director:Fire('walk') end)")
        time.sleep(.75)
    c.exec("task.delay(.11,function() workspace.FlightPlayback.Director:Fire('walk') end)")
    time.sleep(.86)
    answer=c.exec(f'local route="{route}"\n'+(here.parent/'ride/studio_walk.luau').read_text(encoding='utf8'))
    print(route,answer[:200],flush=True)
    key=f'walk{version}_{route}'
    moments=[]
    for k in range({'B':10,'lift':21,'stairs':49}[route]):
        time.sleep(2 if k<2 else 2.95)
        state=fire(c,'',.04)
        moments.append(state)
        out=(here/(key+'.json'))
        out.write_text(json.dumps(moments,indent=2),encoding='utf8')
        print(route,k,state.get('WalkQA','-'),state.get('WalkQAStep','-'),state.get('RiderStage','-'),flush=True)
        if k in (0,2,5,12,19,24) or state.get("WalkQA")!="Moving":c.shot(key+f'_{k:02d}')
        if state.get("WalkQA")!="Moving":break
    if state.get('WalkQA')=='Passed':
        start=time.monotonic()
        while time.monotonic()-start<30:
            a=fire(c,'',.32)
            if a['Time']>.6:
                take(c,key+'_up','',1.32)
                break
            if a['Time']<-10:break
if __name__=='__main__':
    with Project(f"LocalRun{sys.argv[1]}.rbxlx") as c:
        start(c)
        try:
            for route in sys.argv[2:]:walk(c,route,sys.argv[1])
        finally:
            print(c.log()[-1275:],flush=True)

