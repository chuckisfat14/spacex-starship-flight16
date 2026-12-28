import sys
from pathlib import Path
W0=Path(__file__).resolve().parent
sys.path.insert(0,str(W0))
from study import *
bpy.ops.wm.open_mainfile(filepath=str(PROJECT))
params=sys.argv[sys.argv.index('--')+1:]
quality=params and params[0]=='final'
if quality:params=params[1:]
for key in params:
    no,fr=map(int,key.split('.'))
    s=next(a for a in bpy.data.scenes if a.name.startswith('%02d'%no))
    active(s)
    s.frame_set(fr)
    gpu()
    s.cycles.samples=32 if quality else 6
    s.render.resolution_percentage=100 if quality else 36
    target=DEST/'Previews' if quality else W/'look'
    target.mkdir(exist_ok=True)
    title={1:'ShipStrike',2:'BoosterStrike',3:'ShipScrape',4:'BoosterScrape',5:'Sections',6:'FragmentKit'}[no]
    s.render.filepath=str(target/f'{title}_{fr:03}.png')
    bpy.ops.render.render(write_still=True)
    print('VIEW',s.name,fr,s.camera.name,s.render.filepath,flush=True)
