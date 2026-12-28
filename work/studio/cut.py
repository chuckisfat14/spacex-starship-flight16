"""Prepare viewing copies from Studio viewport footage. Output uses only the nine project sounds."""
from cues import *
FPS=30
W,H=1776,960
cap=head="""[Script Info]
ScriptType: v4.00+
PlayResX: 1776
PlayResY: 960
YCbCr Matrix: TV.709
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: ID,Segoe UI,21,&H00E0C976,&H00EDEDED,&H00000000,&H00000000,-1,0,0,0,100,100,2.6,0,1,0,0,7,0,0,0,1
Style: Header,Segoe UI Semibold,43,&H00F6F7FF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: Panel,Segoe UI,12,&H2B1A1209,&H00191409,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
def stamp(s):
    n=round(s*100)
    return f'{n//360000:d}:{n//6000%60:02d}:{n//100%60:02d}.{n%100:02d}'
def title(a,b,tag,txt,x=57,y=798,w=400):
    def layer(n,st,u,v,s,extra=''):
        return f'Dialogue: {n},{stamp(a)},{stamp(b)},{st},,0,0,0,,{{\\pos({u},{v})\\fad(170,220){extra}}}'+s+'\n'
    return (layer(0,'Panel',x,y,f'm 0 0 l {w} 0 {w} 103 0 103',r'\p1')+
        layer(1,'Panel',x,y,'m 0 0 l 4 0 4 103 0 103',r'\p1\c&HE3DC81&\alpha&H00&')+
        layer(2,'ID',x+26,y+16,tag)+layer(2,'Header',x+24,y+40,txt))
def produce(name,shots,ac,captions,subtitle,save=True):
    dest=rb/'Review'/(name+'.mp4') if save else p/(name+'.mp4')
    header=head.replace('PlayResX: 1776','PlayResX: '+str(round(W*960/H)))
    (p/(name+'.ass')).write_text(header+''.join(captions),encoding='utf8')
    wave=name+'.wav'
    duration=master(ac,wave)
    vf=f'ass={name}.ass,fade=t=in:st=0:d=.17,fade=t=out:st={duration-.61}:d=.585,setsar=1'.replace('d=.','d=0.')
    cmd=[ffmpeg,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','yuv420p','-video_size',str(W)+'x'+str(H),'-framerate',str(FPS),'-i','-','-i',wave,'-vf',vf,'-pix_fmt','yuv420p','-c:v','libx264','-preset','medium','-threads','8','-crf','16','-movflags','+faststart','-c:a','aac','-b:a','256k','-ar','48000','-metadata','title='+subtitle,'-metadata','comment=Roblox Studio capture | Original sound effects | Fictional damage sequence | Map data © OpenStreetMap contributors and ESA WorldCover 2021','-shortest',str(dest)]
    if name in ('Recovery','Ride','Deployment'):
        cmd[cmd.index('-metadata')+3]='comment=Original Roblox Studio simulation and effects | Condensed illustrative flight | NASA GIBS | Map data © OpenStreetMap contributors and ESA WorldCover 2021'
    total=0
    clock=0
    stats=[]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for label,start,end,play in shots:
            s=Scene(label)
            assert abs(s.time[0]-start)<.08 or s.time[0]<start
            assert s.time[-1]>=end-.052,(label,s.time[-1],end)
            assert s.size==[W,H]
            clock+=(end-start)/play
            count=round(clock*FPS)-total
            targets=np.linspace(start,end,count,endpoint=False)+.5*(end-start)/count
            indices=s.getids(targets)
            median,high,peak=np.percentile(abs(s.time[indices]-targets),[50,95,100])
            stats.append([label,count,int((np.diff(indices)==0).sum()),round(float(median*1000),2),round(float(high*1000),2),round(float(peak*1000),2)])
            print('Take',stats[-1],flush=True)
            for frame in s.frames(indices):
                proc.stdin.write(frame)
                total+=1
        proc.stdin.close()
        assert proc.wait()==0
    print(dest,total,total/FPS,round(duration,3),dest.stat().st_size)
    assert abs(total/FPS-duration)<.036
    (p/(name+'_takes.json')).write_text(json.dumps(stats,indent=1))
def watch():
    seq=[('A_Launch',-10,3.45,1),('N_Climb',3.45,12.35,1),('N_Split',12.35,24.4,1),('N_Arc',24.4,36.25,1),('N_Fall',36.25,hits[0]+4.02,1),('N_Sea',hits[0]+4.02,54.59,1),('N_Final',54.59,hits[1]+13.85,1)]
    for part,*_ in seq:Scene(part,True)
    labels=[
        title(.19,3.65,'STARBASE   /   ROBLOX SIMULATION','Starship Flight 16',w=473),
        title(7.28,10.1,'PAD 02   /   LIFTOFF','Booster 23 + Ship 43',w=448),
        title(26.56,29.61,'STAGE SEPARATION','Hot staging',w=336),
        title(32.39,35.99,'FICTIONAL RETURN','All engines off',w=359),
        title(51.39,54.2,'SUPER HEAVY','Booster 23',w=281),
        title(62.21,64.62,'STARSHIP','Ship 43',w=233)]
    produce('Flight16',seq,[(1,-10,hits[1]+23.85,1)],labels,'Starship Flight 16 | Roblox simulation and alternate ending')
if __name__=='__main__':watch()
