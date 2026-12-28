import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from look import *
opts=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
setup(int(opts[7]) if len(opts)>7 else 7)
if not D.collections.get('S43_Studio'):
    world();lights()
a,e,t,w=map(float,opts[:4]) if len(opts)>=4 else (145,5,26,58)
c=camera('S43 review',a,e,(0,0,t),w)
x,y=(int(opts[4]),int(opts[5])) if len(opts)>5 else (660,1150)
if len(opts)>9:c.location.x+=float(opts[8]);c.location.y+=float(opts[9])
p=(W/'renders'/(opts[6]+'.png')) if len(opts)>6 and opts[6]!='PROGRESS' else O/'Progress.png'
render(p,x,y)

