from control import *
def review(c,tag,shots):
    if 'Mode: Edit' in c.status(): c.play()
    try:
        for i in range(25):
            time.sleep(1.6)
            log=c.log()
            if 'F16 READY' in log or 'F16 FAILED' in log or 'Stack End' in log:break
        print(log[-1250:],flush=True)
        if 'F16 READY' not in log:return
        def ask(req):
            return c.exec('local w=workspace:FindFirstChild("FlightPlayback");if not w then return "No player" end;local b=w.Director;'+req+';task.wait(.12);return {w:GetAttribute("Time"),w:GetAttribute("State")}')
        for n,num in enumerate(shots):
            if num=='walk' or num=='reset' or num=='pause' or num=='view' or num=='hide':
                cmd='b:Fire("'+num+'")'
            else:cmd=f'b:Fire("seek",{float(num):.4f})'
            result=ask(cmd)
            print(num,result[:165],flush=True)
            time.sleep(.38 if num!='walk' else 1.2)
            c.shot(tag+str(num))
        print(c.log()[-1320:],flush=True)
    finally:c.play(False)
if __name__=='__main__':
    name=sys.argv[1]
    with Project(name+'.rbxlx') as c: review(c,name,sys.argv[2:] or ['-9','-5','-.72','2.6','6','10','16.2','17.9','20.1','22.5','28','33','39','43','44.7','47','50','54','55.33','60','walk','reset','pause'])

