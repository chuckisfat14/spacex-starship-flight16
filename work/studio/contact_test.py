"""Measure actual model and arm attachment agreement and audio inside Studio."""
from mission_test import *
samples='''
local w=workspace.FlightPlayback
local tg=assert(workspace.Tower2.MZ2_Runtime.TowerOrigin)
local run=game:GetService("RunService")
local f=w.Director
local kind,start,stop,step=...
local veh=workspace:FindFirstChild(if kind=="S" then "Ship43" else "Booster23")
local out={}
for i=start,stop,step do
    f:Fire("seek",i/100)
    f:Fire("pause")
    run.Heartbeat:Wait()
    run.Heartbeat:Wait()
    local t=w:GetAttribute("Time")
    local body=workspace[if kind=="S" then "Ship43" else "Booster23"]:GetPivot()
    local function gap(s)
        local p=body:PointToWorldSpace(Vector3.new(4.82*s,if kind=="S" then 38.55 else 64.70,0)*3.5)
        local q=tg[s==-1 and "MZ_Contact_L" or "MZ_Contact_R"].WorldPosition
        return (p-q).Magnitude/3.5
    end
    table.insert(out,{t,gap(-1),gap(1),w:GetAttribute("RailHeight"),w:GetAttribute("ArmL"),w:GetAttribute("ArmR")})
end
return game:GetService("HttpService"):JSONEncode(out)'''
sound='''
local w=workspace.FlightPlayback
local g=assert(game.SoundService:FindFirstChild('Flight 16 mix'))
local meta={loaded=0,total=0,resources={},active={},time=w:GetAttribute('Time'),groupGain=g.Volume}
for _,o in g:GetChildren() do
    if not o:IsA("Sound") then continue end
    meta.total+=1
    if o.IsLoaded then meta.loaded+=1 end
    meta.resources[o.Name]=o.TimeLength
    if o.Playing and o.Volume>.0001 then
        table.insert(meta.active,{o.Name,o.TimePosition,o.Volume,o.PlaybackSpeed})
    end
end
return game:GetService("HttpService"):JSONEncode(meta)'''
def probe(c,n):
    start(c)
    fire(c,"f('mode',8) jump(-10)")
    audit={'match':{},'audio':{},'events':{}}
    for t in [1,20,48,63.5,77,88,104,118.5,135.5,163.6,185,215,231.9,241]:
        a=fire(c,f"f('angle',{4 if t==163.6 else 0}) f('seek',{t})",.39)
        r=c.exec(sound)
        d=json.loads(r)
        if 'resources' not in audit: audit['resources']=d['resources']
        del d['resources']
        audit['audio'][str(t)]=d
        audit['events'][str(t)]=[a.get(key) for key in ('State','Camera','OrbitView','NightFactor','S','B','SGap','BGap')]
        print(t,d['loaded'],d['total'],','.join(v[0] for v in d.get('active') or []),flush=True)
    for k,l,r,step in [('B',6400,6449,1),('B',6500,10700,100),('B',10710,11200,10),('B',11210,11700,10),('B',11710,12200,10),('S',23200,23249,1),('S',23250,25200,50)]:
        m=samples.replace('step=...',f'step="{k}",{l},{r},{step}')
        result=c.exec(m)
        try:q=json.loads(result)
        except Exception:print(result[:330]);raise
        assert all(abs(i[0]-x/100)<.001 for x,i in zip(range(l,r+1,step),q))
        audit['match'].setdefault(k,[]).extend(q)
        print(k,l,max(max(x[1:3]) for x in q),flush=True)
    (here/f'contact{n}.json').write_text(json.dumps(audit,indent=1))
    print({k:max(max(row[1:3]) for row in q) for k,q in audit['match'].items()})
    print(audit['resources'])
    print(c.log()[-380:])
    assert all(d['loaded']==d['total'] and d.get('active') for d in audit['audio'].values())
    assert all(max(row[1:3])<.002 for q in audit['match'].values() for row in q)
if __name__=='__main__':
    with Project('LocalRun'+sys.argv[1]+'.rbxlx') as c:probe(c,sys.argv[1])

