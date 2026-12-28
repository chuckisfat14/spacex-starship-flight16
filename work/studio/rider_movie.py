"""Record normal Studio Play, using Roblox's native prompt input paths and the real rider physics."""
from mission_test import *
from pathlib import Path
import shutil
drive=(here.parent/'ride/studio_walk.luau').read_text(encoding='utf8')
recorder="""local camera=workspace.CurrentCamera
local w=workspace.FlightPlayback
local now=function() return DateTime.now().UnixTimestampMillis end
local box=w:FindFirstChild("RideLog")
if box then box:Destroy() end
box=Instance.new("StringValue")
box.Name="RideLog"
box.Parent=w
local t0=now()
local last=0
local ss={}
local run=game:GetService("RunService")
run:UnbindFromRenderStep("RecordRide")
run:BindToRenderStep("RecordRide",Enum.RenderPriority.Last.Value+1,function()
 local diff=now()-t0
 local prev=ss[#ss]
 local flag=(w:GetAttribute("RiderState")=="Ragdoll" and 1 or 0)+(w:GetAttribute("RiderWaiting") and 2 or 0)
 local sim=w:GetAttribute("Playhead") or w:GetAttribute("Time")
 if (not prev or diff-last>=83 or prev[3]~=flag or prev[2]==-10000 and sim> -10) then
   table.insert(ss,{diff,math.round(sim*1000),flag})
   last=diff
 end
 if diff>=MILLIS then
    run:UnbindFromRenderStep("RecordRide")
    box.Value=game.HttpService:JSONEncode({start=t0,measure=ss})
 end
end)
"""
def rec(c,slug,length,action):
    name="RideClip_"+slug
    t0=time.monotonic()
    b=c.run('video_capture',is_start=True,datamodel_type='Client')
    print(name,b[:110],flush=True)
    try:
        ret=c.exec(recorder.replace('MILLIS',str(int(length*1000)))+action)
        print(ret[:210],flush=True)
        assert ret.startswith(('Started','Running')),ret
        time.sleep(length+.14)
        size=int(c.exec('return #workspace.FlightPlayback.RideLog.Value'))
        assert size>100
        dat=''.join(c.exec(f'return workspace.FlightPlayback.RideLog.Value:sub({i+1},{i+5100})').strip() for i in range(0,size,5100))
        data=json.loads(dat)
    finally:
        m=json.loads(c.run('video_capture',is_start=False,datamodel_type='Client'))
    meta=json.load(open(m['artifacts']['manifest']))
    print(name,meta['video']['encoded_frame_count'],meta['video']['duration_seconds'],flush=True)
    from timing import pipe
    import numpy as np
    raw=pipe(['-i',m['artifacts']['video'],'-an','-vf','fps=4,scale=90:42','-pix_fmt','gray','-f','rawvideo','-'])
    luma=np.frombuffer(raw,dtype='uint8').reshape((-1,42,90))[:,8:-8,12:-12]
    # A bright cloud transition is intentionally uniform. A minimized Studio viewport is flat grey.
    missing=(luma.std(axis=(1,2))<1.7)&(abs(luma.mean(axis=(1,2))-26)<5)
    assert len(luma)>5 and missing.sum()<2,'Studio stopped rendering the ride'
    media=here/'f16_takes'
    media.mkdir(exist_ok=True)
    for key,src in list(m['artifacts'].items()):
        target=media/(name+'_'+key+Path(src).suffix)
        shutil.copyfile(src,target)
        m['artifacts'][key]=str(target)
    events=[]
    for row in data['measure']:
        if not events or events[-1][2]!=row[2]:events.append(row)
    print(events,'end',data['measure'][-1],flush=True)
    result={'media':m,'angle':1,'mode':8,'speed':1,'events':events,'samples':{'clock':data['start'],'samples':[row[:2] for row in data['measure']]}}
    (here/(name+'.json')).write_text(json.dumps(result,indent=1))
    state=fire(c)
    print(state.get('RiderStage'),state.get('RiderCorrections'),state.get('Time'),state.get('WalkQA'),flush=True)
    assert state.get('RiderSockets')==5 and state.get('RiderState')=='Ragdoll'
    return result
def begin(c,stage):
    fire(c,"f('mode',8) f('lighting',0) f('angle',0) f('speed',1) f('sensors',false) f('map',false) jump(-10)",.32)
    c.exec("task.delay(.06,function() workspace.FlightPlayback.Director:Fire('walk') end)")
    time.sleep(.86)
    if stage=='S':
        c.exec("task.delay(.06,function() workspace.FlightPlayback.RiderTest:Fire('S',true) end)")
        time.sleep(1.03)
    data=fire(c)
    assert data['State']=='Walk'
def board(c):
    begin(c,'B')
    # An actual stair/ramp approach. Add a pause on either side of each hold so the release can be inspected.
    action='local route="B"\n'+drive.replace('task.wait(.25)','task.wait(if action=="Detach" then 1.92 else 1.23)').replace('local constraint=workspace','task.wait(1.61)\n    local constraint=workspace')
    take=rec(c,'Deck',27.25,action)
    assert [q[2] for q in take['events']]==[0,3,0,3,1]
    begin(c,'S')
    rec(c,'Ship',19.96,"""
local prompt=workspace.Ship43.PrimaryPart:FindFirstChild('Board',true)
assert(prompt.Style==Enum.ProximityPromptStyle.Default and prompt.Enabled)
task.delay(1.56,function()
    prompt:InputHoldBegin() task.wait(prompt.HoldDuration+.14) prompt:InputHoldEnd()
    task.wait(2.41)
    assert(w:GetAttribute("RiderSockets")==5 and w:GetAttribute("RiderWaiting"))
    w.Director:Fire("launch")
end)
return 'Running'""")
def record(c):
    start(c)
    resume=next((a.split('=',1)[1] for a in sys.argv if a.startswith('from=')),None)
    if resume:
        begin(c,'S')
        held=fire(c,"clip('S')",.75)
        assert held['RiderSockets']==5 and held['RiderWaiting']
        fire(c,"f('launch')",.8)
    else:board(c)
    shots=[('Pass',14.9,8.15),('Blue',37.58,14.24),('Night',145.54,8.76),('Entry',183.1,11.79),('Arms',224.28,12.60)]
    if resume:shots=shots[[k for k,_,_ in shots].index(resume):]
    for name,t,duration in ([] if 'boarding' in sys.argv else shots):
        fire(c,f'jump({t})',.69)
        rec(c,name,duration,'task.delay(.23,function() w.Director:Fire("pause") end)\nreturn "Running"')
    fire(c,"f('mode',8) jump(-5)",.41)
    print(c.log()[-550:],flush=True)
if __name__=='__main__':
    with Project('LocalRun'+sys.argv[1]+'.rbxlx') as c:record(c)

