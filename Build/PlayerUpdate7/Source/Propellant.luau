--!strict
-- Samples are lengths of the Flight 16 webcast bars, expressed in percent.
-- They cannot resolve header reserves or propellant mass. See Propellant.md.
local P={}
type Track={{number}}

-- {webcast elapsed seconds, percent}. Reduced to within one percentage point
-- of the recorded bars. Suppress the brief apparent refill around hot staging.
local booster:Track={
    {2.53,98},{7.53,96.8},{15.1,92.8},{58.5,62.7},
    {79.6,48.7},{82.74,47.4},{96.9,37},{129.17,15.9},
    {134.3,13.4},{138.67,12.3},{147.73,12.3},{150.73,9.8},
    {160.33,5.9},{164.34,3.6},{169.97,1.9},{174.77,1},
    {184.93,.63},{191.43,.63},{349.17,.42},
}
local ship:Track={
    {142.6,98},{148.94,97.6},{314.2,49.7},{323.94,47.7},
    -- Interpolate across the missing gauge between MET 395.7 and 459.1.
    {394.83,27.2},{461.1,8.2},{474.53,4.4},{485.57,1.9},
    -- The displayed level stays here, even at insertion, deorbit and catch.
    {492.93,1.04},
}

-- {simulation seconds, webcast seconds}. Each stage has its own time scale
-- after separation. Align the gauge with the engine changes seen in-game.
local boosterClock:Track={
    {0,0},{16.6,138.67},{18,140.5},{20.13,147.73},
    {22.76,160.33},{24.86,169.97},{28.18,184.93},
    {29,191.43},{44,349.17},
}
local shipClock:Track={
    {18.17,142.6},{67.72,485.57},{68,492.93},
}

local function at(rows:Track,t:number):number
    if t<=rows[1][1] then return rows[1][2] end
    local count=#rows
    if t>=rows[count][1] then return rows[count][2] end
    local lo,hi=1,count
    while hi-lo>1 do
        local mid=(lo+hi)//2
        if rows[mid][1]<=t then lo=mid else hi=mid end
    end
    local a,b=rows[lo],rows[hi]
    return a[2]+(b[2]-a[2])*((t-a[1])/(b[1]-a[1]))
end

-- Kept as a pure lookup so chapters, replay seeks and reverse scrubs agree.
function P.gauge(k:string,met:number):number
    return at(if k=="B" then booster else ship,met)
end

type FlightState={
    recovery:boolean,graze:boolean,hit:{[string]:number},
    boosterOff:number,shipOff:number,
}

function P.sample(k:string,t:number,flight:FlightState):(number?,string)
    if flight.graze or t>=flight.hit[k] then return nil,"unavailable" end
    local isB=k=="B"
    if not flight.recovery then
        -- Impact studies cut the engines early. Do not play later burns.
        t=math.min(t,if isB then flight.boosterOff else flight.shipOff)
    elseif isB and t>=86 then
        -- The game's ground crew offloads B23 before the transporter departs.
        if t>=97.36 then return 0,"offloaded" end
        return booster[#booster][2]*((97.36-t)/(97.36-86)),"offloading"
    end

    local clock=if isB then boosterClock else shipClock
    local first=if isB then booster[1] else ship[1]
    local met=at(clock,t)
    -- From full at engine start to the first readable in-flight bar.
    local start=if isB then -2.38 else 17.81
    local finish=if isB then first[1]*16.6/138.67 else shipClock[1][1]
    if t<finish then
        return 100-(100-first[2])*math.clamp((t-start)/(finish-start),0,1),"estimate"
    end
    return P.gauge(k,met),"estimate"
end

function P.text(level:number?):string
    if level==nil then return "—" end
    if level>0 and level<1 then return "<1%" end
    return tostring(math.round(level)).."%"
end

return table.freeze(P)
