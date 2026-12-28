from mission_test import *
def run(n):
    with Project(f'LocalRun{n}.rbxlx') as c:
        start(c)
        try:
            w=fire(c)
            if w["State"]=="Walk":fire(c,"f('walk')")
            fire(c,"f('mode',8) f('hide') f('lighting',1)")
            for i,t in enumerate([-3,61,64,81,94,104,111,118,121,123,130,134,138,142,156,161,166,169]):
                take(c,'ng'+str(n)+'_'+('%03d'%max(t,0)),f'jump({t}) f("angle",0)',.96)
            # Fixed fly cameras at the existing inspection stations.
            c.exec('''task.delay(.09,function() local b=workspace.FlightPlayback.Director b:Fire('walk') task.wait(.24) b:Fire('view') task.wait(.16) b:Fire("hide") end)''')
            time.sleep(.87)
            for i in range(1,10):
                take(c,'site'+str(n)+'_'+str(i),f'f("choice",{i})',.72)
            c.exec('''task.delay(.1,function() local b=workspace.FlightPlayback.Director b:Fire('walk') b:Fire('lighting',0) end)''')
            time.sleep(1.2)
        finally:print(c.log()[-940:])
if __name__=='__main__': run(int(sys.argv[1]))

