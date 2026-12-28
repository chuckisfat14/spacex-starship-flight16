"""Run the unchanged local cue list with a no-audio Luau stub and render an original effects mix."""
from timing import *
import soundfile as sf
from scipy import signal,ndimage
def cues(mode):
    h0,h1=hits
    if mode==4:h1=h[4]
    if mode==5:h0=h[5]
    graze=mode in (2,3)
    begin=23 if graze else -10
    end=252 if mode==8 else 35 if graze else h1+13.85
    ev=[dict(time=h[mode],collapse=mode>=4)] if 1<mode<=5 else []
    evt='{' + ','.join('{time='+str(e['time'])+',collapse='+str(e['collapse']).lower()+'}' for e in ev) + '}'
    src=(p/'Soundtrack.luau').read_text()
    src='local F={start='+str(begin)+',finish='+str(end)+',graze='+str(graze).lower()+',hit={B='+str(h0)+',S='+str(h1)+'},events='+evt+'}\n'+'''local Instance={new=function(name) return {} end}
local service, preload={},{}
local task={spawn=function() end}
'''+('F.recovery=true\n' if mode==8 else '')+src[src.index('local Soundtrack={}'):src.index('function Soundtrack:mute')]
    src+='''
for _,r in Soundtrack.new(false,true).layers do
    print(r.s.Name,r.a,r.b,r.rate,r.level,r.rise,r.tail,r.s.Looped and 1 or 0,r.offset or 0,r.bus=="Ship" and 1 or 0)
end
'''
    m=p/'audio_rows.luau'
    m.write_text(src,encoding='utf8')
    raw=subprocess.check_output([p.parent/'booster/runtime/luau/luau.exe',m]).decode()
    result=[]
    for line in raw.strip().splitlines():
        parts=line.split()
        result.append([parts[0],*map(float,parts[1:])])
    return result
RATE=48000
def ease(x):
    u=x.clip(0,1)
    return u*u*(3-2*u)
def mix(rows,begin,duration,speed=1,windows=None):
    frames=round(RATE*duration)
    output=np.zeros((frames,2),'f')
    for name,t0,t1,rate,vol,rise,tail,loop,offset,ship in rows:
        i=max(0,math.ceil((t0-begin)*RATE/speed))
        j=min(frames,math.ceil((t1-begin)*RATE/speed))
        if i>=j:continue
        data,sr=sf.read(lib/'Audio'/(name+'.ogg'),dtype='float32',always_2d=True)
        assert sr==RATE and data.shape[1]==2
        local=begin-t0+np.arange(i,j)/sr*speed
        tc=(local*rate+offset)*sr
        env=ease(local/rise)*ease((t1-t0-local)/tail)*vol
        if windows:
            # Audible perspective follows the cuts, with a brief transition.
            t=local+t0
            close=np.zeros_like(local)
            for start,stop in windows:
                if start<t1+.25 and stop>t0-.25:
                    close+=ease((t-start+.035)/.26)*ease((stop-t+.206)/.26)
            env*=close if ship else 1-close
        if loop:tc=tc%len(data)
        else:
            env*=ease((len(data)-1-tc)/(sr*.024))
            tc[tc>=len(data)-1]=len(data)-1
        ix=tc.astype('i4')
        nxt=(ix+1)%len(data)
        y=data[ix]+(data[nxt]-data[ix])*(tc-ix)[:,None]
        output[i:j]+=y*env[:,None]
    return output
def payload_audio():
    """Close-up film mix. Reuse original mechanical effects for structure-borne movement."""
    import re
    script=(rb/'Source/Payload.luau').read_text(encoding='utf8')
    times=[float(t) for t in re.search(r'local exits=\{([^}]+)\}',script).group(1).split(',')]
    assert len(times)==24 and times==sorted(times)
    out=[['Hoist',80.2,84.41,.81,.17,.28,.48,False,1.18,True],
         ['Hoist',126.53,128.94,1.06,.16,.16,.26,False,2.35,True]]
    for i,t in enumerate(times):
        # The push begins 0.89 s before clearance. The next bus settles into place at the end.
        gain=1 if t<88 or 94.25<=t<98.86 or 119.74<=t<=129.62 else .24
        out.append(['Hoist',t-.89,t-.23,1.23+.03*(i%4),.235*gain,.066,.115,False,.9+(i%6)*.72,True])
        if i<23:out.append(['Shear',t-.095,t+.205,.74+.048*(i%3),.164*gain,.016,.212,False,.82,True])
    return out
def master(seq,src):
    pieces=[]
    events={}
    for mode,begin,length,speed in seq:
        if mode not in events:
            events[mode]=cues(8 if mode in (81,82) else mode)
            if mode==82:events[mode].extend(payload_audio())
            if mode==81:
                events[mode].append(['Slipstream',-45,-9.75,.67,.042,1,.35,1,0,0])
        windows=[(44,191)] if mode in (81,82) else [(72.34,76.53),(85,94.25),(124.1,129.62),(144.3,156.1),(161.15,166.24),(170,191)] if mode==8 else None
        a=mix(events[mode],begin,length,speed,windows)
        edge=int(RATE*.128)
        a[:edge]*=ease(np.arange(edge)/edge)[:,None]
        a[-edge:]*=ease(np.arange(edge)[::-1]/edge)[:,None]
        pieces.append(a)
    a=np.vstack(pieces)
    sos=signal.butter(2,24,btype='highpass',fs=RATE,output='sos')
    a=signal.sosfilt(sos,a,axis=0)
    # Light limiting on effects transients, preserving the relative silence on descent.
    peak=ndimage.maximum_filter1d(np.max(np.abs(a),axis=1),1900)
    g=.82/np.maximum(peak,.85)
    # A symmetric envelope for the offline preview.
    sm=ndimage.uniform_filter1d(ndimage.uniform_filter1d(g,440),970)
    a=a*sm[:,None]*1.36
    a=.944*np.tanh(a)
    print('Audio',src,len(a)/RATE,round(float(10*np.log10(np.mean(a*a))),2),'dBFS RMS, peak',round(float(abs(a).max()),3))
    sf.write(src,a,RATE,subtype='PCM_24')
    return len(a)/RATE
if __name__=='__main__':
    print('Cues',list(map(lambda i:len(cues(i)),range(1,6))))
    master([(1,-10,79.025,1)],'00_sound.wav')
