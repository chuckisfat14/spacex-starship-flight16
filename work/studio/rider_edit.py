"""A short onboard cut that retains real-time prelaunch physics and native game UI."""
from cut import *
from sheets import sheet,Image
import cut
def state(slug):
    label='RideClip_'+slug
    s=Scene(label)
    # The mission time remains at -10 during exploration. Map this waiting
    # period to negative seconds counted back from the start of countdown.
    if slug in ('Deck','Ship'):
        content=s.spec
        a,b=np.array(content['samples']['samples']).T/1000
        launch=np.nonzero(b>-9.995)[0][0]
        offset=float(a[launch]-(b[launch]+10))
        print(slug,content['events'],'countdown at',offset,flush=True)
        if 'sourceTime' not in content:
            content['sourceTime']=content['samples']['samples']
            content['samples']['samples']=[[round(1000*i),round(1000*(j if j>-9.995 else min(-10,i-offset-10)))] for i,j in zip(a,b)]
            (p/(label+'.json')).write_text(json.dumps(content,indent=1))
            s=Scene(label)
    else:offset=0
    return s,offset
def run(finish):
    labels=[];seq=[];mixlist=[];files=[];times=[]
    def put(a,b,tag,txt,width=520):
        labels.append(title(a,b,tag,txt,x=48,y=138,w=width))
    def take(slug,a,b,tag='',caption='',width=430):
        s,offset=state(slug)
        if a is None:a=-9.8-offset
        b=a+round((b-a)*FPS)/FPS
        index=sum(r[2] for r in mixlist)
        if tag:put(index+.26,index+min(3.48,b-a-.12),tag,caption,width)
        print(slug,round(a,2),b,'range',s.time[0],s.time[-1],flush=True)
        assert s.time[0]<=a+.02 and s.time[-1]>=b-.04
        seq.append((s.name,a,b,1))
        mixlist.append((81,a,b-a,1))
        times.append([slug,index,a,b])
        if not finish:
            for t,frame in zip(np.linspace(a,b-.12,6),s.getids(np.linspace(a,b-.12,6))):
                f=p/'f16_takes'/(slug+'-%.2f.png'%t)
                payload=pipe(['-ss',s.stamps[frame],'-i',s.url,'-an','-map','0:v:0','-frames:v','1','-vf','scale=430:200','-pix_fmt','rgb24','-f','rawvideo','-'])
                Image.frombytes('RGB',(430,200),payload).save(f)
                files.append(f)
        return s,offset
    deck,origin=take('Deck',None,-8.7,'PAD 2    /    ON FOOT','Walk up to the hull',429)
    (_,attach,release,rejoin,count)=deck.spec['events']
    put(attach[0]/1000-1.52,release[0]/1000-1.25,'HOLD E    /    ATTACH','The rope takes your weight',562)
    put(release[0]/1000-1.08,rejoin[0]/1000-.66,'HOLD E    /    DETACH','Step back onto the deck',517)
    put(rejoin[0]/1000-.52,count[0]/1000+.90,'HOLD E    /    REATTACH','Go limp before launch',482)
    take('Ship',None,-8.91,'HOLD E    /    UPPER DECK','Attach to Ship 43',416)
    take('Ship',-2.5,4.2,'PAD 2    /    LAUNCH','Hold on',308)
    take('Pass',16.12,21.38,'SHIP 43    /    ASCENT','Hot staging',371)
    take('Blue',39.2,50.9,'ABOVE THE COAST','Leaving Earth',407)
    take('Night',146.9,153.36,'SHIP 43    /    ORBIT','Weightless coast',395)
    take('Entry',184.38,193.85,'ATMOSPHERIC ENTRY','Return to Starbase',448)
    take('Arms',225.68,235.19,'TOWER 2    /    RECOVERY','Ship catch',400)
    (p/'Ride_edit.json').write_text(json.dumps(times,indent=1))
    if not finish:
        sheet(files,p/'RiderScreen.png',6,224)
        return
    cut.W,cut.H=deck.size
    produce('Ride',seq,mixlist,labels,'Flight 16 | Ride the rocket')
if __name__=='__main__':run('finish' in sys.argv)

    (p/'RideMarks.json').write_text(json.dumps(deck.spec['events'],indent=1))
