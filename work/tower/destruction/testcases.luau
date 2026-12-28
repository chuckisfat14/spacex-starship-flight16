local function loadGroup(key)
    local g=Instance.new(key:sub(-1)=="F" and "Folder" or "Model")
    for _,q in ipairs(data[key]) do
        local n=Instance.new("MeshPart")
        n.Name=q[1] n.Parent=g n.CFrame=CFrame.new(q[2],q[3],q[4]) n.Size=vec(q[5],q[6],q[7])
        n.Transparency=0 n.Anchored=true n.CanQuery=false n.CanCollide=false
        table.insert(g.desc,n)
    end
    return g
end
local function snapshot(d)
    local out={}
    for _,r in ipairs(d.movers) do
        local p=r.part
        out[#out+1]={p.CFrame,p.Transparency}
    end
    return out
end
local function compare(d,list)
    assert(#list==#d.movers)
    for i,r in ipairs(d.movers) do
        local p=r.part
        assert(p.Transparency==list[i][2],"Mismatched alpha")
        if p.Transparency~=1 then
            local a,b=p.CFrame,list[i][1]
            assert((a.Position-b.Position).Magnitude<1e-4,"Mismatched center")
            assert((a.UpVector-b.UpVector).Magnitude<1e-4,"Mismatched spin")
            assert((a.RightVector-b.RightVector).Magnitude<1e-4,"Mismatched axis")
        end
    end
end
local function clean(d)
    assert(not d.live and (not d.cache or not d.cache.Parent))
    for _,p in ipairs(d.original) do assert(p.part.Transparency==p.alpha) end
    for _,p in ipairs(d.collisions) do assert(p.part.CanQuery==p.query and p.part.CanCollide==p.collide) end
end
local function exercise(d,mode)
    F.prepare(mode)
    local tic=os.clock()
    local hits=d:scan() F.resolve(hits)
    clean(d)
    local scanTime=os.clock()-tic
    if mode==1 then
        assert(#hits==0)
        for t=F.start,F.finish,.117 do assert(not d:step(t)) end
        clean(d)
        print("FLIGHT",d.tower.level,"clear",scanTime)
        return
    end
    assert(#hits==1)
    local ev=hits[1] local t=ev.time
    assert(ev.collapse==(mode>=4) and ev.kind==F.kind)
    assert(not d:step(t-2.12))
    local pre=os.clock()
    assert(not d:step(t-.01)) clean(d)
    local prep=os.clock()-pre
    assert(d:step(t)==ev and d.live and d.cache.Parent==workspace)
    local moved=0 local replaced=0
    for _,r in ipairs(d.rows) do
        assert((r.part.Position-r.bind.Position).Magnitude<1e-5)
        if r.event then moved+=1 end
    end
    assert(#d.rows==290 and moved==ev.displaced)
    assert(ev.endTime<F.finish,string.format("Late settle %.3f > %.3f",ev.endTime,F.finish))
    assert((ev.collapse and moved==289 and ev.fragments>=200) or (not ev.collapse and moved<=3 and moved>=1))
    for _,r in ipairs(d.collisions) do
        if not r.part.CanCollide then replaced+=1 assert(not r.part.CanQuery) end
    end
    assert((ev.collapse and replaced==#d.collisions) or (not ev.collapse and replaced<#d.collisions))
    local fin=ev.endTime
    local anchor=t+.73
    d:step(anchor)
    local mid=snapshot(d)
    d:step(fin)
    assert(d.settled)
    local last=snapshot(d)
    local furthest=-1e5 local minY=1e5 local maxY=-1e5 local changed=0
    for i,r in ipairs(d.movers) do
        assert(r.part.Transparency==0)
        local p=r.part.Position
        assert(p.Y==p.Y and p.X==p.X and p.Z==p.Z and p.Magnitude<700)
        local h=p.Y-F.ground(p.X,p.Z)
        furthest=math.max(furthest,vec(p.X,0,p.Z).Magnitude)
        minY=math.min(minY,h) maxY=math.max(maxY,h)
        if not r.small then
            local df=(r.bind.Position-p).Magnitude
            if df>.01 then changed+=1 end
        end
    end
    assert(changed==ev.displaced and maxY<100)
    for _,r in ipairs(d.rows) do
        if not r.event then assert((r.part.Position-r.bind.Position).Magnitude<1e-6) end
    end
    d:step(fin+5) compare(d,last)
    d:step(anchor) compare(d,mid)
    d:step(t-.008) clean(d)
    d:step(fin+50) compare(d,last)
    d:reset() clean(d)
    assert(d.events==hits,"lost cached hit on reset")
    d:step(anchor) compare(d,mid)
    d:step(t-7) clean(d)
    for _,hz in ipairs({15,30,60}) do
        for q=t-.03,anchor,1/hz do d:step(q) end
        d:step(anchor) compare(d,mid)
        d:step(fin+1) compare(d,last)
        d:reset() clean(d)
    end
    print(string.format("OK L%d mode=%d t=%.5f %s speed=%.2f moved=%d chips=%d disabled=%d proxies=%d end=%.3f (%.3f) h=[%.2f,%.2f] r=%.1f scan=%.5f prep=%.5f",
        d.tower.level,mode,t,ev.cell,ev.speed,changed,ev.fragments,replaced,#d.rubble,fin,fin-t,minY,maxY,furthest,scanTime,prep))
end
for lod=0,1 do
    local models={DF=loadGroup(lod==0 and "DF" or "EF"),T=loadGroup(lod==0 and "T0" or "T1")}
    local tower=Tower.new(models.T,CFrame.identity,{collisions="exterior"})
    tower:pose({height=114.55,left=34,right=34,shoeL=.32,shoeR=.32,swing=-103,retract=4})
    local d=Damage.new(models,tower)
    for _,mode in ipairs({1,2,3,4,5,1}) do exercise(d,mode) end
    d:destroy() clean(d)
end
print("PASS")
