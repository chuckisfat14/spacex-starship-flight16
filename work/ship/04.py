import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from flaps import *
trials={}
for fw in (True,False):
    for s in (-1,1):
        root=doflap(fw,s)
        a0=Vec(hinge(fw,s,0));a1=Vec(hinge(fw,s,1));mid=origin(root)
        shift=[]
        for ang in (0,12,29,54,70,0):
            root.rotation_axis_angle=(s*radians(ang),*root['hinge_axis']);refresh()
            err=max((root.matrix_world@(p-mid)-p).length for p in (a0,a1))
            assert err<1e-5
            shift.append(err)
        trials[root.name]=max(shift)
assert sum(o.get('role')=='primary' for o in scene.objects)==35
save_stage(4,'Four swept flaps and four fixed hinge fairings are independent. Six test poses on each flap kept the hinge endpoints fixed to within 0.01 mm.',{'axis_drift_m':trials,'aero_span_m':2*AFT,'canard_span_m':2*FWD})

