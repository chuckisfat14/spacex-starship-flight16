"""Decode the final stream independently of the captured takes and audit motion, captions and sound."""
from timing import *
from sheets import sheet,Image
import re,hashlib
title=next((k for k in ('Ride','Deployment') if k in sys.argv),'Recovery')
dest=rb/'Review'/(title+'.mp4')
probes=[1.15,6.1,9.5,10.8,14.5,19.2,23,27.1,29.06,31,34.5,42,51,56.8,66.5,70.1,74.23,80,88.3,96,102,105,112.2,119,124.2,128.05,132.1,139.75,151,155,159,161,166.9,172.7,176,182,187,190.1,197,200.46,203,210,218,226,230,238,242,248,253.8,258]
if __name__=='__main__':
    data=subprocess.run([ffmpeg,'-hide_banner','-i',str(dest)],capture_output=True).stderr.decode('utf8',errors='replace')
    print(data[:1200],flush=True)
    surface=re.search(r'Duration: (\d+):(\d+):([\d.]+)',data)
    d=int(surface[1])*3600+int(surface[2])*60+float(surface[3])
    duration=262.0
    if title=='Deployment':
        duration=54.5
        probes=[1,3,5.95,6.43,7.48,8.43,11.24,14.92,16.47,18.86,21,25,28,32,36.24,39.2,41.24,43.2,45.52,46.04,46.92,48.73,50,53.7]
    if title=='Ride':
        edits=rows('Ride_edit')
        duration=sum(t1-t0 for _,_,t0,t1 in edits)
        probes=[start+fraction*(t1-t0) for _,start,t0,t1 in edits for fraction in (.14,.3,.62,.92)]
    assert abs(d-duration)<.036
    assert all(t in data for t in ['Video: h264','Audio: aac','48000 Hz','stereo','30 fps'])
    size=list(map(int,re.search(r'Video: h264.*?\b(\d{3,4})x(\d{3,4})\b',data).groups()))
    assert size[0]>=1500 and size[1]>=720
    source={'Deployment':'V3Bay_01','Recovery':'FlightV3_01','Ride':'RideClip_Deck'}[title]
    assert size==Scene(source).size
    src=pipe(['-xerror','-threads','4','-i',dest,'-map','0:v:0','-an','-vf','scale=86:40','-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo','-'])
    img=np.frombuffer(src,dtype='uint8').reshape((-1,86*40))
    assert len(img)==round(duration*30)
    diff=abs(np.diff(img.astype('f'),axis=0)).mean(axis=1)
    mean=img.mean(axis=1)
    def spans(mask,threshold):
        intervals=np.where(np.diff(mask.astype('i'),prepend=0,append=0))[0].reshape(-1,2)
        return [[round(a/30,3),round(b/30,3)] for a,b in intervals if b-a>=threshold]
    black=spans(mean<3,5)
    freeze=spans(diff<.002,7)
    middle=img.reshape((-1,40,86))[:,8:-8,12:-12]
    missing=spans((abs(middle.mean(axis=(1,2))-26)<5)&(middle.std(axis=(1,2))<1.8),3)
    assert not missing,(title,'Studio viewport was minimized',missing)
    assert not black,(title,'Black frames',black)
    print("Near-black",black[:14],"Static",freeze[:12],flush=True)
    src=pipe(['-xerror','-i',dest,'-map','0:a:0','-vn','-ac','2','-ar','48000','-f','f32le','-'])
    wave=np.frombuffer(src,dtype='<f4').reshape((-1,2))
    assert abs(len(wave)/48000-d)<.044 and np.isfinite(wave).all()
    rms=10*np.log10((wave*wave).mean(axis=0))
    peak=float(abs(wave).max())
    print('Stereo RMS',rms,'peak',peak,flush=True)
    assert (rms>-45).all() and peak<1
    takes=rows(title+'_takes')
    repeats=sum(i[2] for i in takes)
    meta=dict(video='H.264',audio='AAC 48 kHz stereo',size=size,fps=30,frames=len(img),duration=d,bytes=dest.stat().st_size,
              stereoRmsDbfs=[round(float(n),3) for n in rms],peak=round(peak,4),takes=len(takes),resampledDuplicates=repeats,
              nearBlackSeconds=black,blankViewportSeconds=missing,staticSeconds=freeze,sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
    print(meta,flush=True)
    (p/(title+'_meta.json')).write_text(json.dumps(meta,indent=1))
    folder=p/('reelqa_'+title)
    folder.mkdir(exist_ok=True)
    images=[]
    for i,time in enumerate(probes):
        f=folder/(f'{i:02d}_{time:.2f}.png')
        pipe(['-ss',time,'-i',dest,'-an','-frames:v',1,'-vf','scale=860:400','-y',f])
        images.append(f)
    for index in range(0,len(images),18):sheet(images[index:index+18],p/(title+'pilot%d.png'%(index//18)),3,329)
