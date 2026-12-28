import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from stage_lighting import *
k=int(sys.argv[sys.argv.index('--')+1])
sc=equip()
if k==2:view(sc,40,5,(0,0,38),68,500,1280)
elif k==3:view(sc,27,27,(0,0,68.9),13,1100,920)
elif k==4:view(sc,19,40,(0,-.5,66.9),21,1152,1024)
elif k==5:view(sc,131,9,(0,0,38),74,520,1390)
elif k==6:view(sc,149,-26,(0,0,4.85),14,1200,1000)
elif k==7:view(sc,32,-39,(0,0,1.98),12.3,1280,1080)
else:view(sc,133,8,(0,0,36.15),79,680,1630)
render(sc,PV/f'{k:02d}.png',10)
import shutil
shutil.copyfile(PV/f'{k:02d}.png',O/'Progress.png')
progress(k)
