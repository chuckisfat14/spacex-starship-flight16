from mission_test import *
def seteye(c,eye,aim,lens=53,orbit=False):
    build='local r=game:GetService("RunService") local cam=workspace.CurrentCamera local v=Vector3.new '
    if orbit:build+='local root=workspace.Flight16Orbit["Ship 43 in orbit"]:GetPivot() '
    else:build+='local root=CFrame.identity '
    build+='local p=root:PointToWorldSpace(v('+','.join(map(str,eye))+')*3.5) local q=root:PointToWorldSpace(v('+','.join(map(str,aim))+')*3.5) '
    build+='''
local function survey()
    cam.CameraType=Enum.CameraType.Scriptable
    cam.CFrame=CFrame.lookAt(p,q,root.UpVector) cam.Focus=CFrame.new(q) cam.FieldOfView='''+str(lens)+'''
end
r:UnbindFromRenderStep("LensSurvey")
r:BindToRenderStep("LensSurvey",Enum.RenderPriority.Camera.Value+5,survey)
survey()
return tostring(cam.CFrame.Position)'''
    return c.exec(build)
def restore(c):
    print(c.exec('game:GetService("RunService"):UnbindFromRenderStep("LensSurvey") return "Lens restored"'),flush=True)
def angles(c,n):
    views=[((2.55,35.64,-2.95),(-1.52,35.8,-1.4),62),
           ((-2.84,35.26,-3.095),(0,35.34,-1.301),68),
           ((0,35.62,-3.873),(.7,35.52,-1.86),79),
           ((2.82,35.36,-2.79),(-1.69,35.23,-1.82),64),
           ((-1.89,35.38,-3.7),(1.92,35.16,-1),61),
           ((2.402,36.07,-2.49),(1.215,35.1,-2.204),73),
           ((1.79,35.077,-3.473),(-2.28,35.29,-2.24),55)]
    fire(c,"f('mode',8) f('angle',6) jump(95.29)",1.2)
    for t in [95.29,96.12,123.99]:
        fire(c,f"jump({t})")
        for i,row in enumerate(views):
            seteye(c,*row,orbit=True);time.sleep(.104);c.shot(f'flight{n}/A{int(t)}_{i}')
    restore(c)
    fire(c,"f('mode',8) jump(145.52)",1.5)
    c.shot(f'flight{n}/Seam')
def ground(c,n):
    fire(c,"f('mode',8) f('lighting',2) f('walk')",.75)
    spots=[
      ('Apron',(4,1.67,55),(0,-.32,50)),('Padfill',(-66,-11.32,81),(-85,-13.84,54)),
      ('Grass',(-2168,-11.31,542),(-2193,-13.6,546)),
      ('Village',(-2197,-11.6,544),(-2197,-13.5,539)),
      ('Lawn',(-2275,-11.54,543),(-2280,-13.4,545)),
      ('Town',(-3095.2,-11.5,1566.3),(-3105,-13.25,1561)),
      ('Dirt',(-169,-11.27,63),(-164,-12.79,60)),
      ('Prairie',(-377,-11.28,312),(-368,-13.66,318)),
      ('Road',(-3107,-10.440,1396),(-3121,-13.6,1397)),
      ('Farms',(68.8,-11, -128.4),(65,-13.5,-137))]
    for i,(name,eye,aim) in enumerate(spots):
        print(name,seteye(c,eye,aim,63),flush=True)
        time.sleep(1.72 if i==0 or i==2 else .86)
        c.shot(f'flight{n}/G{name}')
        print(c.exec('local o=workspace["Starbase ground detail"] return {o:GetAttributes(),#o:GetChildren(),#o["Dune grass and stone"]:GetChildren()}'),flush=True)
    restore(c)
    fire(c,"f('mode',8) jump(-8)")
    c.shot(f'flight{n}/First')
    print(c.log()[-920:],flush=True)
if __name__=='__main__':
    n=sys.argv[1]
    (here/f'flight{n}').mkdir(exist_ok=True)
    with Project(f'LocalRun{n}.rbxlx') as c:
        start(c)
        try:
            for name in sys.argv[2:]:
                if name=='angles':angles(c,n)
                elif name=='ground':ground(c,n)
        finally:restore(c)

