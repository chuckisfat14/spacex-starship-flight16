"""Menu actions, physical frames, tour of a wreck, sound assets and resets."""
from crashtest import *
def check(c,name):
    start(c)
    views={}
    def inspect(tag,cmd,secs=.32,shot=True):
        c.exec("""local w=workspace.FlightPlayback
        local b=w.Director
        task.delay(.16,function()
        """+cmd+"""
        end)
        return "go" """)
        time.sleep(secs+.2)
        data=c.exec("""local w=workspace.FlightPlayback
        local ch=game.Players.LocalPlayer.Character
        local gui=game.Players.LocalPlayer.PlayerGui.Pad02
        local sounds={}
        local enabled=0
        for _,i in game.SoundService['Flight 16 mix']:GetChildren() do
            if i:IsA('Sound') then
                sounds[i.Name]=i.IsLoaded and i.TimeLength or -1
                if i.Playing then enabled+=1 end
            end
        end
        local cam=workspace.CurrentCamera
        local q=w:GetAttributes()
        q.gravity=workspace.Gravity q.sound=sounds q.voices=enabled
        q.cam=gui:FindFirstChild('view',true).Text
        q.contact=workspace["Active fragments"]:GetAttributes()
        q.floor=ch.Humanoid.FloorMaterial.Name
        q.camera={cam.CFrame.Position.X,cam.CFrame.Position.Y,cam.CFrame.Position.Z}
        q.structures=workspace:FindFirstChild('Stack colliders')~=nil
        q.releaseParts=#workspace["Active fragments"]:GetChildren()
        return game:GetService("HttpService"):JSONEncode(q)""")
        try:row=json.loads(data)
        except:print(data[:386]);raise
        if shot:c.shot(name+tag)
        views[tag]=row
        (here/(name+'review.json')).write_text(json.dumps(views,indent=1))
        print(tag,round(row['Time'],2),row.get("State"),row.get('cam'),row.get("Location"),row.get('DebrisMode'),(row.get('contact') or {}).get('Count'),round(row['gravity'],2),row.get('voices'),flush=True)
        return row
    fir=inspect('Scenes','b:Fire("scenes")')
    assert fir['State']=='Menu'
    b=inspect('StartB','b:Fire("choice",6)',.35)
    assert b['ImpactB']-4.12<b['Time']<b['ImpactB']
    r=inspect('Over','b:Fire("view") b:Fire("view") b:Fire("view") b:Fire("timeline",w:GetAttribute("ImpactB")+.22) b:Fire("speed",.5)',.25,False)
    assert r['cam']=='Overhead' and r['PlaybackRate']==.5 and r['Time']<r['ImpactB']
    inspect('BurstB','',3.14)
    chase=inspect('ChaseB','b:Fire("chase")',2.45)
    assert chase['cam']=='Chase' and chase['contact']['Peak']>=470
    paused=inspect('Freeze','b:Fire("pause") b:Fire("speed")',.33)
    assert paused['State']=='Paused' and paused['PlaybackRate']==.25 and abs(paused['gravity']-196.2)<.1
    fly=inspect('RFly','b:Fire("walk")',.72)
    assert fly['State']=='Fly'
    inspect('RPlaces','b:Fire("scenes")')
    foot=inspect('RGround','b:Fire("choice",10) b:Fire("view")',1.22)
    assert foot['State']=='Walk' and foot['floor']!='Air'
    clean=inspect('Clean','b:Fire("launch") b:Fire("speed",1)',.2,False)
    assert clean['Time']<0 and clean['releaseParts']==1 and clean['DebrisMode']=='Live'
    s=inspect('StartS','b:Fire("choice",7) b:Fire("chase")',.37)
    assert s['ImpactS']-3.31<s['Time']<s['ImpactS'] and s['releaseParts']==1
    crash=inspect('ChaseS','',4.1)
    assert 450<=crash['contact']['Peak']<=479
    auth=inspect('Auth','b:Fire("physics")',.3,False)
    assert auth['DebrisMode']=='Authored'
    s=inspect('Scripted','b:Fire("seek",w:GetAttribute("ImpactS")+2.5) b:Fire("chase")',.58)
    assert s['releaseParts']==1 and s['cam']=='Chase'
    back=inspect('Live','b:Fire("physics") b:Fire("mode",4)',.32,False)
    assert back['DebrisMode']=='Live' and back['releaseParts']==1
    q=inspect('Twist','b:Fire("seek",w:GetAttribute("TowerTime")-.59)',3.76)
    assert q.get('Collapse') and q["contact"]["Peak"]>850
    inspect('Pile','',4.4)
    view=inspect('TP','b:Fire("walk")',.45)
    assert view['State']=='Fly' and view['Location']=='Tower wreckage'
    inspect('Tour','b:Fire("scenes")')
    inspect('End','b:Fire("walk") b:Fire("pause")',.51,False)
    tail=c.log()[-2100:]
    (here/(name+'review.log')).write_text(tail,encoding='utf8')
    print(tail[-670:])
    assert 'F16 FAILED' not in tail
if __name__=='__main__':
    name=sys.argv[1]
    with Project(name+'.rbxlx') as c:
        try:check(c,name)
        finally:c.play(False)

