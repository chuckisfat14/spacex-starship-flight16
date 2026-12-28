from crashtest import *
with Project(sys.argv[1]+'.rbxlx') as c:
    try:
        start(c)
        print(c.exec("local a=game.Lighting:FindFirstChildOfClass('Atmosphere');return {a.Name,a.Density,a.Offset,a.Haze,game.Lighting.FogEnd,game.Lighting.ClockTime}"),flush=True)
        for n,(d,o,h) in enumerate([(.32,.04,2.42),(.4,0,2.6),(.29,-.15,3.8),(.371,.09,4.1)]):
            result=do(c,f"local a=game.Lighting:FindFirstChildOfClass('Atmosphere');a.Density={d};a.Offset={o};a.Haze={h};b:Fire('mode',5);b:Fire('seek',40.6);b:Fire('pause')")
            time.sleep(.4)
            c.shot("ha"+str(n))
            do(c,"b:Fire('mode',1);b:Fire('pause')")
            time.sleep(.3)
            c.shot("hb"+str(n))
        print(c.run("video_capture",is_start=True,datamodel_type="Client")[:400],flush=True)
        do(c,"b:Fire('mode',5);b:Fire('hide')")
        time.sleep(12.5)
        rec=c.run("video_capture",is_start=False,datamodel_type="Client")
        print(rec[:900],flush=True)
        (here/'haze.json').write_text(rec)
    finally:c.play(False)
