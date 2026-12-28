"""Capture the current riding perspective with the native character in Studio."""
from mission_test import *
def shots(v):
    with Project(f'LocalRun{v}.rbxlx') as c:
        start(c)
        fire(c,"f('mode',8) f('lighting',0) f('angle',0) f('speed',1) f('sensors',false) f('map',false) jump(-10)")
        c.exec("task.delay(.12,function() workspace.FlightPlayback.Director:Fire('walk') end)")
        time.sleep(1.01)
        a=fire(c,"clip('S',true)",.8)
        print(c.exec("""
local w=workspace.FlightPlayback
local board=workspace.Ship43.PrimaryPart:FindFirstChild('Board',true)
assert(board and board.Enabled and board.ActionText=='Attach')
task.delay(.1,function()
    board:InputHoldBegin()
    task.wait(board.HoldDuration+.19)
    board:InputHoldEnd()
end)
return board.ActionText"""))
        time.sleep(1.37)
        a=fire(c,'',.04)
        assert a['RiderStage']=='S' and a['RiderWaiting']
        c.shot(f'flight{v}/Tether')
        a=fire(c,"f('launch')",.79)
        for t in [32.81,92.17,144.12,158.04,187.36]:
            a=take(c,f'flight{v}/R{round(t*100):05d}',f"jump({t})",1.19)
            assert a['RiderStage']=='S'
        fire(c,"f('mode',8) jump(-8)")
if __name__=='__main__':shots(int(sys.argv[1]))
