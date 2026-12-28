from control import *
name=sys.argv[1]
with Project(name+'.rbxlx') as c:
    if 'Mode: Edit' in c.status():c.play()
    try:
        for i in range(42):
            time.sleep(1.8)
            log=c.log()
            if 'F16 READY' in log or 'Stack End' in log or 'F16 FAILED' in log:break
        print(log[-2100:],flush=True)
        time.sleep(1.1)
        c.shot(name+"Wide")
        for n,loc,tar in [('Pad',[97,78,165],[0,20,117]),('Body',[-109,245,69],[0,257,114]),('Base',[71,14,155],[0,12,117])]:
            c.shot(name+n,'Client',camera_position=loc,look_at_position=tar)
    finally:c.play(False)

