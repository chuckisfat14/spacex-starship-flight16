"""Companion to the two-stage reel. The original sound mix follows Ship's perspective."""
from cut import *
import cut
spans=[80,90.5,100.8,112.8,123.4,134.5]
seq=[('V3Bay_%02d'%(i+1),a,b,1) for i,(a,b) in enumerate(zip(spans,spans[1:]))]
def run(finish=False):
    sizes=set()
    for name,a,b,_ in seq:
        s=Scene(name,True)
        sizes.add(tuple(s.size))
        assert min(s.time)<=a+.051 and max(s.time)>=b-.051
    assert len(sizes)==1
    if not finish:return
    cut.W,cut.H=next(iter(sizes))
    first=Scene(seq[0][0])
    frame=first.getids(np.array([86.73]))[0]
    pipe(['-ss',first.stamps[frame],'-i',first.url,'-an','-frames:v',1,'-q:v',2,'-y',rb/'Review/Deployment.jpg'])
    tags=[
        (.22,4.43,'FLIGHT 16    /    SIMULATION','24 Starlink V3 satellites',516),
        (5.02,7.53,'SHIP 43    /    EXIT SLOT','First release',389),
        (8.32,13.78,'STARLINK V3    /    PHOTOVOLTAICS','Extending both arrays',551),
        (14.56,18.42,'DISPENSER    /    INTERIOR','Inside the stack',413),
        (19.19,24.33,'SATELLITE CAMERA    /    SIMULATION','Looking back at Ship',552),
        (26.03,30.59,'ORBITAL COAST    /    NIGHT SIDE','Over the night side',510),
        (34.81,39.32,'STARLINK V3    /    NIGHT SIDE','Solar array rollout',498),
        (40.12,43.82,'DISPENSER    /    INTERIOR','Final group',403),
        (46.48,49.35,'PAYLOAD    /    24 OF 24','Closing the door',418),
        (50.06,54.01,'STARSHIP    /    FLIGHT 16','Deployment complete',505)]
    labels=[title(a,b,c,d,w=e) for a,b,c,d,e in tags]
    produce('Deployment',seq,[(82,80,54.5,1)],labels,'Flight 16 | Deploying 24 Starlink V3 satellites in Roblox Studio')
if __name__=='__main__':run('finish' in sys.argv)
