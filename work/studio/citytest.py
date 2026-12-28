"""Integrated visual and collision checks via the local Studio connector."""
from crashtest import *
def visit(c,name,spots):
    initial=start(c)
    result={'start':initial[-900:],'views':{}}
    def put(tag,cmd="",delay=.95,shot=True):
        q=c.exec('''local w=workspace.FlightPlayback
        local b=w.Director
        local city=workspace.Starbase
        local ch=game.Players.LocalPlayer.Character
        local function fire() '''+cmd+''' end
        task.delay(.24,fire)
        return "queued"''')
        time.sleep(delay+.29)
        if shot:c.shot(name+tag)
        data=c.exec('''local w=workspace.FlightPlayback
        local city=workspace.Starbase
        local ch=game.Players.LocalPlayer.Character
        local f=city:GetAttributes()
        local p=ch.HumanoidRootPart
        f.clock=city.Countdown:FindFirstChild("Board") and city.Countdown.Board.Digits.Text
        f.place=w:GetAttribute('Location')
        f.state=w:GetAttribute('State')
        f.t=w:GetAttribute('Time')
        f.avatar={p.Position.X,p.Position.Y,p.Position.Z}
        f.eye=tostring(workspace.CurrentCamera.CFrame.Position)
        f.support=ch.Humanoid.FloorMaterial.Name
        f.mcount=0
        local stack=workspace:FindFirstChild('Stack colliders')
        f.stackCount=0
        if stack then
            for _,o in stack:GetDescendants() do
                if o:IsA("BasePart") and o.CanCollide and o.Anchored then f.stackCount+=1 end
            end
            f.booster=tostring(stack.B23:GetPivot().Position)
            f.ship=tostring(stack.S43:GetPivot().Position)
        end
        for _,o in city.Current:GetDescendants() do if o:IsA("MeshPart") then f.mcount+=1 end end
        f.models={w:GetAttribute("Materials"),w:GetAttribute("Meshes")}
        f.sound={}
        local group=game.SoundService:FindFirstChild("Flight 16 mix")
        if group then
            for _,s in group:GetChildren() do if s:IsA("Sound") then f.sound[s.Name]=s.IsLoaded and s.TimeLength or 0 end end
        end
        return game:GetService('HttpService'):JSONEncode(f)
        ''')
        try:o=json.loads(data)
        except Exception: print(data[:500],flush=True);return
        result['views'][tag]=o
        print(tag,o.get('place'),o.get("state"),o.get("Status"),[o.get('LOD'+str(i),0) for i in range(3)],o.get('support'),round(o['avatar'][1],1),o.get('clock'),o.get('mcount'),flush=True)
        (here/(name+'city.json')).write_text(json.dumps(result,indent=2))
    put('Pad','b:Fire("mode",1); b:Fire("pause")',.7)
    put('View','b:Fire("walk")',1.35)
    put('Places','b:Fire("scenes")',.34)
    for i in spots:put('G'+str(i),f'b:Fire("choice",{i})',1.2)
    put('Up','b:Fire("view")',.55,False)
    for i in spots:put('A'+str(i),f'b:Fire("choice",{i})',1.34)
    put('Back','b:Fire("walk")',1.1,False)
    result['log']=c.log()[-1500:]
    print(result['log'][-790:],flush=True)
    (here/(name+'city.json')).write_text(json.dumps(result,indent=2))
if __name__=='__main__':
    name=sys.argv[1]
    with Project(name+'.rbxlx') as c:
        try:visit(c,name,[int(x) for x in sys.argv[2:]] or range(1,10))
        finally:c.play(False)

