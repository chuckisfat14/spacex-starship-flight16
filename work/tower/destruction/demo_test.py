from package import *
base=read(w/'bundle.luau').split('local function exercise(d,mode)')[0]
base+=mod('Stock',read(src/'TowerStock.luau'))
base+='''
local kit={Flight=F,TowerDamage=Damage,TowerStock=Stock,MechazillaController=Tower}
function kit:WaitForChild(key) return assert(kit[key]) end
local rs={TowerKit=kit}
function rs:WaitForChild(key) return assert(rs[key]) end
local run={RenderStepped={}}
function run.RenderStepped:Connect(callback)
    run.callback=callback
    return {Disconnect=function() run.callback=nil end}
end
function game:GetService(id)
    if id=="ReplicatedStorage" then return rs end
    if id=="RunService" then return run end
    error(id)
end
Enum.CameraType={Scriptable=1,Custom=2}
function CFrame.lookAt(p,target)
    local z=(p-target).Unit
    local x=VY:Cross(z).Unit
    return CFrame.fromMatrix(p,x,z:Cross(x),z)
end
function workspace:WaitForChild(k) return assert(self[k]) end
workspace.CurrentCamera={CameraSubject=true}
local function require(m) return m end
local function demo(script)
'''
base+=read(src/'TowerDemo.client.luau')+'''
    return damage
end
local terrain=F.ground
for level=0,1 do
    for mode=2,5 do
        F.ground=terrain
        kit.Stock=loadGroup(level==0 and "DF" or "EF")
        workspace.Tower2=loadGroup(level==0 and "T0" or "T1")
        local script={Mode=mode,FrameCamera=mode~=3,UsePad=level==0}
        function script:GetAttribute(k) return self[k] end
        local d=demo(script)
        for step=1,300 do
            if not run.callback then break end
            run.callback(1/15)
        end
        assert(not run.callback)
        assert(d.live and d.settled and #d.events==1)
        assert(d.events[1].kind==F.kind)
        if script.FrameCamera then assert(workspace.CurrentCamera.CameraType==Enum.CameraType.Custom) end
        d:reset() clean(d)
        d:destroy()
    end
end
print("DEMO PASS")
'''
(w/'demo_test.luau').write_text(base,encoding='utf8')
result=subprocess.run([exe/'luau.exe',w/'demo_test.luau'],text=True,capture_output=True)
(w/'demo.log').write_text(result.stdout+result.stderr)
print(result.stdout[-550:],result.stderr[:650])
assert result.returncode==0
