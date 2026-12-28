local models={DF=loadGroup("DF"),T=loadGroup("T0")}
local tower=Tower.new(models.T,CFrame.identity,{collisions="exterior"})
tower:pose({height=114.55,left=34,right=34,shoeL=.32,shoeR=.32,swing=-103,retract=4})
local d=Damage.new(models,tower)
local function emit(p)
    local cf=p.CFrame
    local row={p.Name}
    for _,v in ipairs({cf.Position,cf.RightVector,cf.UpVector,cf.ZVector,p.Size}) do
        for _,c in ipairs({v.X,v.Y,v.Z}) do table.insert(row,string.format("%.6f",c)) end
    end
    print(table.concat(row,","))
end
for _,mode in ipairs({2,4,5}) do
    F.prepare(mode)
    local hits=d:scan()
    F.resolve(hits)
    local times=if mode==2 then {0,.52,1.8,8.1} else {0,.63,1.53,2.94,4.7,6.15,8.7}
    for fi,dt in ipairs(times) do
        d:step(hits[1].time+dt)
        print("SNAP",mode,fi,dt)
        for _,r in ipairs(d.rows) do emit(r.part) end
        for _,r in ipairs(d.movers) do if r.small and r.part.Transparency==0 then emit(r.part) end end
        print("CLOSE")
    end
end
