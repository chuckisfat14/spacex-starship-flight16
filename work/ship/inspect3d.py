import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from look import *
opt=sys.argv[sys.argv.index('--')+1:]
setup(int(opt[0]))
if not D.collections.get('S43_Studio'):
    world();lights()
for arg in opt[1:]:
    title,a,e,z,w,x,y,*end=arg.split(',')
    ox,oy=(float(end[0]),float(end[1])) if len(end)>1 else (0.,0.)
    c=camera('Review-'+title,float(a),float(e),(ox,oy,float(z)),float(w),float(end[2]) if len(end)>2 else 110,float(end[3]) if len(end)>3 else None)
    path=O/'Progress.png' if title=='PROGRESS' else W/'renders'/(title+'.png')
    render(path,int(x),int(y))

