from crashtest import *
name=sys.argv[1]
with Project(name+'.rbxlx') as c:
    try:
        start(c)
        print(do(c,'if w:GetAttribute("State")~="Walk" then task.delay(.1,function() b:Fire("walk") end) end',.65))
        print(c.exec('''local f=workspace.Starbase.Current.PadTwo_L0
        local src={}
        for _,m in f:GetChildren() do
            local ok,res=pcall(function()
            local asset=game:GetService('AssetService'):CreateEditableMeshAsync(m.MeshContent)
            local result={m.Name,tostring(asset:GetCenter()),tostring(asset:GetSize()),#asset:GetFaces()}
            local pt=Vector3.new(0,30,210)
            for _,y in {30,0,-70} do
                local orig=Vector3.new(0,y,210)
                local hit,p,n=asset:RaycastLocal(m.CFrame:PointToObjectSpace(orig),Vector3.new(0,if y==30 then -100 else 100,0))
                table.insert(result,hit and tostring(m.CFrame:PointToWorldSpace(p)) or 'none')
            end
            asset:Destroy()
            return result end)
            table.insert(src,res)
        end
        for _,m in workspace:GetChildren() do
           if m.Name=='Starbase' or m.Name=='Mount' or m.Name=='Tower2' or m.Name=='Booster23' then
               for _,o in m:GetDescendants() do if o:IsA('MeshPart') then o.LocalTransparencyModifier=0 end end
           end
        end
        return game:GetService("HttpService"):JSONEncode(src)'''),flush=True)
        for i in ['001','002','000']:
            print(c.exec("""local f=workspace.Starbase.Current.PadTwo_L0
            for _,m in f:GetChildren() do m.LocalTransparencyModifier=if m.Name:sub(-3)=='"""+i+"""' then 1 else 0 end
            return tostring(workspace.CurrentCamera.CFrame.Position)"""),flush=True)
            time.sleep(.5)
            c.shot(name+'ray'+i)
        print(c.log()[-450:],flush=True)
    finally:c.play(False)
