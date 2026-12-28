import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from shell import *
for i in range(len(FACES)):addnose(i)
refresh()
# Near-orthogonal photo checks. Photo P2 uses the local pixel diameter near the root.
# First row is the observed width at sensor-row y. Width is normalized by 1422 px * 9 m.
trace=[(135,195),(175,248),(230,316),(300,400),(360,470),(410,522),(520,636),(590,704)]
fit=[(row,round(.5*w*9/1422,4),round(radius(H-(row-87)*9/1422),4)) for row,w in trace]
mx=max(abs(x-y) for _,x,y in fit)
assert mx<.18,fit
for i in range(len(FACES)):
    ob=get(nose_id(i))
    assert abs(origin(ob).z-(NOSE[i]+NOSE[i+1])/2)<.001
    assert abs(ob.dimensions.x/2-radius(NOSE[i]))<.01
save_stage(3,'Eight nose sections meet the barrel tangentially. The largest radius difference at eight sampled rows of image 2 is %.0f mm before perspective correction.'%(mx*1000),{'nose_trace_y_ref_model':fit,'published_to_estimated':'Stations and tip rounding are photographic fits. The ceramic crown reaches 52.10 m.'})

