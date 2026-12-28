"""Inspect the first rendered frames after camera changes to space."""
from take_qa import *
def crossing(label,cut):
    archive(label)
    s=Scene(label,True)
    # Keep every captured frame near the switch for inspection and compare luminance.
    a=pipe(['-threads','3','-i',s.url,'-an','-map','0:v:0','-vf','scale=258:120,setpts=N/(30*TB)','-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-'])
    data=np.frombuffer(a,'u1').reshape(-1,120,258,3)
    assert len(data)==len(s.time)
    lum=data.mean(axis=(1,2,3))
    target=np.arange(-.4,.81,.11)+cut
    ids=s.getids(target)
    print(label,'Brightness',np.round(lum[ids],1).tolist(),flush=True)
    files=[]
    for i,j in enumerate(ids):
        f=takes/(label+'_%03d_%+.02fs.png'%(j,s.time[j]-cut))
        Image.fromarray(data[j]).save(f)
        files.append(f)
    segment=lum[np.abs(s.time-cut)<.085]
    history=lum[(s.time>=cut-.062)&(s.time<=cut+.068)]
    result={'samples':int(len(lum)),'cameraChangeSec':cut,'minimumCoverLuma':float(min(segment)),
        'maximumCoverLuma':float(max(history)),'revealedLuma':float(lum[ids[-1]]),
        'aroundCut':[[round(s.time[j]-cut,3),round(lum[j],1)] for j in range(len(lum)) if abs(s.time[j]-cut)<.53]}
    return result,files
def validate(tag):
    checks,files={},[]
    for i,t in enumerate((85,144.3,170)):
        nm=('Horizon'+['09','14','16'][i]) if tag=='local' else 'CloudCheck'+str(i+1)
        checks[nm],views=crossing(nm,t)
        files+=views
    sheet(files,p/('orbitCuts_'+tag+'.png'),6,206)
    (p/('cameraCheck_'+tag+'.json')).write_text(json.dumps(checks,indent=1))
    for name,d in checks.items():
        assert d['minimumCoverLuma']<15 and d['revealedLuma']>d['minimumCoverLuma']+4,(name,d)
        assert d['maximumCoverLuma']<62,(name,d)
if __name__=='__main__':validate(sys.argv[1])

