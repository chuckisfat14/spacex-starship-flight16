-- Sample the production evaluator rather than a separate Blender approximation.
local models={DF=loadGroup("DF"),T=loadGroup("T0")}
local tower=Tower.new(models.T,CFrame.identity,{collisions="exterior"})
tower:pose({height=114.55,left=34,right=34,shoeL=.32,shoeR=.32,swing=-103,retract=4})
local d=Damage.new(models,tower)
local function sample(kind,frame,name,cf)
    local p,x,y,z=cf.Position,cf.XVector,cf.YVector,cf.ZVector
    print(string.format("%s,%d,%s,%.7f,%.7f,%.7f,%.8f,%.8f,%.8f,%.8f,%.8f,%.8f,%.8f,%.8f,%.8f",
        kind,frame,name,p.X,p.Y,p.Z,x.X,x.Y,x.Z,y.X,y.Y,y.Z,z.X,z.Y,z.Z))
end
local fps=24
local start=25
for _,mode in ipairs({4,5,2,3}) do
    F.prepare(mode)
    local hits=d:scan()
    F.resolve(hits)
    local ev=hits[1]
    local frameEnd=if ev.collapse then 265 else 217
    d:step(ev.time)
    print("EVENT",mode,ev.time,ev.cell,ev.region,ev.surface,ev.speed,ev.displaced,ev.fragments,ev.endTime,start,frameEnd,fps)
    sample("C",start,"Contact",CFrame.new(ev.point))
    for _,r in ipairs(d.movers) do
        local p=r.part
        print("BODY",p.Name,r.id,p.Size.X,p.Size.Y,p.Size.Z,r.birth-ev.time,r.release-ev.time,r.hit-ev.time,r.endTime-ev.time)
    end
    for _,r in ipairs(d.rims) do
        local p=r.part
        print("RIM",p.Name,r.id,p.Size.X,p.Size.Y,p.Size.Z,r.birth-ev.time)
        sample("M",start+math.ceil((r.birth-ev.time)*fps),p.Name,p.CFrame)
        sample("M",start+math.ceil((r.birth-ev.time)*fps)+1,p.Name,p.CFrame)
    end
    for frame=1,frameEnd do
        local t=ev.time+(frame-start)/fps
        if frame<=start or not ev.collapse then sample("V",frame,"Stage datum",F.pose(ev.kind,t)) end
        if frame<start then continue end
        d:step(t)
        for _,r in ipairs(d.movers) do
            if t+1/fps<r.birth or t-1/fps>r.endTime then continue end
            if r.small and r.part.Transparency==1 then continue end
            sample("M",frame,r.part.Name,r.part.CFrame)
        end
    end
end
