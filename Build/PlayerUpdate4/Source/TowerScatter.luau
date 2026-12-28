-- World-space release velocities for an unanchored TowerDamage row.
-- Pass the stable index in damage.movers, not a render-frame counter.
-- The caller applies gravity, aerodynamic drag, ground contacts and spin damping.
local V=Vector3.new
local up=V(0,1,0)
local clamp,sqrt,exp,min,max=math.clamp,math.sqrt,math.exp,math.min,math.max
local function flat(v) return V(v.X,0,v.Z) end
local function unit(v,fallback) return if v.Magnitude>1e-5 then v.Unit else fallback end
local function bearing(a) return V(math.cos(a),0,math.sin(a)) end

return function(row,index)
    local e=row.event
    local p=row.start.Position
    local extent=row.half or row.part.Size*.5
    local radius=max(.4,extent.Magnitude)
    local age=max(0,row.release-e.time)
    local offset=p-e.point
    local near=exp(-offset.Magnitude/104)
    local direct=not row.small and row.id==e.cell
    local speed=e.speed or e.velocity.Magnitude/3.5

    -- The event time and stable row index seed a repeatable impulse on restart.
    local state=(math.floor(e.time*10+.5)*5311+index*19571+(if e.kind=="S" then 85217 else 60427))%2147483646+1
    local function draw()
        state=(state*16807)%2147483647
        return state/2147483647
    end
    draw() draw()
    -- Offset successive directions by the golden angle so a cluster born in a
    -- single frame covers the full horizontal circle, including the far side.
    local ray=bearing(index*2.3999632297+draw()*.84+(if e.kind=="B" then 1.52 else 0))
    local through=unit(flat(e.velocity),ray)
    local outside=unit(flat(e.point),unit(flat(e.normal),ray))
    local outward=unit(flat(p),outside)
    local localRay=unit(flat(offset),ray)
    local torque=clamp(flat(e.point):Cross(through).Y/48,-1,1)
    local sweep=up:Cross(outward)*torque
    local carried=flat(row.v)
    local axis=row.spinAxis or ray
    local spin=row.spin or 1
    local h,vy,rate
    local chip=row.small
    local late=chip and age>1 and p.Y<84 and row.v.Y>0
    local big=clamp((radius-8)/16,0,1)
    local strength=clamp(sqrt(speed/160),.50,1.40)
    if not e.collapse then
        local kick=clamp(sqrt(speed/7),.48,1.58)
        if chip then
            -- Kick loose fasteners and broken sheet out of the opening. A
            -- shallower second bounce comes from the falling section itself.
            local fan=unit(ray+outside*(if late then .16 else .82),outside)
            h=fan*((if late then 6+draw()*14 else 9+draw()*24)*kick)
                +carried*.19+through*((if late then 1 else 6)*kick)
            vy=(if late then 4+draw()*9 else 8+draw()*23)*kick
            if not late and draw()<.21 then vy=-vy*.55 end
            rate=clamp(spin*.64+(5+draw()*8)*kick,4,20)
        else
            h=carried*.74+outside*(5.5*kick)+ray*(3.2*kick)
            vy=clamp(row.v.Y*.38+(3.5+draw()*6)*kick,1,16)
            rate=clamp(spin*.34+h.Magnitude/radius*.76,.85,2.8)
        end
    elseif chip then
        local blast=if age<.24 then 1 else near*.71
        local dir=unit(ray+through*.20+localRay*.13+sweep*.21,ray)
        if late then
            h=dir*((7+draw()*28)*strength)+carried*.32
            vy=(6+draw()*15)*strength
        else
            -- A fast spray at the point of impact, then lighter cast-off
            -- along falling members. Some fragments follow the plunging stage.
            h=dir*((25+49*draw()+blast*(28+30*draw()))*strength)+carried*.28
            if draw()<.28 then vy=-(12+draw()*39+blast*22)*strength
            else vy=(10+draw()*32+blast*draw()*34)*strength+min(0,row.v.Y)*.12 end
        end
        rate=clamp((spin*.59+5+draw()*11)*strength,5.5,25)
    else
        local basal=p.Y<36
        -- Most of the shaft buckles in place. Extending trusses and members
        -- close to the strike are more likely to be torn clear of the core.
        local loose=direct or (not basal and draw()<clamp(.34+.53*near-.16*big,.18,.90))
        local drift=unit(ray+through*.16+sweep*.32+localRay*(.20*near),ray)
        if basal then
            h=carried*.42+ray*(4+draw()*9)*strength
            vy=5+draw()*9
        elseif loose then
            local burst=if direct then 1 else near
            h=drift*((19+draw()*28+burst*(16+draw()*26))*strength)+carried*.22
            if direct then
                vy=clamp(e.velocity.Y*.081+row.v.Y*.26,-74,48)
            elseif draw()<.61 then
                vy=(4+draw()*15+burst*(8+draw()*22))*strength
            else
                vy=row.v.Y*.55-(5+draw()*12)*strength
            end
        else
            -- Keep long suspended spans from drifting farther out as the carriage folds.
            local infeed=clamp((flat(p).Magnitude-35)*.115,0,12)
            h=carried*.21+drift*((3+draw()*12)*strength)-outward*infeed
            vy=row.v.Y*.53-(1+draw()*6)+near*draw()*12
        end
        rate=clamp(spin*.49+h.Magnitude/radius*(if loose then .78 else .49)
            +(if loose then .52 else .19)*draw(),.37,if loose then 5.4 else 2.8)
    end

    -- Torque from the off-axis collision, a roll component in the travel
    -- direction and an independent twist keep the silhouettes turning in 3D.
    local lever=unit((-offset):Cross(e.velocity),axis)
    local roll=unit(up:Cross(h),axis)
    local twist=up*((draw()-.5)*1.32+torque*.36)
    local turn=unit(axis*.74+lever*(.18+.29*near)+roll*.42+twist+ray*.29,axis)
    return h+up*vy,turn*rate
end
