"""Read the local release in Studio Edit mode without changing the document."""
from control import *
script='''local output={}
local count=0
local idle=true
local missing=0
local supported=0
local assets={}
local other={}
local store=game:GetService('ReplicatedStorage')
for _,obj in game:GetDescendants() do
    if obj:IsA('MeshPart') then
        if not obj:IsDescendantOf(workspace) and not obj:IsDescendantOf(store) then
            local root=obj
            while root.Parent and root.Parent~=game do root=root.Parent end
            other[root.ClassName]=(other[root.ClassName] or 0)+1
            continue
        end
        count+=1
        local uri=tostring(obj.MeshId)
        if uri:sub(1,26)=='rbxasset://Flight16_Stack/' then
            supported+=1
            assets[uri]=true
        end
        if obj:IsDescendantOf(workspace) and not obj.Anchored then idle=false end
    end
end
for _,id in {'Ship43','Booster23','Mount','Tower2','Starbase'} do
    local container=workspace:FindFirstChild(id)
    if not container then missing+=1 continue end
    local slots=0
    for _,pt in container:GetDescendants() do if pt:IsA('MeshPart') then slots+=1 end end
    output[id]={meshes=slots}
    if id=='Ship43' or id=='Booster23' then
        output[id].origin=tostring(container:GetPivot().Position)
    end
end
local r=game:GetService('ReplicatedStorage')
local k=0
for _ in assets do k+=1 end
local v=workspace.CurrentCamera
return game:GetService('HttpService'):JSONEncode({meshParts=count,excludedOtherServices=other,missingModels=missing,assemblies=output,stationary=idle,localMeshParts=supported,localMeshSources=k,localStudy=game.PlaceId==0,noSilentTest=not r:FindFirstChild('SilentTest'),camera=tostring(v.CFrame.Position),gravity=workspace.Gravity})'''
if __name__=='__main__':
    with Project("Flight16.rbxlx") as c:
        status=c.status()
        print(status[:280],flush=True)
        assert "Mode: Edit" in status
        d=c.exec(script,"Edit")
        print(d[:900],flush=True)
        a=json.loads(d)
        c.shot("NativeEdit","Edit")
        assert a['missingModels']==0 and a['noSilentTest'] and a['stationary']
        for key,n in [('Ship43',242),('Booster23',110),('Tower2',47),('Mount',36),('Starbase',148)]:assert a['assemblies'][key]['meshes']==n
        assert a['meshParts']==1866 and a['localMeshParts']==1866
        (here/'native_edit.json').write_text(json.dumps(a,indent=1))

