from crashtest import *
name=sys.argv[1]
with Project(name+'.rbxlx') as c:
    try:
        start(c)
        print(do(c,'task.delay(.1,function() b:Fire("walk") end)',1.3))
        print(c.exec("local a={} for _,o in workspace:GetChildren() do if o:IsA('Model') or o:IsA('Folder') then table.insert(a,o.Name) end end return table.concat(a,' / ')"),flush=True)
        c.shot(name+'Base')
        hide="""local stash={}
        local w=workspace.FlightPlayback
        local function hide(o)
            for _,p in o:GetDescendants() do
                if p:IsA("MeshPart") then
                    p.LocalTransparencyModifier=1
                    local pos=p.Position
                    local r=workspace.CurrentCamera.CFrame.Position
                    local half=p.Size*.5
                    local d=p.CFrame:PointToObjectSpace(r):Abs()-half
                    if d.X<5 and d.Z<5 and d.Y<12 then
                        table.insert(stash,{p.Name,tostring(p.Size),tostring(p.Position),tostring(p.MeshSize)})
                    end
                end
            end
        end
        local o=workspace:FindFirstChild("KEY")
        if o then hide(o) end
        return game:GetService("HttpService"):JSONEncode(stash)"""
        for i,k in enumerate(['Coast','Dune vegetation','Starbase','Mount','Tower2','Booster23']):
            result=c.exec(hide.replace("KEY",k))
            print(k,result[:700],flush=True)
            time.sleep(.27)
            c.shot(name+'No'+str(i))
        print(c.log()[-580:])
    finally:c.play(False)
