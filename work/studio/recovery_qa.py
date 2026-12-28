"""Checks made from Studio's local test client, without publishing or editing the release places."""
from mission_test import *
import survey_data,contact_test,fieldqa,flight_pass,walk_tests,prompt_test,instrument_test,yard_check,finalqa
def hold(c,n):
    start(c)
    clip=fire(c,"f('mode',8) f('angle',0) f('speed',1) f('lighting',0) f('sensors',false) f('map',false) jump(-10)")
    assert clip['Scenario']=='Double catch' and not clip['Instruments'] and not clip['Map']
    # Check the native cancel path as well as a successful press. Time the first
    # visible prelaunch frame. No keyboard hook or special attachment event.
    for k in ['B','S']:
        c.exec("task.delay(.09,function() workspace.FlightPlayback.Director:Fire('walk') end)")
        time.sleep(.74)
        c.exec("task.delay(.09,function() workspace.FlightPlayback.RiderTest:Fire('"+k+"',true) end)")
        time.sleep(.88)
        script="""
local w=workspace.FlightPlayback
local r=game:GetService('RunService')
local v=workspace.VEHICLE
local anchor=assert(v.PrimaryPart:FindFirstChild('Board',true))
local player=game.Players.LocalPlayer
local h=player.Character.Humanoid
local p=player.Character.HumanoidRootPart
local d={stage='KIND',native=anchor.Style==Enum.ProximityPromptStyle.Default,hold=anchor.HoldDuration,key=anchor.KeyboardKeyCode.Name}
local history={}
local info={}
local c=anchor.Triggered:Connect(function(who)
    if who==player then table.insert(history,os.clock()) end
end)
local function step(sec)
    local from=os.clock()
    repeat r.Heartbeat:Wait() until os.clock()>=from+sec
end
local function activate(waitFor)
    assert(anchor.Enabled)
    anchor:InputHoldBegin()
    step(waitFor)
    anchor:InputHoldEnd()
end
local function collect()
   local label=player.PlayerGui:FindFirstChild("ProximityPrompts")
   local result={}
   if label then for _,q in label:GetDescendants() do
       if q:IsA("TextLabel") and q.Visible and q.Text~="" and q.TextTransparency<.1 then
            table.insert(result,q.Text)
       end
   end end
   return result
end
d.before=collect()
d.simClock=w:GetAttribute('Time')
activate(.13)
step(.37)
d.cancelled=(#history==0 and not w:GetAttribute('RiderStage') and not h.PlatformStand)
assert(d.cancelled,"Short press triggered a ride")
local start=os.clock()
anchor:InputHoldBegin()
repeat r.Heartbeat:Wait() until #history>0 or os.clock()>start+2
assert(#history==1,"Native prompt failed")
d.observedHold=history[1]-start
d.activeFirstFrame=w:GetAttribute('RiderState')=="Ragdoll" and w:GetAttribute('RiderWaiting') and w:GetAttribute('RiderSockets')==5
d.inFrame=workspace:FindFirstChild("Tethered R6")~=nil
anchor:InputHoldEnd()
step(.59)
d.after=collect()
d.actions={anchor.ActionText,anchor.MaxActivationDistance}
local torso=workspace["Tethered R6"].Torso
d.socketCount=w:GetAttribute('RiderSockets')
d.anchored=h.PlatformStand or p.Anchored
local pos=torso.Position
step(.84)
d.motionStuds=(torso.Position-pos).Magnitude
d.held=w:GetAttribute('RiderStage')=='KIND' and w:GetAttribute('RiderState')=='Ragdoll' and w:GetAttribute('RiderWaiting')
d.sameTime=w:GetAttribute('Time')==d.simClock
activate(d.hold+.15)
step(.42)
d.heldAfterRelease=w:GetAttribute('RiderStage')~=nil
d.release=not h.PlatformStand and not p.Anchored and h.WalkSpeed>0
d.restored=collect()
d.triggers=#history
c:Disconnect()
return game.HttpService:JSONEncode(d)""".replace("VEHICLE","Ship43" if k=='S' else 'Booster23').replace('KIND',k)
        raw=c.exec(script)
        if not raw.startswith('{'):raise RuntimeError(raw[:780])
        v=json.loads(raw)
        print('Native',k,v,flush=True)
        (here/f'hold{n}_{k}.json').write_text(json.dumps(v,indent=1))
        assert v['native'] and v['key']=='E' and v['held'] and v['triggers']==2 and v['cancelled']
        assert v['simClock']==-10 and v['sameTime'] and v['motionStuds']>.008 and v['release'] and not v['heldAfterRelease']
        fire(c,"f('mode',8) jump(-10)",.28)
    print(c.log()[-430:],flush=True)
def checks(n,tests):
    assert n.isdecimal() and int(n)>=55
    name='LocalRun'+n
    for test in tests:
        print('** Begin',name,test,flush=True)
        if test=='instruments':instrument_test.run(int(n))
        elif test=='yard':yard_check.run(int(n))
        elif test=='prompts':prompt_test.run(int(n))
        elif test.startswith('pass-'):flight_pass.sample(n,test[5:])
        else:
            with Project(name+'.rbxlx') as c:
                start(c)
                if test=='field':
                    try:finalqa.test(c,name,('field',))
                    finally:c.play(False)
                elif test=='hold':hold(c,n)
                elif test=='stock':
                    fire(c,"f('mode',8) f('speed',1) jump(-10)",.24)
                    c.exec("task.delay(.11,function() workspace.FlightPlayback.Director:Fire('walk') end)")
                    time.sleep(1.02)
                    raw=c.exec((here/'stock_tracks.luau').read_text())
                    print(raw[:1700],flush=True)
                    data=json.loads(raw)
                    (here/f'stockTracks{n}.json').write_text(json.dumps(data,indent=1))
                    assert data['travelStuds']>2 and data['returnStuds']>2 and data['sameController'] and data['restored']
                    assert data['inTether']==dict(waiting=True,state='Ragdoll',sockets=5)
                    assert data['activeMotors']>=6 and all(data['clips'][s] for s in ('idle','walking','jump','releasedIdle','releasedWalk','releasedJump'))
                    time.sleep(.44)
                elif test.startswith('walk-'):
                    route=test[5:]
                    walk_tests.walk(c,route,n)
                    obj=json.loads((here/f'walk{n}_{route}.json').read_text())[-1]
                    assert obj['WalkQA']=='Passed'
                elif test=='contact':contact_test.probe(c,n)
                elif test=='measure':survey_data.read(c,n)
                elif test=='stop':c.play(False)
                else:raise ValueError(test)
        print('** Passed',name,test,flush=True)
if __name__=='__main__':checks(sys.argv[1],sys.argv[2:])
