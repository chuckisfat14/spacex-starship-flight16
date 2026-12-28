from control import *
with Project('RenderCheck.rbxlx') as c:
    c.play()
    time.sleep(1.7)
    try:
        src=(here/'pbr.luau').read_text()
        print(c.exec('local P=(function()\n'+src+'''\nend)()
        local a,b=P.paint({workspace})
        return {a,b,workspace.CurrentCamera.ViewportSize.X}
        '''))
        time.sleep(2)
        print(c.log()[-750:])
        for n,loc,tar in [('pa',[470,107,855],[0,223,61]),('pb',[-58,147,84],[0,141,117]),('pc',[-50,348,81],[0,376,117]),('pd',[52,18,147],[0,23,117])]:
            c.shot(n,'Client',camera_position=loc,look_at_position=tar)
    finally:c.play(False)
