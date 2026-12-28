"""Reference ground track for the compressed lap. Frame X along track, Y up, Z starboard."""
from pathlib import Path
import sys,math
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'deps'))
import numpy as np
from math import radians as rad,sin,cos
lat0=rad(25.996)
lon0=rad(-97.15)
az=rad(102)
N=16
n=1024
edge=4
latLimit=rad(33.0)
start=np.array([cos(lat0)*cos(lon0),cos(lat0)*sin(lon0),sin(lat0)])
east=np.array([-sin(lon0),cos(lon0),0])
north=np.cross(start,east)
along=north*cos(az)+east*sin(az)
port=np.cross(start,along)
# Fixed winter solar geometry, one lighting cycle around the compressed lap.
latSun=rad(-23.44)
lonSun=rad(-116.)
sun=np.array([cos(latSun)*cos(lonSun),cos(latSun)*sin(lonSun),sin(latSun)])
solar=np.array([np.dot(along,sun),np.dot(start,sun),-np.dot(port,sun)])
wmts='https://gibs.earthdata.nasa.gov/wmts/epsg4326/best/'
sources={'BM':('BlueMarble_ShadedRelief/default/500m','jpeg',4),
         'VIIRS':('VIIRS_NOAA20_CorrectedReflectance_TrueColor/default/2026-12-21/250m','jpeg',5),
         'Night':('VIIRS_Night_Lights/default/2016-01-01/500m','png',5)}
def orient(theta,side):
    C=np.cos(side)
    X,Y,Z=np.sin(theta)*C,np.cos(theta)*C,-np.sin(side)
    x,y,z=(X*a+Y*b-Z*c for a,b,c in zip(along,start,port))
    return np.rad2deg(np.arcsin(z)),np.rad2deg(np.arctan2(y,x)),x*sun[0]+y*sun[1]+z*sun[2]
def curves(i,s=n,d=edge):
    u=(np.arange(-d,s+d)+.5-d)/(s-d*2)
    v=1-u*2
    return (u+i-0.5)*(math.tau/N),latLimit*(.335*v+.665*v**3)
def domain(i,s=n,d=edge):
    a,b=curves(i,s,d)
    return orient(a[None,:],b[:,None])
def tiles(i,src):
    lat,lon,dot=domain(i,256,3)
    step=288/2**sources[src][2]
    X,Y=(lon+180)/step,(90-lat)/step
    mask=np.ones_like(dot,dtype=bool)
    # Daylight and twilight use the full cloud field. Night lights are absent on the day side.
    if src=='Night': mask=dot<.17
    ij=set()
    for sx in [-.02,.02]:
        for sy in [-.02,.02]:
            pairs=np.stack(((Y[mask]+sy).astype(int),(X[mask]+sx).astype(int)%int(360/step)),axis=1)
            ij.update(map(tuple,np.unique(pairs,axis=0)))
    return ij
def path(src,k):
    return HERE/'wmts'/src/f'{k[0]}-{k[1]}.{sources[src][1]}'
def url(src,k):
    q,f,z=sources[src]
    return f'{wmts}{q}/{z}/{k[0]}/{k[1]}.{f}'
if __name__=='__main__':
    print('Initial sun vector',solar)
    for i in range(N): print(i,*[round(w,2) for w in orient(i*math.tau/N,0)])
