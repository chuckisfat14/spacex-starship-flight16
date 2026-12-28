from crashtest import *
import sys
with Project('LocalRun'+sys.argv[1]+'.rbxlx') as c:
    start(c)
    print(c.exec('return tostring(game.Players.LocalPlayer.Character.Humanoid.RigType)'),flush=True)
    for x in [.02,.19,.38,.56,.77,.88,.96,-.02,-.19,-.38,-.56,-.77,-.88,-.96]:
        print(x,c.exec('workspace.FlightPlayback.Director:Fire("testOrbit",'+str(x)+')'),flush=True)
        time.sleep(.76)
        if x==.02:print(c.log()[-700:],flush=True)
        c.shot('planet'+('ext' if x<0 else 'on')+'%02d'%round(abs(x)*100))
    print(c.log()[-600:],flush=True)
    c.play(False)

