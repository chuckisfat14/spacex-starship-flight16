import os,sys
sys.path.insert(0,os.path.dirname(__file__))
from handoff import *
frag='Fragments' in D.filepath
setup(19,False)
print('Reopened',scene.name,flush=True)
images=[im for im in D.images if im.name.endswith('.png')]
assert all(im.packed_file for im in images) and len(images)==16,len(images)
if frag:
    assert sum(o.get('role')=='fragment' for o in scene.objects)==36
    scene.cycles.samples=20
    render(REVIEW/'Fragment_gallery.png',2250,1150)
    for v,z,sz in [('L',6.228,21.68),('M',1.972,9.1),('S',-.139,3.38)]:
        camera('Sample '+v,0,0,(0.,0.,z),sz)
        render(W/'renders'/f'Fragment{v}.png',1548,440)
else:
    assert len([o for o in scene.objects if o.get('role')=='primary'])==50
    for i,t,w,h in [(1,'Ship_43',1320,2350),(2,'Heat_shield',1320,2350),(3,'Forward_flaps',1820,1604),(4,'Propulsion',1730,1200),(5,'Nose_detail',1760,1820),(7,'Aft_detail',1840,1480),(8,'Shield_profile',1320,2350)]:
        scene.camera=next(o for o in scene.objects if o.type=='CAMERA' and o.name.startswith(f'{i:02} |'))
        render(REVIEW/(t+'.png'),w,h)

