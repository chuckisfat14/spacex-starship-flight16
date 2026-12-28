from pathlib import Path
import sys,subprocess
sys.path.insert(0,'../deps')
import imageio_ffmpeg as f
w,col=int(sys.argv[1]),int(sys.argv[2])
src=sys.argv[3:]
opts=[]
for file in src:
    opts+=['-i',file+'.png']
graph=';'.join(f'[{i}:v]scale={w}:-2[a{i}]' for i,x in enumerate(src))+';'
graph+=''.join('[a'+str(i)+']' for i in range(len(src)))+f'xstack=inputs={len(src)}:layout='
graph+='|'.join(('+'.join(['w0']*(i%col)) or '0')+'_'+('+'.join(['h0']*(i//col)) or '0') for i in range(len(src)))+':fill=black'
subprocess.run([f.get_ffmpeg_exe(),'-loglevel','error','-y',*opts,'-filter_complex',graph,'-frames:v','1','sheet.png'],check=True)
