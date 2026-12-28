"""Local production only. Two original unsampled Sound effects, 48 kHz stereo."""
from place import *
from scipy import signal
import soundfile as sf
def master(name,source,rms,loop=None):
    source_file=p/source
    signal0,sr=sf.read(source_file,always_2d=True)
    assert sr==48000 and signal0.shape[1]==2
    a=signal.sosfiltfilt(signal.butter(3,29,'highpass',fs=sr,output='sos'),signal0,axis=0)
    if loop:
        a=a[:round(9.91*sr)]
        n=round(loop*sr)
        blend=np.linspace(0,np.pi/2,n)[:,None]
        cross=a[-n:]*np.cos(blend)+a[:n]*np.sin(blend)
        a=np.vstack([a[n:-n],cross])
        # Rotate to a clean portion of the pass, keep the crossfade off the seam.
        a=np.roll(a,round(.754*sr),axis=0)
    else:
        n=round(.018*sr);a[:n]*=np.linspace(0,1,n)[:,None]
        n=round(.214*sr);a[-n:]*=np.linspace(1,0,n)[:,None]
    a*=min(10**(rms/20)/np.mean(a**2)**.5,1.5/abs(a).max())
    a=.88*np.tanh(a/.88)
    out=p/'Flight16_Stack/Audio'/(name+'.ogg')
    sf.write(out,a,sr,format='OGG',subtype='VORBIS')
    x,rate=sf.read(out,always_2d=True)
    assert np.isfinite(x).all() and rate==sr and x.shape==a.shape and abs(x).max()<.98
    print(name,len(x)/rate,20*np.log10(np.mean(x**2)**.5),abs(x).max(),np.linalg.norm(x[0]-x[-1]))
if __name__=='__main__':
    master('Hoist','music-9s-98ef4210db7b.wav',-18.45)
    master('Truck','music-12s-b903a4c1fe14.wav',-17.3,.72)
