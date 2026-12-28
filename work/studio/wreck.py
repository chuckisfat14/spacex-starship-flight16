"""A short physics reel, cut from actual muted Studio playtests with project cues."""
from cut import *
def watch_damage():
    track=[]
    chapters=[]
    sound=[]
    captions=[]
    n=0
    def section(titleText,tag,name,mode,start,end,rate=1,width=418,length=2.73):
        nonlocal n
        labels=[]
        if type(name)==str:
            labels=[(name,start,end,rate)]
        else:
            tip=start
            for key,v in name:
                labels.append((key,tip,v,rate))
                tip=v
            assert abs(tip-end)<.0001
        if titleText:
            captions.append(title(n+.138,n+length,tag,titleText,w=width))
            chapters.append(dict(name=titleText,tag=tag,start=round(n,3),rate=rate))
        track.extend(labels)
        period=(end-start)/rate
        sound.append((mode,start,period,rate))
        n+=period
    section('Chase a hull panel','B23   /   LIVE PHYSICS','C_Boost',1,43.768,51.548,width=444,length=2.45)
    section('Radial spread','OVERHEAD   /   HALF SPEED','D_Field',1,44.070,47.58,.5,400,2.36)
    section('Ship scrape','TOWER 2   /   7 M/S',[('D_Slip',27.126),('C_Graze',31.22),('D_Slip',33.08)],2,23.59,33.08,width=343)
    section('Booster scrape','TOWER 2   /   7 M/S','D_Graze',3,23.87,32.61,width=348,length=2.28)
    section('Booster strike','TOWER 2   /   166 M/S','D_Boost',5,40.635,53.087,width=379,length=2.81)
    section('Ship strike','TOWER 2   /   206 M/S','D_Alt',4,51.079,61.720,width=356,length=2.85)
    section('Heat shield in flight','S43   /   HALF SPEED',[('D_Wide',55.592),('C_Alt',61.538)],4,54.007,61.538,.5,width=423,length=3.25)
    section('Tower wreckage','AFTER IMPACT   /   PAD 02','D_Ship',4,63.774,68.27,width=388,length=3.24)
    for k in dict.fromkeys(f[0] for f in track):
        Scene(k,True)
    (p/'chapters.json').write_text(json.dumps(chapters,indent=1))
    produce('Debris',track,sound,captions,'Starbase | Live debris physics and Tower 2 impact tests')
if __name__=='__main__':watch_damage()
