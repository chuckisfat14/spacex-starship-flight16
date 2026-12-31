--!optimize 2
-- S43 / terminal approach. Selected broadcast attitude samples from the
-- StarDash Flight 16 replay, retimed around the flip and capture. Heading is
-- clockwise from north. Do not blend headings across the zenith crossing.
local A,V=CFrame.Angles,Vector3.new
local sin,cos,rad=math.sin,math.cos,math.rad
local M={}
-- Replay time, pitch above horizontal, heading.
local track={
    {193.80,-.34,156.7},{195.64,-.07,158.58},{198.56,.98,158.28},
    {202.24,1.82,159.18},{205.16,.62,167.40},{208,.24,174.97},
    {209.76,.65,175.79},{210.96,1.26,173.42},{212.36,2.21,170.68},
    {214,3.63,168.95},{214.80,4.64,168.48},{215.24,6.40,168.33},
    {215.60,9.20,168.36},{216.24,18.29,169.23},{216.60,25.80,170.45},
    {216.96,34.77,172.34},{217.38,46.67,175.45},{218.24,72.10,191.30},
    {218.68,81.75,231.72},{219.08,79.96,298.54},{219.40,74.37,318.01},
    {219.76,68.33,326.66},{220.48,59.67,334.54},{221.20,56.24,338.31},
    {221.58,56.47,339.09},{222.48,61.48,338},{223.28,68.95,332.70},
    {224,75.68,325.73},{224.68,81.08,318.38},{225.48,85.99,299.35},
    {226.24,87.78,235.76},{227.04,86.64,190.93},{228,85.77,172.23},
    {228.96,85.55,168.82},{230.24,86.80,168.58},{231.60,88.72,184.74},
    {232,90,180},
}
for _,r in track do
    local p,h=rad(r[2]),rad(r[3])
    r[2]=V(cos(p)*sin(h),sin(p),-cos(p)*cos(h))
end
local function tangents(keys)
    for i,r in keys do
        local a,b=keys[math.max(1,i-1)],keys[math.min(#keys,i+1)]
        r[3]=(b[2]-a[2])/(b[1]-a[1])
    end
end
tangents(track)
function M.orientation(t,R)
    -- Ease the last few degrees into the asset's actual catch-pin geometry.
    local n=R.curve(track,t):Lerp(Vector3.yAxis,R.ease(t,228.35,231.12)).Unit
    local side=V(n.Z,0,-n.X)
    if side.Magnitude<1e-6 then return CFrame.identity end
    local pitch=math.atan2(side.Magnitude,n.Y)
    -- Spin about the long axis is fitted. The windward tiles face the
    -- airflow on descent and the lugs square up before the arms close.
    local roll=rad((22-18*R.ease(t,202,209)+7.6*R.ease(t,209,214.9))*(1-R.ease(t,214.9,223)))
    return CFrame.fromAxisAngle(side.Unit,pitch)*A(0,roll,0)
end
-- Port / starboard fore and aft readouts. The forward mesh already carries
-- its stowed dihedral. Convert to hinge deltas before posing the parts.
local flaps={
    {193.8,30.5,31.5,33.5,34.5},{197.08,27,36,37.5,36},
    {202.24,37,25.5,36,38.5},{205.16,36,28,38.5,40.5},
    {208,34.5,31.5,44.5,39.5},{209.76,32,36.5,47,38.5},
    {212.36,33.5,31.5,42.5,40.5},{214,35,30,41,39.5},
    {215.24,31.5,23,40,41.5},{216.24,23,16,42,44.5},
    {216.96,16,13,45.5,44.5},{217.38,12.5,12,46.5,44.5},
    {218.24,11.5,12,46.5,44.5}
}
local hinge={}
for column=2,5 do
    local list={}
    for i,r in flaps do list[i]={r[1],r[column]} end
    tangents(list)
    list[#list][3]=0
    hinge[column]=list
end
function M.flap(t,R,fore,sign)
    if t<=191 then return 0 end
    local col=(if fore then 2 else 4)+(if sign>0 then 1 else 0)
    local rest=if fore then flaps[#flaps][col] else 1.5
    return sign*(R.curve(hinge[col],t)-rest)*R.ease(t,191,196)
end
return M
