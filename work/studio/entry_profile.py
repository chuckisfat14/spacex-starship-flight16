"""Smooth the illustrated WNW deceleration in the game's existing reference frame."""
from place import *
from scipy.interpolate import CubicSpline
from math import sin,cos,pi,radians
a=-.00028*2*pi
r=6371200+12800
D=np.array([cos(radians(12)),0,sin(radians(12))]); Y=np.array([0,1,0])
S=np.cross(D,Y)
toWorld=np.array([D,Y,S])
origin=S*0+[0,0,33.5]
t=np.array([191,196,201,206,210,214,217,220,223,226])
loc=np.array([[r*sin(a),r*cos(a)-6371200,0],[-7200,8720,180],[-3750,4880,485],[-1550,2397,444],[-674,1228,313],*[(np.array(k)-origin)@toWorld.T for k in [[-251,706,195],[-64,459,119],[-7,275,84],[1.27,168,61.7],[.65,132.22,41.6]]]])
v0=np.array([r*.00002*2*pi*cos(a)-710*sin(a),-r*.00002*2*pi*sin(a)-710*cos(a),0])
v1=np.array([-.42,-5.2,-4.8])@toWorld.T
def assess(loc,t):
    fit=CubicSpline(t,loc,bc_type=((1,v0),(1,v1)))
    for s in t:
        p,v,accel=fit(s),fit(s,1),fit(s,2)+9.81*Y
        print(int(s),'pos',p.round(1),'vel',v.round(2),'acc',round(np.linalg.norm(accel),2),'world',(v@toWorld).round(2))
if __name__=='__main__':assess(loc,t)
from scipy.optimize import minimize
def adjust(x):
    new=loc.copy()
    new[1:5]+=x.reshape(4,3)*[290,305,115]
    return new
def cost(x):
    q=adjust(x)
    fit=CubicSpline(t,q,bc_type=((1,v0),(1,v1)))
    a=np.linalg.norm(fit(t[:-3],2)+9.81*Y,axis=1)
    return np.mean((a/59)**12)**(1/4)+.06*np.sum(x*x)+.00018*a[0]**2
def run():
    res=minimize(cost,np.zeros(12),method='BFGS')
    print(res.message)
    assess(adjust(res.x),t)
if __name__=='__main__':run()
def departure():
    m=16.6
    co=18-m
    s=.165*(m-5)**2
    u=4.6*m+.105*m*m
    start=np.array([.055*(m-5)**3+s*co,39.85+2.3*m*m+.035*m**3+u*co-4*co*co])+np.array([s,u])/np.hypot(s,u)*62.2
    b=.00032*2*pi
    radius=6371200+14800
    v=np.array([radius*.000024*2*pi*cos(b)+700*sin(b),-radius*.000024*2*pi*sin(b)+700*cos(b)])
    pos=np.array([start,[310,1574],[1330,3330],[4170,6795],[9170,11638],[radius*sin(b),radius*cos(b)-6371200]])
    times=[18,22,28,34,40,44]
    def fit(dist):
        points=pos.copy()
        points[1:-1]+=dist.reshape((-1,2))*np.array([180,200])
        return CubicSpline(times,points,bc_type=((1,[s,u-8*co]),(1,v)))
    def cost(dx):
        f=fit(dx)
        g=np.linalg.norm(f(times,2)+[0,9.81],axis=1)
        return np.mean((g/61)**10)**.4+.04*np.sum(dx*dx)
    res=minimize(cost,np.zeros(8))
    f=fit(res.x)
    for moment in times:
        print(moment,f(moment).round(1),f(moment,1).round(2),np.linalg.norm(f(moment,2)+[0,9.81]))
if __name__=='__main__':departure()

