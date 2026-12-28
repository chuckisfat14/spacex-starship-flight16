"""Exercise live, paused, slowed, reviewed, and completed physical breakups in Studio."""
from crashtest import *
collect=r'''local w=workspace.FlightPlayback
local b=w.Director
local before=workspace.Gravity
local core=workspace["Active fragments"]
local report=Instance.new("StringValue")
report.Name="Motion" report.Parent=w
local mode=MODE
local reduced=RATE
local stage=STAGE
local frames={}
local function run()
    b:Fire('speed',reduced)
    b:Fire('mode',mode)
    local h=w:GetAttribute("TowerTime") or w:GetAttribute('Impact'..stage)
    b:Fire("seek",h-.92)
    b:Fire('angle',3)
    b:Fire('hide')
    local tick=game:GetService('RunService').PreRender
    local function now() return w:GetAttribute("Playhead") or w:GetAttribute("Time") end
    local function waitto(t)
        local watchdog=os.clock()
        repeat tick:Wait() until now()>=h+t or os.clock()-watchdog>31 or w:GetAttribute('State')=='Complete'
    end
    local origins={}
    local function state(tag)
        local d=workspace:FindFirstChild("Tower damage")
        local k=core:GetAttributes()
        local sample={t=math.round((now()-h)*100)/100,w=w:GetAttribute("State"),g=workspace.Gravity,actual=0,rest=0,all=0,lost=0,spun=0,bad=0,peak=-999,
            ymax=-999,ymin=9999,lo=0,hi=0,maxrad=0,fast=0,settled=d and d:GetAttribute('Settled'),
            bounds={999999,-999999,999999,-999999,999999,-999999},peakName="",spread={0,0,0,0,0,0,0,0},sector={0,0,0,0},kin=k}
        local taken={}
        for _,name in {"Tower damage","Flight debris","Active fragments"} do
            local folder=workspace:FindFirstChild(name)
            if not folder then continue end
            for _,p in folder:GetDescendants() do
                if not p:IsA("BasePart") then continue end
                local root=p.AssemblyRootPart
                if not root or taken[root] or root.CollisionGroup=="Default" then continue end
                taken[root]=true
                local pos=root.Position
                if not origins[root] then origins[root]=pos end
                local dist=(pos-origins[root])*Vector3.new(1,0,1)
                sample.maxrad=math.max(sample.maxrad,math.round(dist.Magnitude))
                if pos.Y>sample.ymax then sample.peakName=p.Name.." / "..root.Name end
                sample.ymax=math.max(sample.ymax,pos.Y)
                sample.ymin=math.min(sample.ymin,pos.Y)
                local q=sample.bounds
                q[1]=math.min(q[1],pos.X) q[2]=math.max(q[2],pos.X)
                q[3]=math.min(q[3],pos.Y) q[4]=math.max(q[4],pos.Y)
                q[5]=math.min(q[5],pos.Z) q[6]=math.max(q[6],pos.Z)
                sample.all+=1
                if pos.Y< -66 then sample.lost+=1 end
                if root.Anchored then sample.rest+=1 continue end
                sample.actual+=1
                local v=root.AssemblyLinearVelocity/w:GetAttribute("PlaybackRate")
                local spin=root.AssemblyAngularVelocity
                if spin.Magnitude>.2 then sample.spun+=1 end
                if v.Y>6 then sample.hi+=1 elseif v.Y< -6 then sample.lo+=1 end
                if v.Magnitude>33 then sample.fast+=1 end
                local horizontal=v*Vector3.new(1,0,1)
                if horizontal.Magnitude>8 then
                    local j=1+(v.X<0 and 1 or 0)+(v.Z<0 and 2 or 0)
                    sample.sector[j]+=1
                    if math.abs(v.Y)>1 then
                        local q=j+(v.Y<0 and 4 or 0)
                        sample.spread[q]+=1
                    end
                end
                if pos.Y>140 and v.Magnitude<.3 then sample.bad+=1 end
            end
        end
        if sample.all==0 then sample.bounds=nil end
        frames[tag]=sample
    end
    waitto(-.18) state("pre")
    waitto(.36) state("burst")
    waitto(1.18) state("rise")
    if reduced<1 then
        b:Fire("pause") tick:Wait() tick:Wait()
        state("pause")
        task.wait(.32)
        b:Fire("speed",.25) tick:Wait()
        state("frozen")
        b:Fire("pause") task.wait(.55)
        state("quarter")
        b:Fire("speed",1)
    end
    waitto(2.52) state("apex")
    waitto(4.87) state("fall")
    waitto(7.13) state("land")
    if mode~=2 and mode~=3 then
        waitto(9.51) state("pile")
        if stage=="S" or mode==5 then waitto(12.23) state("late") end
    end
    if mode==4 or mode==2 or mode==3 or (mode==1 and stage=="S") then waitto(14) state("end") end
    b:Fire("walk") task.wait(.27) state("walk")
    b:Fire("walk") task.wait(.22)
    b:Fire("speed",1) task.wait(.12)
    state("reset")
    return {start=before,impact=h,stage=stage,mode=mode,speed=reduced,frames=frames}
end
task.spawn(function()
    local ok,res=pcall(run)
    report.Value=game:GetService("HttpService"):JSONEncode(if ok then res else {error=tostring(res)})
end)
return 'go' '''
def run(c,name,spec):
    idx,stage,rate=int(spec[0]),spec[1],float(spec[2:] or 1)
    query=collect.replace('MODE',str(idx)).replace('RATE',str(rate)).replace('STAGE','"'+stage+'"')
    last=c.exec("return workspace.FlightPlayback:FindFirstChild('Motion') and #workspace.FlightPlayback.Motion.Value or -1")
    if int(last.strip())<=0:
        c.exec("if workspace.FlightPlayback:FindFirstChild('Motion') then workspace.FlightPlayback.Motion:Destroy() end")
        s=c.exec(query)
        if 'go' not in s:print(s[:310]);return
        time.sleep(7)
    n=0
    for i in range(62):
        val=c.exec("return #workspace.FlightPlayback.Motion.Value")
        if not val.strip().isdigit():print(val[:260]);break
        n=int(val)
        if n>0:break
        time.sleep(.6)
    if not n:print("timeout");return
    r="".join(c.exec(f'return workspace.FlightPlayback.Motion.Value:sub({i+1},{i+6000})').strip() for i in range(0,n,6000))
    data=json.loads(r)
    c.exec('workspace.FlightPlayback.Motion:Destroy()')
    print(name,spec,str(data.get('error','')),flush=True)
    for key in ['pre','burst','rise','pause','frozen','quarter','apex','fall','land','pile','late','end','walk','reset']:
        row=data.get('frames',{}).get(key)
        if not row:continue
        print(key,row['t'],row['actual'],row['rest'],'octants',row['spread'],'ground',row['lost'],'high',round(row['ymax']),row['peakName'],'g',round(row['g'],2),flush=True)
    (here/(name+'field'+spec+'.json')).write_text(json.dumps(data,indent=1))
if __name__=='__main__':
    name=sys.argv[1]
    with Project(name+'.rbxlx') as c:
        try:
            start(c)
            for arg in sys.argv[2:]:
                run(c,name,arg)
            print(c.log()[-800:],flush=True)
        finally:c.play(False)
