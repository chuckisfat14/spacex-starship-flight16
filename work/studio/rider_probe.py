from mission_test import *
with Project(f'LocalRun{sys.argv[1]}.rbxlx') as c:
    start(c)
    diagnostics=[]
    for info,code in [
        ('walk',"f('walk')"),('on dock',"clip('S',true)"),('clipped',"clip('S')"),
        ('launched',"f('seek',-0.46)"),('ascending',''),('flipped',"f('seek',20)"),
        ('in orbit',"f('seek',96)"),('return',"f('seek',201)"),('arm',"f('seek',232)"),
        ('back on foot',"f('walk')"),('reset',"f('reset') f('launch')")]:
        a=fire(c,code,1.06 if info=='launched' else .49)
        print(info, a.get('RiderLength'),a.get('RiderCorrections'),flush=True)
        player=c.exec('''local p=game.Players.LocalPlayer local ch=p.Character local h=ch.Humanoid local a={} for _,q in ch:GetDescendants() do if q:IsA('BasePart') and (q.Anchored or q.Parent==ch) then table.insert(a,{q.Name,tostring(q.Position),tostring(q.AssemblyRootPart),q.Anchored,tostring(q.AssemblyLinearVelocity),q.Transparency,q.LocalTransparencyModifier}) end end return game.HttpService:JSONEncode({tostring(ch.Parent),tostring(ch.PrimaryPart),a,tostring(h:GetState()),h.Health,tostring(h.EvaluateStateMachine),tostring(ch.Torso.Neck.Enabled),tostring(h.RootPart),tostring(workspace.CurrentCamera.CameraType)})''')
        server=c.exec('''local ch=game.Players:GetPlayers()[1].Character local root=ch.HumanoidRootPart return game.HttpService:JSONEncode({tostring(root.Position),tostring(root.AssemblyRootPart),root.Anchored,tostring(root.AssemblyLinearVelocity),root.Transparency,root.Anchored and 'anchored' or tostring(root:GetNetworkOwner()),tostring(ch.Humanoid:GetState()),ch.Humanoid.Health})''','Server')
        def decode(t):
            try:return json.loads(t)
            except:return str(t)
        more=c.exec('''local p=game.Players.LocalPlayer return game.HttpService:JSONEncode({tostring(workspace.CurrentCamera.CameraSubject), tostring(p.PlayerScripts:FindFirstChild('PlayerModule')), tostring(workspace.Gravity),tostring(workspace.CurrentCamera.CFrame)})''')
        diagnostics.append(dict(info=info,player=decode(player),server=decode(server),mission=a,extra=decode(more)))
        (here/'ride_probe.json').write_text(json.dumps(diagnostics,indent=2))
        if info in ('on dock','ascending','in orbit','back on foot'):
            c.shot('check_'+info.replace(' ','_'))
    print(c.log()[-1500:])

