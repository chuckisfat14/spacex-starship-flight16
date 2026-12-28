local F=require(game.ReplicatedStorage.Flight)
local R=require(game.ReplicatedStorage.Recovery)
F.prepare(8)
local function assess(k,t)
    local function rot(t0) return (R.pose(k,t0)).Rotation end
    local function delta(t1,t2)
        local a,w=rot(t1):ToObjectSpace(rot(t2)):ToAxisAngle()
        return a*math.deg(w)/(t2-t1)
    end
    local d=.2
    local q0=delta(t-d,t)
    local q1=delta(t,t+d)
    local a=(q1-q0)/d
    return string.format("%s %.2f   w=%.1f,%.1f,%.1f  a=%.1f,%.1f",k,t,q0.X,q0.Y,q0.Z,a.X,a.Z)
end
local out={}
for _,t in {18.2,18.7,19.25,20,20.75,21.5,22.35,23.15,24,24.65,25.55,56.2,58,59,60.6,62.5,63.72} do table.insert(out,assess('B',t)) end
for _,t in {214.62,215.2,216,216.58,217.4,218,218.7,219.4,220.5,221.3,222.6,223.83} do table.insert(out,assess('S',t)) end
return table.concat(out,"\n")
