import sys, bpy, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from params import *
file=OUT/'Previews'/'Tower2_Motion.mp4'
clip=bpy.data.movieclips.load(str(file))
meta={'name':file.name,'size_bytes':file.stat().st_size,'frames':clip.frame_duration,'frame_rate':clip.fps,'width':clip.size[0],'height':clip.size[1]}
print(meta)
assert clip.frame_duration==570 and abs(clip.fps-30)<.001 and tuple(clip.size)==(1280,720)
(AUDIT/'film.json').write_text(json.dumps(meta,indent=2),encoding='utf8')
