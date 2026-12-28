"""Record local Rigidbody centres through native Studio without viewport capture."""
from place import *
from crashtest import Project,start
import zstandard as zstd,time,base64,struct,re
specs={'1B':486,'1S':479,'4S':1012,'5B':1019,'2S':26,'3B':26}
folder=p/'trajectories'
folder.mkdir(exist_ok=True)
lua=r'''local w=workspace.FlightPlayback
local b=w.Director
local E=game:GetService('EncodingService')
local H=game:GetService('HttpService')
if w:FindFirstChild('Samples') then w.Samples:Destroy() end
local result=Instance.new('StringValue')
result.Name='Samples' result.Parent=w
local function test()
    local m=MODEINDEX
    b:Fire('speed',1) b:Fire('mode',m)
    local h=w:GetAttribute('TowerTime') or w:GetAttribute('Impact'..'STAGEKEY')
    b:Fire('seek',h-.72)
    b:Fire('angle',3)
    local event=game:GetService('RunService').PreRender
    local roots,types,ids={},{},{}
    local buf=buffer.create(1600000)
    local write=buffer.writei16
    local n,frames=0,0
    local function group(r,home,site)
        if r.Name=='Structure' then return 1 end
        if r.Name=='Girder' then return 2 end
        local p=r
        if r.Name=='Chip' then
            local j=r:FindFirstChildWhichIsA('WeldConstraint')
            if j then p=j.Part1 end
        end
        return if site and p and p:IsDescendantOf(site) then 3 else 0
    end
    local function sample(t)
        local site=workspace:FindFirstChild('Tower damage')
        for _,name in {'Flight debris','Tower damage','Active fragments'} do
            local home=workspace:FindFirstChild(name)
            if not home then continue end
            for _,part in home:GetDescendants() do
                if not part:IsA('BasePart') then continue end
                local root=part.AssemblyRootPart
                if not root or ids[root] or root.CollisionGroup=='Default' then continue end
                roots[#roots+1]=root
                ids[root]=#roots
                types[#roots]=group(root,home,site)
            end
        end
        write(buf,n,math.round(t*1000))
        write(buf,n+2,#roots)
        n+=4 frames+=1
        for _,root in ipairs(roots) do
            assert(root.Parent,'body removed')
            local a=root.Position
            assert(a.Magnitude<8140,'out of bounds')
            write(buf,n,math.round(a.X*4))
            write(buf,n+2,math.round(a.Y*4))
            write(buf,n+4,math.round(a.Z*4))
            n+=6
        end
    end
    local nextSample=0
    local limit=if m==2 or m==3 then 6.95 else 9.8
    local start=os.clock()
    while os.clock()-start<24 do
        event:Wait()
        local t=(w:GetAttribute("Playhead") or w:GetAttribute("Time"))-h
        if t>=nextSample then
            sample(t)
            nextSample=math.max(nextSample+.10,t+.005)
        end
        if t>=limit or w:GetAttribute('State')=='Complete' then break end
    end
    if w:GetAttribute('State')~='Complete' then b:Fire('pause') end
    local store=buffer.create(n)
    buffer.copy(store,0,buf,0,n)
    local compressed=E:CompressBuffer(store,Enum.CompressionAlgorithm.Zstd,4)
    local payload=buffer.tostring(E:Base64Encode(compressed))
    local parts=0
    for i=1,#payload,9400 do
        local q=Instance.new("StringValue")
        parts+=1 q.Name="S"..parts q.Value=string.sub(payload,i,i+9399) q.Parent=result
    end
    return {bodies=#roots,types=types,frames=frames,bytes=n,encoded=#payload,parts=parts,impact=h,mode=m}
end
task.spawn(function()
    local ok,data=pcall(test)
    result.Value=H:JSONEncode(if ok then data else {error=tostring(data)})
end)
return 'begin' '''
def fetch(c,spec,again=False):
    if not again:
        command=lua.replace('MODEINDEX',spec[0]).replace('STAGEKEY',spec[1])
        r=c.exec(command)
        if 'begin' not in r:raise ValueError(r[:460])
        time.sleep(7 if spec in ('2S','3B') else 10)
    data=None
    for i in range(20):
        ret=c.exec("return workspace.FlightPlayback.Samples.Value")
        if ret.strip().startswith('{'):
            data=json.loads(ret);break
        time.sleep(.3)
    assert data and 'error' not in data, str(data)[:510]
    print(spec,{k:v for k,v in data.items() if k!='types'},[data['types'].count(i) for i in range(4)],flush=True)
    text=''
    for i in range(1,data['parts']+1):
        for j in range(3):
            part=c.exec('return workspace.FlightPlayback.Samples.S%d.Value'%i).strip()
            if len(part)==min(9400,data['encoded']-(i-1)*9400) and re.fullmatch('[a-zA-Z0-9+/=]+',part):break
            if j>=2:raise ValueError([i,len(part),part[:80]])
        text+=part
    binary=zstd.ZstdDecompressor().decompress(base64.b64decode(text),max_output_size=data['bytes'])
    assert len(binary)==data['bytes']
    (folder/(spec+'.bin')).write_bytes(binary)
    (folder/(spec+'.json')).write_text(json.dumps(data,indent=1))
    assert specs[spec]==data['bodies'],(spec,specs[spec],data['bodies'])
    assert data['frames']>50
    print('Stored',spec,flush=True)
def main():
    name=sys.argv[1]
    assert name=='LocalRun29'
    with Project(name+'.rbxlx') as c:
        try:
            start(c)
            for spec in sys.argv[2:] or list(specs):fetch(c,spec)
        finally:c.play(False)
if __name__=='__main__':main()

