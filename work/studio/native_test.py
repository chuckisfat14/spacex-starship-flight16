from control import *
if __name__=='__main__':
    if '--new' in sys.argv:
        with Project('LaunchLab.rbxlx') as c:
            c.switch('work/studio/NativeCheck.rbxlx')
    with Project('NativeCheck.rbxlx') as c:
        print(c.status())
        print(c.exec('''local count=0;local p; local fail=0
        for _,x in workspace:GetDescendants() do if x:IsA("MeshPart") then p=x count+=1 if x.MeshId=="" or x.MeshSize.Magnitude<.02 then fail+=1 end end end
        if not p then return count end
        local s=p:FindFirstChildOfClass("SurfaceAppearance")
        return {count,fail,p.Name,tostring(p.MeshId),tostring(p.MeshSize),tostring(p.Size),tostring(s.ColorMap),tostring(s.NormalMap),tostring(workspace.CurrentCamera.CFrame)}''','Edit'))
        time.sleep(3)
        print(c.log()[-1100:])
        c.shot("native","Edit",camera_position=[605,131,754],look_at_position=[0,222,65])
        c.shot("nativeS","Edit",camera_position=[46,364,194],look_at_position=[0,393,117])
        c.shot("nativeB","Edit",camera_position=[-54,54,69],look_at_position=[0,38,117])
