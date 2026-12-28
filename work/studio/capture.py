"""Check cinematic timing using Studio's client viewport capture only. The QA builds mute all project audio."""
from crashtest import *
def film(c,name,mode,begin,end,physics='Live',angle=0,rate=1.0):
    tr=do(c,'b:Fire("speed",'+str(rate)+');b:Fire("physics","'+physics+'");b:Fire("mode",'+str(mode)+'); b:Fire("seek",'+str(begin)+');b:Fire("angle",'+str(angle)+');b:Fire("pause");b:Fire("hide")',.34)
    print(name,str(tr)[:175],flush=True)
    assert tr.get('state') in ('Paused','Complete')
    code='''local w=workspace.FlightPlayback
    local b=w.Director
    local id="QA capture"
    local run=game:GetService("RunService")
    local old=w:FindFirstChild("Rec")
    if old then old:Destroy() end
    local buf=Instance.new('StringValue')
    buf.Name="Rec" buf.Parent=w
    local sym=game:GetService("HttpService")
    local stamp=DateTime.now().UnixTimestampMillis
    local first=os.clock()
    local events={}
    local last=-1
    local started=false
    local tail=nil
    run:BindToRenderStep(id,Enum.RenderPriority.Camera.Value+4,function(dt)
        local world=os.clock()
        local value=w:GetAttribute("Playhead") or w:GetAttribute("Time")
        if (world-last>.081 or world-first<.6) then
            table.insert(events,{DateTime.now().UnixTimestampMillis-stamp,math.round(value*1000)})
            last=world
        end
        if not started and world-first>.25 then
            b:Fire("pause")
            started=true
        end
        if started and not tail and (value>=END-.008 or w:GetAttribute("State")=="Complete") then
            if w:GetAttribute("State")~="Complete" and w:GetAttribute("State")~="Paused" then b:Fire("pause") end
            tail=world
            table.insert(events,{DateTime.now().UnixTimestampMillis-stamp,math.round(value*1000)})
        end
        if (tail and world-tail>.27) or world-first>73 then
            run:UnbindFromRenderStep(id)
            buf.Value=sym:JSONEncode({clock=stamp,samples=events,final=value,elapsed=world-first})
        end
    end)
    return "go" '''.replace("END",str(end))
    result=dict(name=name,mode=mode,begin=begin,end=end,physics=physics,angle=angle,speed=rate)
    result['call0']=time.time()
    launch=c.run('video_capture',is_start=True,datamodel_type='Client')
    result['call1']=time.time()
    print(launch[:225],flush=True)
    result['launch']=launch
    try:
        print(c.exec(code),flush=True)
        time.sleep(max(.1,(end-begin)/rate+.4))
        for i in range(32):
            dat=c.exec('return workspace.FlightPlayback.Rec.Value')
            if '{' in dat:break
            time.sleep(.36)
        try:result['samples']=json.loads(dat)
        except ValueError:
            size=int(c.exec("return #workspace.FlightPlayback.Rec.Value"))
            dat=''.join(c.exec('return workspace.FlightPlayback.Rec.Value:sub(%s,%s)'%(j+1,j+5800)).strip() for j in range(0,size,5800))
            result['samples']=json.loads(dat)
    finally:
        result['call2']=time.time()
        answer=c.run('video_capture',is_start=False,datamodel_type='Client')
        result['call3']=time.time()
        print(answer[:219],flush=True)
        result['media']=json.loads(answer)
        (here/(name+'.json')).write_text(json.dumps(result,indent=1))
    artifacts=result['media']['artifacts']
    manifest=json.loads(Path(artifacts['manifest']).read_text())
    meta=result['samples']
    print('Captured',name,manifest['video']['duration_seconds'],manifest['video']['encoded_frame_count'],meta['final'],(meta['clock']-manifest['creation_timestamp_ms'])/1000,flush=True)
    return result
if __name__=='__main__':
    tag=sys.argv[1]
    with Project(tag+'.rbxlx') as c:
        try:
            start(c)
            for spec in sys.argv[2:]:
                seq=spec.split(',')
                film(c,seq[0],int(seq[1]),float(seq[2]),float(seq[3]),'Live' if len(seq)<5 else seq[4],int(seq[5]) if len(seq)>5 else 0,float(seq[6]) if len(seq)>6 else 1)
            print(c.log()[-620:],flush=True)
        finally:c.play(False)

