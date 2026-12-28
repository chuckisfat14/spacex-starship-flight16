"""Run Studio inspection passes on the project-owned scratch copy."""
from crashtest import *
from pathlib import Path
def fire(c,action='',delay=.25):
    code='''local w=workspace:FindFirstChild('FlightPlayback') if not w then return "no marker" end
local function f(...) w.Director:Fire(...) end
local function jump(t) f('seek',t) f('pause') end
local function clip(...) w.RiderTest:Fire(...) end
'''+action+'''
task.wait('''+str(delay)+''')
local q=w:GetAttributes()
local avatar=game.Players.LocalPlayer.Character
if avatar and avatar:FindFirstChildOfClass("Humanoid") then
   q.AvatarSource=avatar:GetAttribute('AvatarSource')
   q.RigType=tostring(avatar.Humanoid.RigType)
   q.Accessories=#avatar.Humanoid:GetAccessories()
   q.HasSuit=avatar:FindFirstChild('FlightSuit')~=nil
end
q.B=workspace:FindFirstChild('Booster23')~=nil q.S=workspace:FindFirstChild('Ship43')~=nil
local function pos(v) return {v.X,v.Y,v.Z} end
local cam=workspace.CurrentCamera
q.Eye=pos(cam.CFrame.Position/3.5)
q.FOV=cam.FieldOfView
for _,pair in {{"B","Booster23"},{"S","Ship43"}} do
    local model=workspace:FindFirstChild(pair[2])
    if model then
        local cf=model:GetPivot()
        q[pair[1].."Root"]=pos(cf.Position/3.5)
        q[pair[1].."Dir"]=pos(cf.UpVector)
        local folder=workspace.Tower2:FindFirstChild("MZ2_Runtime")
        local anchor=folder and folder:FindFirstChild("TowerOrigin")
        if anchor and anchor:FindFirstChild("MZ_Contact_L") then
            local margin=0
            for _,k in {-1,1} do
                local pin=cf:PointToWorldSpace(Vector3.new(k*4.82,pair[1]=="B" and 64.70 or 38.55,0)*3.5)
                local rail=anchor[k==-1 and "MZ_Contact_L" or "MZ_Contact_R"].WorldPosition
                margin=math.max(margin,(rail-pin).Magnitude/3.5)
            end
            q[pair[1].."Gap"]=margin
        end
    end
end
for k,v in q do if typeof(v)=="Vector3" then q[k]=pos(v) end end
return game:GetService("HttpService"):JSONEncode(q)'''
    raw=c.exec(code)
    try:return json.loads(raw)
    except Exception:
        print('bad response',raw[:450],flush=True)
        print(c.log()[-840:],flush=True)
        raise
def take(c,key,action='',delay=.32,shot=True):
    a=fire(c,action,delay)
    path=here/(key+'.json')
    path.write_text(json.dumps(a,indent=2),encoding='utf8')
    print(key,*(str(a.get(i,'-'))[:10] for i in ('Time','State','Camera','OrbitView','RiderSolver','RiderLength','RiderCorrections')),flush=True)
    if shot:c.shot(key)
    return a
def rider(c,k):
    prefix='ride'+k
    take(c,prefix+'00',"f('walk')",.7)
    a=take(c,prefix+'01',f"clip('{k}',true)",.93)
    a=take(c,prefix+'02',f"clip('{k}')",.55)
    if a.get('RiderStage')!=k:
        print(c.log()[-960:],flush=True)
        raise ValueError("Clip failed")
    if a.get('State')=='Walk':
        take(c,prefix+'hung','',1.18)
        take(c,prefix+'launch',"f('launch')",.88)
    for t in ([-.35,5,19,24,53,64,82,117,134,167,174] if k=='B' else [-.35,5,20,33,42,45.2,55,86,133.5,162.6,189.4,192,201,216,224,232,241,251]):
        delay=1.1 if t<0 else .54
        take(c,prefix+('%03d'%max(0,t))+('flight' if t<0 else ''),f"f('seek',{t})",delay)
    take(c,prefix+'reset',"f('reset')",.44,False)

def angle(c,view,times):
    for i,t in enumerate(times):
        take(c,f'cv{view}_{round(t*100):05d}',f"jump({t}) f('angle',{view})",.69 if i==0 else .39)
def main(n,items):
    with Project(f'LocalRun{n}.rbxlx') as c:
        start(c)
        try:
            for key in items:
                if key in ('B','S'): rider(c,key)
                elif key in ['2','4']:angle(c,int(key),[45.4,50,64,74,163.52,185,189.35])
                elif ':' in key:
                    mode,times=key.split(':')
                    angle(c,int(mode),list(map(float,times.split(','))))
                elif key=='quit': c.play(False)
                elif key=='clean':fire(c,"f('hide')")
                elif key=='reset':fire(c,"f('mode',8)")
                else: raise ValueError(key)
        finally:
            print(c.log()[-1600:],flush=True)
if __name__=='__main__':main(sys.argv[1],sys.argv[2:])

