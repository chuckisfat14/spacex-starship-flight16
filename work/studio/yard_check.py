from mission_test import *
points=[
    ((-3099,2,1128),(-3040,0,1110)),((-3140,58,1167),(-3050,-2,1130)),((-3160,141,1163),(-2998,-2,1151)),
    ((-2806,43,1280),(-2925,3,1256)),((-2730,30,918),(-2950,1,1136)),
    ((-2210,26,450),(-2291,-9,490)),((-2247,-6,529),(-2307,-11,526)),((-3076,8,1571),(-3124,-9,1555)),
    ((166,142,334),(316,26,85)),((214,39,208),(311,-4,144)),((-9103,66,5184),(-9235,-9,5144)),
    ((95,172,126),(0,83,28)),((60,22,111),(0,36,18)),((24,6,60),(0,14,34)), ((-195,40,296),(11,54,0)),
    ((155,45,77),(200,0,152)), ((-307,78,468),(82,8,99)), ((-2338,156,801),(-2989,16,1238))]
def run(n):
    with Project(f'LocalRun{n}.rbxlx') as c:
        start(c)
        try:
            fire(c,"f('mode',8) f('walk') f('hide') f('lighting',1)")
            for i,(pos,at) in enumerate(points):
                data=c.exec(f"""local cam=workspace.CurrentCamera
local run=game:GetService("RunService")
run:UnbindFromRenderStep("Field QA")
local position,target=Vector3.new{pos}*3.5,Vector3.new{at}*3.5
run:BindToRenderStep("Field QA",Enum.RenderPriority.Last.Value-1,function()
    cam.CFrame=CFrame.lookAt(position,target)
    cam.Focus=CFrame.new(target)
    cam.FieldOfView=56
end)
task.wait(1.02)
local night=workspace:FindFirstChild('Starbase after dark')
local count=0
if night then for _,p in night:GetDescendants() do if p:IsA('Light') and p.Enabled then count+=1 end end end
return tostring(count)""")
                print(i,data,flush=True)
                c.shot(f'yard{n}_{i:02d}')
        finally:
            c.exec('game:GetService("RunService"):UnbindFromRenderStep("Field QA")')
            fire(c,"f('lighting',0) f('mode',8) jump(-5)")
            print(c.log()[-454:])
if __name__=='__main__':run(int(sys.argv[1]))
