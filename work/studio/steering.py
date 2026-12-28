"""Allocate time to steering deflections while preserving the survey centreline."""
from road import *
from scipy.interpolate import PchipInterpolator
from scipy.integrate import cumulative_trapezoid
def schedule():
    sample=np.load('transit.npy')
    s,x,y,h,angle=sample.T
    d=np.linspace(0,s[-1],round(s[-1]*4)+1)
    path=CubicSpline(s,sample[:,1:3],axis=0)
    vec=path(np.minimum(s[-1],d+5.8))-path(np.maximum(0,d-5.8))
    heading=np.unwrap(np.arctan2(vec[:,0],-vec[:,1]))
    curvature=np.abs(np.gradient(heading,d))
    # Allocate real screen seconds on the bends. Hide most of the long
    # straightaway time lapse behind the scheduled orbital insert.
    events=[(134,31),(138.5,94),(144.3,184),(147.5,430),
            (152.9,3680),(156.1,3938),(160.5,4098),(165.1,4195),
            (169.55,4255.25),(170,s[-1])]
    seconds=[129,130,131,132,133]; distances=[0,.92,3.97,10.28,19.26]
    for ((t0,s0),(t1,s1)) in zip(events,events[1:]):
        ds=np.linspace(s0,s1,max(60,round((s1-s0)*4)))
        gain=5.9 if s0==31 else 24 if s0<184 else 140 if s0==184 else 460 if s0==430 else 182 if s0==3680 else 59 if s0<4098 else 19
        dt=1+gain*np.interp(ds,d,curvature)
        f=cumulative_trapezoid(dt,ds,initial=0)
        inv=t0+f/f[-1]*(t1-t0)
        steps=round((t1-t0)*18)+1
        times=np.linspace(t0,t1,steps,endpoint=False)
        seconds.extend(times);distances.extend(np.interp(times,inv,ds))
    seconds.append(170);distances.append(s[-1])
    sec=np.array(seconds)
    data=PchipInterpolator(sec,distances)
    slopes=data(sec,1);slopes[0]=slopes[-1]=0
    from scipy.interpolate import CubicHermiteSpline
    path=CubicHermiteSpline(sec,distances,slopes)
    t=np.arange(129,170,.01)
    ds=path(t);w=np.rad2deg(np.gradient(np.interp(ds,d,heading),t))
    print('max yaw',max(abs(w)),t[np.argmax(abs(w))],'deg/s')
    for a,b in zip([129,135,138.5,144.55,146.55,153.85,156.2,160.5,165.1],[135,138.5,144.55,146.55,153.85,156.2,160.5,165.1,170]):
        q=(t>=a)&(t<b)
        print(a,b,round(max(abs(w[q])),1),'degrees/s',round(max(path(t[q],1)),1),'m/s presentation')
    assert np.min(path(t,1))>=-.00001 and np.min(np.diff(sec))>0
    (p/'RoadTime.luau').write_text('-- Compressed return to Mega Bay 1. Time, route distance and derivative.\nreturn {\n'+''.join('{%.6f,%.6f,%.6f},\n'%x for x in zip(sec,distances,slopes))+'}\n')
if __name__=='__main__':schedule()
