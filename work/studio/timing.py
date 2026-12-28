"""Align nominal camera cuts with the frames actually recorded by the Studio client."""
from place import *
import imageio_ffmpeg as ff,subprocess
ffmpeg=ff.get_ffmpeg_exe()
hits=[44.74423128,55.1787053]
h={1:44.74423128,2:26.79865128931,3:26.27055917,4:54.54073855,5:43.96698385}
def cuts(k):
    if k==8:return [-6.25,-3,3.45,8.75,12.35,16.48,18,24,30,36.1,44,50,56.2,61,67.65,72.34,76.53,77,85,94.25,97,101.7,107.1,116.8,122.7,124.1,129.62,129.9,134.7,144.3,156.1,161.15,166.24,170,178.45,185.7,198,206,213.7,220,225.8,234.6,242,249.78]
    if k==1:return [-6.25,-3,3.45,8.75,12.35,16.48,20.06,24.4,27.08,30.5,36.25,hits[0]-3.55,hits[0]+4.02,hits[1]-3.12]
    if k<=3:return [h[k]+t for t in (2.27,4.37)]
    return [h[k]+t for t in (-1.31,-.32,.99)]+([h[k]+9.28] if k==5 else [])
def pipe(args,**kw):
    return subprocess.check_output([ffmpeg,'-loglevel','error',*map(str,args)],**kw)
class Scene:
    def __init__(self,name,verify=False):
        self.name=name
        info=self.spec=rows(name)
        src=info['media']['artifacts']
        self.meta=m=json.load(open(src['manifest']))
        self.size=[m['video'][k]for k in ('width','height')]
        self.url=src['video']
        off=(info['samples']['clock']-m['creation_timestamp_ms'])/1000
        a,b=np.array(info['samples']['samples']).T/1000
        stamps=np.array([row['pts']/90000 for row in json.load(open(src['frame_times']))])
        self.stamps=stamps
        self.time=np.interp(stamps-off,a,b)
        self.cuts=[]
        k=info['mode']
        speed=info.get('speed',1)
        if verify:
            src=pipe(['-i',self.url,'-map','0:v:0','-an','-vf','scale=128:72,setpts=N/(30*TB)','-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo','-'])
            img=np.frombuffer(src,dtype='uint8').astype('f').reshape((-1,128*72))
            assert len(img)==len(stamps),(len(img),len(stamps))
            diff=np.r_[0,abs(np.diff(img,axis=0)).mean(axis=1)]
            pivots=[]
            if info['angle']==0:
                for cut in cuts(k):
                    if name.startswith(('Horizon','CloudCheck')) and cut in (85,144.3,170):continue
                    if not self.time[0]+.03<cut<self.time[-1]-.04:continue
                    ids=np.where(abs(self.time-cut)<(.32 if k==8 else .195))[0]
                    if not len(ids):continue
                    best=ids[np.argmax(diff[ids])]
                    if diff[best]<4.5 or best<1:continue
                    shift=(self.time[best]+self.time[best-1])/2-cut
                    self.cuts.append([cut,int(best),round(float(shift),4),round(float(diff[best]),1)])
                    if abs(shift)<(.305 if k==8 else .12):pivots.append(shift)
            delta=float(np.median(pivots)) if pivots else -.011*speed
            (p/(name+'_sync.json')).write_text(json.dumps(dict(shift=delta,cuts=self.cuts)))
            print(name,info["media"]["status"],self.size,round(self.time[0],2),round(self.time[-1],2),'frames',len(self.time),'dt',np.round(np.percentile(np.diff(self.time),[50,95,100]),3),'cuts',self.cuts,flush=True)
        else:
            sy=rows(name+'_sync') if (p/(name+'_sync.json')).exists() else {'cuts':[],'shift':-.011*speed}
            self.cuts=sy['cuts'];delta=sy['shift']
        self.time=np.interp(stamps-off-delta/speed,a,b)
        for cut,i,_,_ in self.cuts:
            self.time[:i]=np.minimum(self.time[:i],cut-.0001)
            self.time[i:]=np.maximum(self.time[i:],cut+.0001)
    def frames(self,indices):
        """Decode only the ordered RGB-independent frames selected from this take."""
        assert (np.diff(indices)>=0).all()
        npx=int(np.prod(self.size)*3//2)
        cmd=[ffmpeg,'-loglevel','error','-threads','4','-i',self.url,'-map','0:v:0','-an','-vf','setpts=N/(30*TB)','-fps_mode','passthrough','-pix_fmt','yuv420p','-f','rawvideo','-']
        with subprocess.Popen(cmd,stdout=subprocess.PIPE,bufsize=npx*4) as proc:
            seen=-1
            for i in indices:
                while seen<i:
                    packet=proc.stdout.read(npx);seen+=1
                    if len(packet)!=npx:raise EOFError((seen,i,len(packet)))
                yield packet
            while proc.stdout.read(npx*2):pass
            assert proc.wait()==0
    def getids(self,target):
        j=np.searchsorted(self.time,target)
        j=np.minimum(len(self.time)-1,np.maximum(j,1))
        j-=(target<.5*(self.time[j]+self.time[j-1]))
        for cut,f,_,_ in self.cuts:
            j=np.where(target<cut,np.minimum(f-1,j),np.maximum(f,j))
        return j
if __name__=='__main__':
    for name in sys.argv[1:]:Scene(name,True)
