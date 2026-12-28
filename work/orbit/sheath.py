"""Original local plasma field for the traced Flight 16 forebody and chine sheets."""
from terrain import *
def field():
    rng=np.random.default_rng(164314)
    v,u=(np.indices((256,512))+.5)/np.array([256,512])[:,None,None]
    def noise(x,y):
        a=rng.standard_normal((y,x))
        return map_coordinates(a,[v*(y-1),u*(x-1)],mode='reflect',order=3)
    def bell(x,s):return np.exp(-(x/s)**2)
    p=noise(7,21)*.52+noise(14,38)*.35+noise(42,117)*.19+noise(94,210)*.08
    a=np.abs(2*v-1)
    # Bow shock wrapped around the tiled face and over the blunted nose.
    ridge=.63+.07*u+.012*p
    root=.092+.020*noise(12,11)
    hot=bell(u,.129)
    shoulder=bell(a-ridge,.085+.014*p)
    body=(.052+.19*shoulder+.08*hot)*(.8+.2*p)
    body+=.53*hot+.36*bell(u-root,.023)*hot+.22*bell(u-.74,.16)*shoulder
    depth=ramp(u,.002,.018)*ramp(u,1.,.736)*ramp(a,1,.78)
    alpha=depth*np.maximum(body,0)
    cold=col([212,30,106])
    pink=col([255,89,118])
    base=mix(cold,pink,np.clip(.36+.54*hot+.23*p,0,1))
    base=mix(base,col([255,232,156]),np.clip(.23*hot+alpha*.40+.33*hot*shoulder,0,1))
    shield=np.concatenate((base,up(alpha*255)),axis=2)
    # Narrow white-pink streaks entrained in a broader rose envelope.
    # Increasing U is aft. V runs from the windward side into the wake.
    n=noise(6,6)*.58+noise(13,13)*.24+noise(27,30)*.14
    w=v+.036*n+.009*p
    radius=.055+.16*ramp(u,.05,.73)
    center=.22+.13*np.sin(1.95*u)+.027*np.sin(19*u)+.06*noise(5,2)
    fog=bell(w-center,radius*1.38)
    color=col([160,18,106])+up(fog)*col([95,35,18])
    rim=bell(w-center-.105,radius*1.72)
    a=.23*rim+.59*fog
    heat=bell(w-center,radius*.64)*.57
    # Filaments diverge along the side of the vehicle and curl behind the flaps.
    for i in range(39):
        q=rng.normal(.32,.126)
        q+=u*rng.uniform(-.18,.27)+rng.uniform(.008,.061)*np.sin(rng.uniform(4,13)*u+rng.uniform(0,7))
        q+=.021*n+.006*p
        t=bell(w-q,rng.uniform(.002,.035))*bell(u-rng.uniform(.23,.81),rng.uniform(.065,.29))
        heat+=t*rng.uniform(.065,.275)
        a+=t*rng.uniform(.04,.22)
    mask=ramp(u,.017,.327)*ramp(u,.988,.689)*ramp(v,.005,.098)*ramp(v,.986,.807)
    alpha=mask*np.clip(a*(1+.124*p),0,1)
    color=mix(color,col([255,155,167]),np.clip(heat+.1*p,0,1))
    color=mix(color,col([255,232,205]),np.clip((heat-.55)*.98,0,1))
    plume=np.concatenate((color,up(alpha*255)),axis=2)
    return np.clip(np.rint(np.concatenate((shield,plume),axis=0)),0,255).astype('u1')
def save():
    (HERE/'QA').mkdir(exist_ok=True)
    p=field()
    preview=np.uint8(p[:,:,:3]*(p[:,:,3:]/255.))
    Image.fromarray(preview).save(HERE/'QA'/'sheath.png')
    data=zstd.ZstdCompressor(level=12).compress(p.tobytes())
    (cache/'Heat.zst').write_bytes(data)
    print('Heat',p.shape,len(data))
if __name__=='__main__':save()
