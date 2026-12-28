import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from look import *
setup(9);world();lights()
for k in [1,2]:
    D.collections['S43_Flight'].hide_render=True
    c=D.collections[f'LOD{k}_Ship'];c.hide_render=False;c.hide_viewport=False
    for azimuth,e,target,sz,wd,ht,name in [(48,-6,26,56.4,718,1380,'full'),(208,-9,26,56.4,718,1380,'rear'),(2,-4,44,17,968,924,'nose')]:
        camera(f'Check{k}_{name}',azimuth,e,(0,0,target),sz)
        render(W/'renders'/f'L{k}{name}.png',wd,ht)
    c.hide_render=True;c.hide_viewport=True

