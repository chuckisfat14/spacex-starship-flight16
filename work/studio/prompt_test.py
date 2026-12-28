from mission_test import *
def run(n):
    with Project('LocalRun'+str(n)+'.rbxlx') as c:
        start(c)
        try:
            def defer(code):
                print(c.exec("task.delay(.1,function() local d=workspace.FlightPlayback "+code+" end)"))
                time.sleep(.87)
            w=fire(c)
            if w["State"]!='Walk':defer("d.Director:Fire('mode',8) task.wait(.1) d.Director:Fire('walk')")
            for k in 'BS':
                defer(f"d.RiderTest:Fire('{k}',true)")
                for side in ['attach','letgo']:
                    if side=='letgo':defer(f"d.RiderTest:Fire('{k}')")
                    name=f'prompt{n}_{k}_{side}'
                    raw=c.exec((here.parent/'ride/studio_prompt.luau').read_text(encoding='utf8'))
                    (here/(name+'.json')).write_text(raw,encoding='utf8')
                    print(name,raw[:570],flush=True)
                    c.shot(name)
                defer("d.Director:Fire('choice',1)")
            defer("d.Director:Fire('mode',8)")
        finally:print(c.log()[-570:])
if __name__=='__main__':run(int(sys.argv[1]))
