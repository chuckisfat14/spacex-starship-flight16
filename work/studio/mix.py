from pathlib import Path
import sys,json
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parent/'deps'))
import soundfile as sf
import numpy as np
from scipy import signal
folder=p/'Flight16_Stack/Audio'
folder.mkdir(exist_ok=True)
audio,rate=sf.read(p/'music-34s-065b7ec4e77d.wav')
def cut(a,b):return audio[int(rate*a):int(rate*b)].copy()
def filt(x,hz,kind='highpass',n=3):return signal.sosfilt(signal.butter(n,hz,kind,fs=rate,output='sos'),x,axis=0)
def edge(x,l=.01,r=.035):
    m=min(len(x),round(rate*l));n=min(len(x),round(rate*r))
    x=x.copy()
    if m:x[:m]*=np.linspace(0,1,m)[:,None]**1.4
    if n:x[-n:]*=np.linspace(1,0,n)[:,None]**1.4
    return x
def loop(x,s=.29):
    n=int(rate*s)
    k=np.linspace(0,np.pi/2,n)[:,None]
    return np.vstack([np.sin(k)*x[:n]+np.cos(k)*x[-n:],x[n:-n]])
def save(n,x,l,r,peak=.86):
    x=edge(filt(x,27),l,r)
    x*=peak/abs(x).max()
    sf.write(folder/(n+'.ogg'),x,rate,format='OGG',subtype='VORBIS',compression_level=.28)
    y,s=sf.read(folder/(n+'.ogg'))
    print(n,len(y)/s,round(abs(y).max(),3),round(10*np.log10((y**2).mean()),1))
ign=cut(5.94,9.18)
save('Ignition',ign,.009,.67)
save('Ascent',loop(cut(7.69,14.65),.48),0,0)
hiss=filt(cut(14.93,17.9),1800)
hiss=filt(hiss,9500,'lowpass')
save('Deluge',loop(hiss,.44),0,0,.68)
sep=cut(17.973,22.31)
save('HotStage',sep,.006,.56)
air=signal.resample_poly(filt(cut(14.85,17.88),735),19,12,axis=0)
save('Slipstream',loop(air,.39),0,0,.7)
impact=cut(23.937,32.59)
save('Impact',impact,.004,.74,.90)
save('Rumble',filt(loop(cut(7.1,12.55)),175,'lowpass'),0,0)
audio,rate=sf.read(p/'music-15.5s-26711609beaa.wav')
save('Shear',cut(.254,3.42),.018,.28,.79)
save('Collapse',cut(4.98,13.52),.008,.23,.86)

