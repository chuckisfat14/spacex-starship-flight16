-- Offline, losslessly compressed reserve assets for Studio machines without the local content pack.
local E=game:GetService("EncodingService")
local A=game:GetService("AssetService")
local B=buffer
local Portable={}
local pack=script.Parent:FindFirstChild("Packed")
-- Studio caps simultaneous editable meshes. Vehicles, land and city share these slots.
local occupied,ticket,nextTicket=0,0,1
function Portable.acquire()
    ticket+=1
    local id=ticket
    while occupied>=4 or nextTicket~=id do task.wait() end
    nextTicket+=1
    occupied+=1
end
function Portable.release()
    occupied-=1
end
local function expand(src)
    local text
    if src:IsA("StringValue") then
        text=src.Value
    else
        local t={}
        for _,piece in src:GetChildren() do t[tonumber(piece.Name)]=piece.Value end
        text=table.concat(t)
    end
    return E:DecompressBuffer(E:Base64Decode(B.fromstring(text)),Enum.CompressionAlgorithm.Zstd)
end
-- Expand the lossless transport layout to ordinary Portable mesh records.
local function geometry(raw)
    if B.readu16(raw,0)~=0 then return raw end
    assert(B.readstring(raw,2,2)=="V3","Unknown geometry layout")
    local out=B.create(B.len(raw)-4)
    B.copy(out,0,raw,4,8)
    local off=8
    local function vectors(n,count)
        local plane=off+4
        local stride=count*4
        for c=0,count-1 do
            local a=plane+c*4*n
            for i=0,n-1 do
                local j=a+i
                B.writeu32(out,off+i*stride+c*4,B.readu8(raw,j)+256*B.readu8(raw,j+n)
                    +65536*B.readu8(raw,j+2*n)+16777216*B.readu8(raw,j+3*n))
            end
        end
        off+=n*stride
    end
    vectors(B.readu16(out,0),3)
    vectors(B.readu16(out,2),3)
    vectors(B.readu16(out,4),2)
    local corners=B.readu16(out,6)*3
    assert(off+corners*6==B.len(out),"Truncated geometry")
    for c=0,2 do
        local a=off+4+c*2*corners
        local val=0
        for i=0,corners-1 do
            val=bit32.band(val+B.readu8(raw,a+i)+256*B.readu8(raw,a+i+corners),65535)
            B.writeu16(out,off+i*6+c*2,val)
        end
    end
    return out
end

-- Reassemble RGB from three decorrelated byte streams. No color conversion
-- or resolution change. Only some maps use inter-pixel prediction.
local function rgbPlanes(src,dest,n,mode)
    local r,g,b=0,0,0
    for i=0,n-1 do
        local k=i+5
        if mode==5 then
            r=B.readu8(src,k)
            g=B.readu8(src,k+n)
            b=B.readu8(src,k+2*n)
        else
            r=bit32.band(r+B.readu8(src,k),255)
            g=bit32.band(g+B.readu8(src,k+n),255)
            b=bit32.band(b+B.readu8(src,k+2*n),255)
        end
        local pixel=bit32.band(r+g,255)+g*256+65536*bit32.band(b+g,255)
        B.writeu32(dest,i*4,4278190080+pixel)
    end
end

function Portable.image(name,container)
    local src=expand((container or pack.Maps)[name])
    local w,h,channels=B.readu16(src,0),B.readu16(src,2),B.readu8(src,4)
    local dest=B.create(w*h*4)
    local j=5
    if channels==5 or channels==6 then
        rgbPlanes(src,dest,w*h,channels)
    elseif channels==4 then
        B.copy(dest,0,src,j,w*h*4)
    elseif channels==1 then
        for k=0,w*h*4-4,4 do
            B.writeu32(dest,k,4278190080+65793*B.readu8(src,j))
            j+=1
        end
    elseif channels==2 then
        for k=0,w*h*4-4,4 do
            B.writeu32(dest,k,B.readu8(src,j+1)*16777216+65793*B.readu8(src,j))
            j+=2
        end
    else
        for k=0,w*h*4-8,4 do
            B.writeu32(dest,k,bit32.bor(B.readu32(src,j),0xff000000))
            j+=3
        end
        B.copy(dest,w*h*4-4,src,j,3) B.writeu8(dest,w*h*4-1,255)
    end
    local im=A:CreateEditableImage({Size=Vector2.new(w,h)})
    assert(im,"Insufficient editable image budget for "..name)
    im:WritePixelsBuffer(Vector2.zero,im.Size,dest)
    return im
