from crashtest import *
with Project(sys.argv[1]+'.rbxlx') as c:
    try:
        start(c)
        print(c.exec("""local a=game.Lighting:FindFirstChildOfClass('Atmosphere')
        if a then a:Destroy() end
        local l=game.Lighting
        l.FogStart=785 l.FogEnd=12870 l.FogColor=Color3.fromRGB(153,193,211)
        local p=Instance.new("Part")
        p.Name="Shelf" p.Color=Color3.fromRGB(36,81,118) p.Anchored=true p.Size=Vector3.one
        p.Position=Vector3.new(0,-2660,0)
        p.CanCollide=false p.CanTouch=false p.CanQuery=false p.CastShadow=false
        local m=Instance.new("SpecialMesh")
        m.MeshType=Enum.MeshType.Sphere m.Scale=Vector3.new(133000,5180,133000)
        m.Parent=p p.Parent=workspace
        return {p.Size,m.Scale}"""),flush=True)
        for n,(d,o,col) in enumerate([(1200,12400,'159,203,220'),(1800,17000,'146,187,209'),(650,11000,'182,202,212')]):
            do(c,f"local a=game.Lighting;a.FogStart={d};a.FogEnd={o};a.FogColor=Color3.fromRGB({col});b:Fire('mode',5);b:Fire('seek',40.6);b:Fire('pause')")
            c.shot("hc"+str(n))
            do(c,"b:Fire('mode',1);b:Fire('pause')")
            c.shot("hd"+str(n))
            do(c,"b:Fire('seek',32);b:Fire('pause')")
            c.shot("he"+str(n))
            do(c,"b:Fire('seek',50);b:Fire('pause')")
            c.shot("hf"+str(n))
    finally:c.play(False)
