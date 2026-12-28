"""Studio video takes for the primary double recovery, with original effects from its cue list."""
from cut import *
import cut
spans=[-10,3.45,16.48,30,44,56.2,67.65,77,85,97,107.1,116.8,129.9,144.3,156.1,164.72,178.45,191,206,220,234.6,242,252]
seq=[('FlightV3_%02d'%(i+1),a,b,1) for i,(a,b) in enumerate(zip(spans,spans[1:]))]
# Labels run on video time. The game's first frame is T minus ten.
CHAPTERS=[(0,'Pad 2'),(7,'Ignition'),(26.7,'Hot staging'),(30.3,'Boostback'),(40,'Ship ascent'),(56.5,'Booster relight'),(69,'Booster catch'),(79,'Lower to mount'),(82.4,'Insertion'),(95,'Starlink V3'),(103,'Transporter'),(111,'Lift and swing'),(126.8,'Load the stand'),(139,'Leave the pad'),(154.3,'Turn for deorbit'),(166.1,'Mega Bay 1'),(171.2,'Deorbit burn'),(180,'Reentry'),(201,'Return from WNW'),(224,'Landing flip'),(236,'Ship catch'),(247,'Service position')]
def report():
    opt=[]
    for name,a,b,rate in seq:
        start=max(-10,a-.66)
        stop=min(252,b+.42)
        speed=max(.5,math.ceil((stop-start)/26.55*100)/100)
        opt.append(f'{name},8,{start:.2f},{stop:.2f},Live,0,{speed:.2f}')
    print(' '.join(opt))
def run(finish=False):
    sizes=[]
    for name,a,b,rate in seq:
        s=Scene(name,True)
        sizes.append(s.size)
        assert min(s.time)<=a+.051 and max(s.time)>=b-.051,(s.time[0],s.time[-1])
    assert len(set(map(tuple,sizes)))==1
    if not finish:return
    cut.W,cut.H=sizes[0]
    launch=Scene(seq[1][0])
    frame=launch.getids(np.array([4.84]))[0]
    pipe(['-ss',launch.stamps[frame],'-i',launch.url,'-an','-frames:v',1,'-q:v',2,'-y',rb/'Review/Recovery.jpg'])
    tags=[
        (.21,4.65,'STARBASE    /    ROBLOX SIMULATION','Flight 16    ·    Double recovery',623),
        (7.33,10.77,'PAD 2    /    IGNITION','Booster 23 + Ship 43',476),
        (26.65,29.78,'STAGE SEPARATION','Hot staging',339),
        (30.68,33.96,'SUPER HEAVY','Boostback burn',399),
        (40.26,44.63,'STARSHIP    /    ESE','Climb to orbit',357),
        (56.61,60.06,'SUPER HEAVY','Landing burn',375),
        (69.06,74.85,'TOWER 2    /    01','Booster catch',372),
        (79.68,84.23,'PAD 2    /    SECURE','Lower to launch mount',517),
        (82.61,86.15,'SHIP 43    /    RAPTOR','Orbit insertion',400),
        (95.36,100.82,'STARLINK V3    /    24 SPACECRAFT','Deploying from Ship 43',543),
        (104.74,106.87,'TRANSPORTER','Twin modular platforms',527),
        (111.84,115.91,'TOWER 2    /    TRANSFER','Lift from the mount',437),
        (117.47,122.5,'CARRIAGE    /    SLEW','Swing over the stand',492),
        (126.97,130.68,'TRANSPORTER','Seat the booster',416),
        (134.48,138.93,'STARLINK V3    /    PAYLOAD BAY','Final releases',479),
        (140.02,143.42,'STARBASE    /    CONVOY','Leave the pad',393),
        (154.67,159.51,'SHIP 43    /    COAST','Turning for deorbit',451),
        (166.42,170.64,'PRODUCTION SITE','Approach Mega Bay 1',505),
        (171.51,175.84,'SHIP 43    /    RAPTOR','Deorbit burn',399),
        (180.14,185.29,'SHIP 43    /    RETURN','Atmospheric entry',440),
        (202.22,207.63,'WEST-NORTHWEST','Back over Starbase',469),
        (217.03,221.82,'STARSHIP','Belly descent',341),
        (224.47,228.72,'THREE ENGINES','Flip to vertical',394),
        (236.4,242.49,'TOWER 2    /    02','Ship catch',334),
        (247.67,251.74,'CARRIAGE','Lower to service',428),
        (256.39,261.1,'FLIGHT 16    /    SIMULATION','Both vehicles recovered',535)]
    labels=[title(a,b,c,d,w=e) for a,b,c,d,e in tags]
    produce('Recovery',seq,[(8,-10,262,1)],labels,'Flight 16 | Double recovery at Starbase')
if __name__=='__main__':
    if 'show' in sys.argv:report()
    else:run('finish' in sys.argv)

