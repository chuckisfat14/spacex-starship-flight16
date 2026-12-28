from crashtest import *
with Project(sys.argv[1]+'.rbxlx') as c:
    try:
        start(c)
        print(c.exec("""local a=game.Lighting:FindFirstChildOfClass('Atmosphere')
        if a then a:Destroy() end
        local l=game.Lighting
        l.FogStart=572 l.FogEnd=7700 l.FogColor=Color3.fromRGB(166,199,218)
        return {l.FogStart,l.FogEnd}"""),flush=True)
        for n,(d,o,h,col) in enumerate([(720,8400,0,'158,193,215'),(514,11700,0,'143,181,206'),(480,5600,0,'157,187,211')]):
            result=do(c,f"local a=game.Lighting;a.FogStart={d};a.FogEnd={o};a.FogColor=Color3.fromRGB({col});b:Fire('mode',5);b:Fire('seek',40.6);b:Fire('pause')")
            time.sleep(.3)
            c.shot("fa"+str(n))
            do(c,"b:Fire('mode',1);b:Fire('pause')")
            time.sleep(.26)
            c.shot("fb"+str(n))
            do(c,"b:Fire('seek',32);b:Fire('pause')")
            time.sleep(.2)
            c.shot("fc"+str(n))
    finally:c.play(False)
