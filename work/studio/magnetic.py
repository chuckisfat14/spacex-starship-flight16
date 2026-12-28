"""Make the offline NOAA/BGS WMM-2025 module and cross-check field elements with the published test vectors."""
from place import *
import zipfile,subprocess
archive=zipfile.ZipFile(p/'WMM2025COF.zip')
data=archive.read("WMM2025COF/WMM.COF").decode().splitlines()
rec=[]
for l in data[1:]:
    if len(l.split())!=6:continue
    n,m,g,h,dg,dh=l.split()
    n,m=int(n),int(m)
    schmidt=math.sqrt((1 if m==0 else 2)*math.factorial(n-m)/math.factorial(n+m))
    rec.append('    {%d,%d,%.16g,%s,%s,%s,%s},'%(n,m,schmidt,g,h,dg,dh))
assert len(rec)==90
source="""-- Geomagnetic main field, evaluated locally in the Earth-fixed tower frame.
-- WMM2025, NOAA NCEI and British Geological Survey. https://doi.org/10.25921/aqfd-sd83
-- n, m, Schmidt factor, g, h, and annual rates. Nanoteslas, decimal years.
local coefficients={
"""+'\n'.join(rec)+"""
}
local M={}
local rad,sin,cos,sqrt=math.rad,math.sin,math.cos,math.sqrt
local a,e2=6378.137,0.0066943799901413
local function earth(phi,lambda,h)
    local s,c=sin(phi),cos(phi)
    local n=a/sqrt(1-e2*s*s)
    return (n+h)*c*cos(lambda),(n+h)*c*sin(lambda),(n*(1-e2)+h)*s
end
local function project(x,y,z,phi,lambda)
    local d=x*cos(lambda)+y*sin(lambda)
    return y*cos(lambda)-x*sin(lambda),z*cos(phi)-d*sin(phi),z*sin(phi)+d*cos(phi)
end
local function main(x,y,z,year)
    local r=sqrt(x*x+y*y+z*z)
    local lon=math.atan2(y,x)
    local s=z/r
    local c=math.max(1e-10,sqrt(x*x+y*y)/r)
    local sn,cs={},{}
    for m=0,12 do sn[m],cs[m]=sin(m*lon),cos(m*lon) end
    local north,east,up=0,0,0
    local P,D={[0]=1},{[0]=0}
    local t=year-2025
    local f=6371.2/r
    local amp=f*f
    for _,row in ipairs(coefficients) do
        local n,m,w=row[1],row[2],row[3]
        local i=n*13+m
        if m==0 then amp*=f end
        local v,d
        if m==n then
            v=(2*n-1)*c*P[i-14]
            d=(2*n-1)*(c*D[i-14]-s*P[i-14])
        else
            local k,j=(2*n-1)/(n-m),(n+m-1)/(n-m)
            v=k*s*P[i-13]-j*(P[i-26] or 0)
            d=k*(c*P[i-13]+s*D[i-13])-j*(D[i-26] or 0)
        end
        P[i],D[i]=v,d
        local g,h=(row[4]+t*row[6])*amp*w,(row[5]+t*row[7])*amp*w
        local b=g*cs[m]+h*sn[m]
        north-=b*d
        east+=(g*sn[m]-h*cs[m])*v*m/c
        up+=b*v*(n+1)
    end
    local d=c*up-s*north
    return d*cos(lon)-east*sin(lon),d*sin(lon)+east*cos(lon),s*up+c*north
end
-- Independent entry point for checking N, E, Down against the WMM published reference cases.
function M.reference(year,h,latitude,longitude)
    local phi,lambda=rad(latitude),rad(longitude)
    local x,y,z=earth(phi,lambda,h)
    local dx,dy,dz=main(x,y,z,year)
    local e,n,u=project(dx,dy,dz,phi,lambda)
    return n,e,-u
end
local lat,lon=rad(25.9970461),rad(-97.15806655)
local x0,y0,z0=earth(lat,lon,.013048)
local cl,sl,cp,sp=cos(lon),sin(lon),cos(lat),sin(lat)
function M.at(point)
    -- Input and output use X east, Y up, Z south. Metres in, microteslas out.
    local e,n,u=point.X*.001,-point.Z*.001,point.Y*.001
    local d=cp*u-sp*n
    local x,y,z=x0+cl*d-sl*e,y0+sl*d+cl*e,z0+cp*n+sp*u
    local dx,dy,dz=main(x,y,z,2026+354.89/365)
    local be,bn,bu=project(dx,dy,dz,lat,lon)
    return Vector3.new(be*.001,bu*.001,-bn*.001)
end
return M
"""
(p/'Magnetic.luau').write_text(source,encoding='utf8')
test=archive.read("WMM2025COF/WMM2025_TestValues.txt").decode().splitlines()
cases=np.array([[float(x) for x in l.split()] for l in test if l.strip() and not l.startswith('#')])
luau='local M=(function()\n'+source+'\nend)()\n'
luau+='\n'.join('print(M.reference(%s))'%','.join(map(str,x[:4])) for x in cases)
(p/'magnetic_test.luau').write_text(luau)
r=subprocess.check_output([p.parent/'booster/runtime/luau/luau.exe',p/'magnetic_test.luau'],text=True)
y=np.array([list(map(float,line.split())) for line in r.splitlines()])
error=np.abs(y-cases[:,7:10])
print("NOAA test cases",len(cases),"largest residual, nT",error.max(),"max NED",np.max(error,axis=0))
assert error.max()<.01
(p/'WMMtests.json').write_text(json.dumps(dict(source="https://www.ncei.noaa.gov/sites/default/files/2024-12/WMM2025COF.zip",cases=len(cases),maxAbsError_nT=error.max(),maxAbsNED_nT=np.max(error,axis=0).tolist()),indent=1))
