local C,A=CFrame.new,CFrame.Angles
local function fake(d,k,x,y,v,time)
    local l=k=="S" and 182.35 or 253.05
    local a=C(x,y,170+l)*A(-math.pi*.5,0,0)
    local b=C(x,y,-30+l)*A(-math.pi*.5,0,0)
    return assert(d:sweep(k,a,b,time,time+200/v/3.5))
end
local models={DF=loadGroup("DF"),T=loadGroup("T0")}
local tower=Tower.new(models.T,CFrame.identity,{collisions="exterior"})
tower:pose({height=114.55,left=34,right=34,shoeL=.32,shoeR=.32,swing=-103,retract=4})
local d=Damage.new(models,tower)
local a=fake(d,"S",0,181,7,0)
local b=fake(d,"B",0,245,9,16)
local c=fake(d,"B",0,354,150,16)
for _,nextEvent in ipairs({b,c}) do
    d:destroy()
    d.events={a,nextEvent}
    d:step(a.time+1)
    local mid=snapshot(d)
    d:step(nextEvent.time+.8)
    assert(d.ready==2 and d.live)
    local changed=0
    for _,r in ipairs(d.rows) do if r.event then changed+=1 end end
    assert(changed==(nextEvent.collapse and 289 or a.displaced+nextEvent.displaced))
    d:step(nextEvent.time+11)
    assert(d.settled)
    local settled=snapshot(d)
    d:step(a.time+1) compare(d,mid)
    d:step(nextEvent.time+11) compare(d,settled)
    d:step(-4)
    clean(d)
    print("PAIR",nextEvent.collapse,changed,#settled)
end
print("PAIR PASS")
