from timing import *
import re
def movie(name,marks):
    src=rb/'Review'/(name+'.mp4')
    args=['-hide_banner','-i',src,'-threads','4','-f','null','-']
    proc=subprocess.run(list(map(str,[ffmpeg]+args)),capture_output=True,check=True)
    log=proc.stderr.decode('utf8','replace')
    meta=re.search(r'Duration: (\d+):(\d+):([\d.]+)',log)
    channels=['Video: h264','Audio: aac','1776x960','48000 Hz','stereo','30 fps']
    assert all(x in log for x in channels)
    dur=float(meta[1])*3600+float(meta[2])*60+float(meta[3])
    bad=[a[:140] for a in log.splitlines() if any(token in a.lower() for token in ['error','invalid','deprecated','failed','corrupt'])]
    assert not bad,bad
    print(name,round(dur,3),'sec',round(src.stat().st_size/1e6,1),'MB',flush=True)
    for j,mark in enumerate(marks):
        pipe(['-ss',mark,'-i',src,'-frames:v',1,'-an','-y',p/(name+'M'+str(j)+'.png')])
    (p/(name+'_meta.json')).write_text(json.dumps(dict(duration=dur,bytes=src.stat().st_size,video='H.264',size=[1776,960],fps=30,audio='AAC stereo 48kHz',errors=bad)))
times={'Debris':[.93,3.94,5.65,8.68,10.32,15.97,20.02,23.44,25.12,27.5,34.46,36.98,38.9,40.99,44.6,46.28,49.61,50.73,54.13,56.73,60.2,65.86,69.33,72.54],
       'Flight16':[1.01,5.1,8.8,11.4,14.9,18.9,19.4,23,26.91,28.73,29.58,31.92,35.36,37.46,40.7,46.54,50.5,55.5,57.5,61.4,64.67,66.15,68.5,76.14]}
if __name__=='__main__':
    for n in sys.argv[1:]:movie(n,times[n])
