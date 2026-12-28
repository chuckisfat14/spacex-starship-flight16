from place import *
import imageio_ffmpeg as ff,subprocess
def frames(name,ts,width=550,cols=3):
    info=rows(name)
    src=info['media']['artifacts']
    m=json.load(open(src['manifest']))
    off=(info['samples']['clock']-m['creation_timestamp_ms'])/1000
    a,b=np.array(info['samples']['samples']).T/1000
    t=np.interp(ts,b,a)+off
    stamps=np.array([row['pts']/90000 for row in json.load(open(src['frame_times']))])
    ids=sorted(set([np.argmin(abs(stamps-x)) for x in t]))
    sel='+'.join(f'eq(n\\,{i})' for i in ids)
    print('times',str(np.round(np.interp(stamps[ids]-off,a,b),2)))
    f=f'select={sel},scale={width}:-2,tile={cols}x{int(np.ceil(len(ids)/cols))}'
    subprocess.run([ff.get_ffmpeg_exe(),'-loglevel','error','-y','-i',src['video'],'-an','-vf',f,'-frames:v','1',name+'_stills.png'],check=True)
if __name__=='__main__':frames(sys.argv[1],[float(k) for k in sys.argv[4:]],int(sys.argv[2]),int(sys.argv[3]))
