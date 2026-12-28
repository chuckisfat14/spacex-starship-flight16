from crashtest import *
name=sys.argv[1]
settings=[
    "L.FogColor=Color3.fromRGB(185,215,233)",
    "a.Density=.32 a.Offset=.06 a.Haze=2.02",
    "a.Density=.355 a.Offset=-.08 a.Haze=2.76 a.Glare=.22",
    "a.Density=.345 a.Offset=.06 a.Haze=1.28 a.Color=Color3.fromRGB(207,220,237) a.Decay=Color3.fromRGB(99,107,135)"
]
with Project(name+'.rbxlx') as c:
    try:
        start(c)
        print(c.exec('local l=game.Lighting;return tostring(l:FindFirstChildOfClass("Atmosphere")).." / "..tostring(l.FogColor).." / "..tostring(l.FogEnd)'))
        for i in map(int,sys.argv[2:] or range(len(settings))):
            cmd="""local L=game.Lighting
            local a=L:FindFirstChildOfClass('Atmosphere')
            if a then a:Destroy() end
            a=Instance.new("Atmosphere")
            if ADD then a.Parent=L end
            L.FogColor=Color3.fromRGB(155,198,218)
            """.replace('ADD','true' if i else 'false')+settings[i]
            print(i,c.exec(cmd+' return tostring(a.Parent).." / "..tostring(a.Density)'),flush=True)
            for tag,t in [('Pad',-9.6),('Rise',14.85),('Stage',18.43),('Arc',32.55),('Beach',40.35)]:
                result=do(c,"b:Fire('mode',1);b:Fire('seek',"+str(t)+");b:Fire('pause');b:Fire('hide')",.56)
                if not result:break
                c.shot("Look"+str(i)+tag)
        print(c.log()[-460:],flush=True)
    finally:c.play(False)