end
local function build(src,shade)
    src=geometry(src)
    local nv,nn,nt,nf=B.readu16(src,0),B.readu16(src,2),B.readu16(src,4),B.readu16(src,6)
    local m=A:CreateEditableMesh()
    if not m then
        for retry=1,12 do
            task.wait(.075)
            m=A:CreateEditableMesh()
            if m then break end
        end
    end
    assert(m,"Mesh budget exhausted")
    local j=8
    local surfaceColors
    local function loadvec(n,attr)
        local t=table.create(n)
        for i=1,n do
            t[i]=Vector3.new(B.readf32(src,j),B.readf32(src,j+4),B.readf32(src,j+8))
            j+=12
        end
        if attr==Enum.MeshAttribute.Vertex and shade then
            surfaceColors=table.create(n)
            local palette={}
            for i,point in t do
                local k,color=shade(point)
                if not palette[k] then palette[k]=m:AddColor(color,1) end
                surfaceColors[i]=palette[k]
            end
        end
        return m:BatchAdd(attr,t)
    end
    local vi=loadvec(nv,Enum.MeshAttribute.Vertex)
    local ni=loadvec(nn,Enum.MeshAttribute.Normal)
    local tex=table.create(nt)
    for i=1,nt do
        tex[i]=Vector2.new(B.readf32(src,j),B.readf32(src,j+4))
        j+=8
    end
    local ti=m:BatchAdd(Enum.MeshAttribute.UV,tex)
    local function faces(ids,offset)
        local t=table.create(nf)
        local k=j+offset
        for i=1,nf do
            t[i]={ids[B.readu16(src,k)+1],ids[B.readu16(src,k+6)+1],ids[B.readu16(src,k+12)+1]}
            k+=18
        end
        return t
    end
    local f=m:BatchAdd(Enum.MeshAttribute.Face,faces(vi,0))
    m:BatchSetFaceAttributes(f,faces(ni,2))
    m:BatchSetFaceAttributes(f,faces(ti,4))
    if surfaceColors then m:BatchSetFaceAttributes(f,faces(surfaceColors,0)) end
    -- A failed bake must return the editable slot before another terrain
    -- request retries, including when the API throws instead of returning.
    local baked,res,data=pcall(A.CreateDataModelContentAsync,A,Content.fromObject(m))
    m:Destroy()
    if not baked then error(res) end
    assert(res.Name=="Success",tostring(res))
    local part=A:CreateMeshPartAsync(data,{CollisionFidelity=Enum.CollisionFidelity.Box})
    return part
end
-- The four S43 RGB maps are opaque. Keep their one-pixel averages underneath
-- the detail maps so a delayed surface upload still shows steel and tiles.
local shipColor={
    S43_Ceramic=Color3.fromRGB(34,38,43),
    S43_Steel=Color3.fromRGB(182,183,185),
    S43_Fittings=Color3.fromRGB(107,104,100),
    S43_Nozzles=Color3.fromRGB(107,105,102),
}
function Portable.model(key,title,pos,update,workerLimit,dataSet)
    local group=(dataSet or pack)[key]
    local specs=game:GetService("HttpService"):JSONDecode(group.Manifest.Value)
    local debris=key:sub(-1)=="F"
    local container=Instance.new(debris and "Folder" or "Model")
    container.Name=title
    if not debris then
        local p=Instance.new("Part")
        p.Name="Origin" p.Size=Vector3.one*.1 p.Transparency=1 p.Anchored=true p.CanCollide=false p.CanTouch=false p.CanQuery=false
        p.CFrame=CFrame.new(pos)
        p.Parent=container
        container.PrimaryPart=p
    end
    local function add(i,x)
        local part=build(expand(group[x[1]]))
        part.Name=x[1]
        part.CFrame=CFrame.new(pos+Vector3.new(x[4],x[5],x[6]))
        part.Size=Vector3.new(x[7],x[8],x[9])
        part.PivotOffset=CFrame.new(x[10],x[11],x[12])
        part.Anchored=true part.CanCollide=false part.CanTouch=false part.CanQuery=false
        part.Color=if key=="S0" and shipColor[x[2]] then shipColor[x[2]] else Color3.new(1,1,1)
        local mat=Instance.new("StringValue")
        mat.Name="Finish" mat.Value=x[2] mat.Parent=part
        local parent=container
        if not debris then
            parent=container:FindFirstChild(x[3])
            if not parent then parent=Instance.new('Folder') parent.Name=x[3] parent.Parent=container end
        end
        part.Parent=parent
    end
    local counter,done=0,0
    local errorMessage=nil
    for worker=1,math.min(workerLimit or 6,#specs) do
        task.spawn(function()
            while counter<#specs and not errorMessage do
                counter+=1
                local i=counter
                Portable.acquire()
                local ok,err=pcall(add,i,specs[i])
                Portable.release()
                if not ok then errorMessage=tostring(err) return end
                done+=1
            end
        end)
    end
    repeat
        task.wait()
        update(done/#specs)
    until done==#specs or errorMessage
    if errorMessage then
        error(errorMessage)
    end
    return container
end
-- Stream just the ground patches near the active lens, using the same
-- bounded creation queue and packed geometry as the other portable assets.
function Portable.patch(src,shade)
    Portable.acquire()
    local ok,part=pcall(function() return build(expand(src),shade) end)
    Portable.release()
    if not ok then error(part) end
    return part
end
Portable.unpackBlob=expand
return Portable
