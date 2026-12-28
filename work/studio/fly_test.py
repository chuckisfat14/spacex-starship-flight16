"""Exercise Fly mode through the Studio client in an isolated local test."""
from viewer_tests import *
def fly(n):
    assert n.isdigit() and int(n)>=69
    with Project(f'LocalRun{n}.rbxlx') as c:
        start(c)
        dest=here/f'flight{n}'
        dest.mkdir(exist_ok=True)
        fire(c,"f('mode',8) f('sensors',false) f('map',false) jump(-10)")
        click(c,'walk')
        time.sleep(.94)
        click(c,'view')
        def info():
            return json.loads(c.exec("""
local cam=workspace.CurrentCamera
local w=workspace.FlightPlayback
local p=game.Players.LocalPlayer.PlayerGui.Pad02.Film.Telemetry.FlyControls
task.wait(.23)
local a=cam.CFrame.Position
local b=cam.CFrame.LookVector
return game.HttpService:JSONEncode({pos={a.X,a.Y,a.Z},look={b.X,b.Y,b.Z},visible=p.Visible,rate=p.Fly7.Text,mode=w:GetAttribute('State')})
"""))
        def press(i,delay=.36):
            path='LocalPlayer.PlayerGui.Pad02.Film.Telemetry.FlyControls.Fly'+str(i)
            return mouse(c,[dict(action="moveTo",instance_path=path),dict(action="mouseButtonDown",mouse_button="left",instance_path=path),dict(action="wait",wait_time_ms=int(delay*1000)),dict(action="mouseButtonUp",mouse_button="left",instance_path=path)])
        log={}
        try:
            time.sleep(.85)
            log['start']=a=info()
            c.shot(f'flight{n}/Fly')
            assert a['visible'] and a['mode']=='Fly',a
            print(keyboard(c,['W','S','A','D','Q','E','Up','Left','Right','Down','F','L','T','J','V','I'])[:95])
            log['keys']=b=info()
            print(press(1)[:122])
            log['forward']=d=info()
            print(press(5)[:122])
            log['higher']=e=info()
            print(press(7,.12)[:122])
            log['speed']=r=info()
            log['still']=w=info()
            print(log,flush=True)
            assert a==b
            assert sum((x-y)**2 for x,y in zip(b['pos'],d['pos']))>1
            assert e['pos'][1]>d['pos'][1]+2
            assert r['rate']!=a['rate'] and w['pos']==r['pos']
        finally:
            (dest/'fly.json').write_text(json.dumps(log,indent=1))
            fire(c,"f('mode',8) jump(-8)")
if __name__=='__main__':fly(sys.argv[1])

