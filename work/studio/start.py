"""Prepare the local, dependency-free review index."""
from place import *
parts=['Countdown','Liftoff','Ascent','Vehicle camera','Hot staging','All engines off','Booster fall','Booster impact','Ship impact']
reel=rows('chapters')
shows=[
 dict(src='Recovery.mp4',poster='Recovery.jpg',name='Double recovery',chapters=[('Pad 2',0),('Liftoff',7),('Hot staging',26.7),('Booster catch',66.2),('Insertion',82.4),('Starlink V3',95),('Lift and transfer',111),('Night convoy',139),('Deorbit',171.2),('Entry',180),('Return from WNW',201),('Ship catch',224)]),
 dict(src='Debris.mp4',poster='Breakup.png',name='Debris tests',chapters=[(a['name'],a['start']) for a in reel]),
 dict(src='Flight16.mp4',poster='Launch.png',name='Ground impacts',chapters=list(zip(parts,[0,7,13.45,18.75,26.48,32,40.5,52.1,62.4])))]
names=['Launch site','On the coast','The upper carriage','Hold-down clamps','Ship disconnect','From the apron','Tower clearance','The two pads','Tower elevation','On approach','Heat shield','Service hardware']
sites=['Pad 2','Starhopper','Pad 1','Starbase sign','Gigabay','Mega Bays','Rocket Garden','Starbase Village','Massey’s']
assets=[
 ('Launch assembly','LaunchSite/Flight16.blend','LaunchSite/Guide.md','26 animated objects · 331 frames',[(f'LaunchSite/View_{i+1:02}.png',name) for i,name in enumerate(names)]),
 ('Ship 43','Ship43/Ship43.blend','Ship43/Guide.md','52.1 m · 50 primary assemblies',[(f'Ship43/Review/{name}.png',desc) for name,desc in zip(['Propulsion','Heat_shield','Forward_flaps','Nose_detail','Aft_detail','Ship_43','Shield_profile','Fragment_gallery'],['Six Raptor engines','Tile detail','Forward flaps','Nose markings','Aft hardware','Steel side','Windward side','Fragment variants'])]),
 ('Booster 23','Booster23/Booster23.blend','Booster23/Guide.md','72.3 m · 60 primary assemblies',[(str(q.relative_to(out).as_posix()),q.stem.split('_',1)[1].replace('HotStage','Hot staging').replace('CatchBar','Catch bar').replace('UpperBelt','Upper belt').replace('Flight16','Flight 16')) for q in sorted((out/'Booster23/Review').glob('*.png'),key=lambda x:(x.name[:2]!='02',x.name))]),
 ('Tower 2','Mechazilla/Mechazilla_Tower2.blend','Mechazilla/Guide.md','146.3 m · Separate carriage and arms',[(f'Mechazilla/Previews/{n}.png',n.replace('Tower2','Tower 2')) for n in ('Arms','Carriage','Catch','Couplings','Electrical','Clear','Service','Stairs','Tower2','Wide')]),
 ('Pad 2','Pad2/Pad2.blend','Pad2/Guide.md','20 clamps · Two booster connections',[(f'LaunchSite/View_{i:02}.png',names[i-1]) for i in [4,10,6,8]]),
 ('Starlink V3','StarlinkV3/StarlinkV3.blend','StarlinkV3/Guide.md','24 payloads · Two roll-out blankets each',[(f'StarlinkV3/{n}.png',desc) for n,desc in [('Deployment','Extended solar arrays'),('Stowed','Stowed for deployment'),('Optics','Optical heads and inspection camera')]]),
 ('Transporter','Transport/Transport.blend','Transport/Guide.md','24 steerable axles · 96 tires · Three escorts',[(f'Transport/{n}.png',desc) for n,desc in zip(['Stand','Axles','Escort','Convoy'],['Booster transport stand','Wheel banks','Pilot truck','Convoy layout'])]),
 ('Tower damage','Mechazilla/Destruction/Tower2_Damage.blend','Mechazilla/Destruction/Guide.md','290 sections · 20 fragment shapes',[(f'Mechazilla/Destruction/Previews/{n}.png',label) for n,label in zip(['ShipStrike_096','ShipStrike_238','BoosterStrike_057','ShipStrike_001','ShipScrape_052','BoosterScrape_179','FragmentKit_001'],['Collapse in progress','Settled wreckage','Booster contact','Before contact','Ship scrape','Booster scrape','Fragments'])]),
]
def timeline():
    import csv
    charts={}
    with (rb/'Review/Frame_times.csv').open(encoding='utf-8-sig') as f:
        for a in csv.DictReader(f):
            if a['scene'].endswith('scrape'): continue
            raw=charts.setdefault(a['edition'],{}).setdefault(a['scene'],{}).setdefault(a['debris'],[[] for _ in range(49)])
            raw[int(a['time_after_contact_ms'])//200].append(float(a['frame_ms']))
    for ed in charts.values():
        for each in ed.values():
            for kind,sets in each.items():
                assert all(sets)
                each[kind]=[[round(float(np.median(nums)),2),max(nums)] for nums in sets]
    return charts
def build():
    parts=rows('Ride_edit')
    labels=['Walk up to B23','Board Ship 43','Liftoff','Hot staging','Into orbit','Orbital coast','Reentry','Ship catch']
    assert len(parts)==len(labels)
    ride=next((rb/'Review/OnBoard').glob('boarding-05.*'))
    rideChapters=[(name,round(row[1],3)) for name,row in zip(labels,parts)]
    events=rows('RideMarks')
    rideChapters[1:1]=[('Attach',events[1][0]/1000-1.45),('Detach',events[2][0]/1000-1.08)]
    shows.append(dict(src='Ride.mp4',poster=ride.relative_to(rb/'Review').as_posix(),name='Ride the rocket',chapters=rideChapters))
    bay=rb/'Review/Deployment.jpg'
    assert bay.is_file()
    shows.append(dict(src='Deployment.mp4',poster=bay.relative_to(rb/'Review').as_posix(),name='Starlink V3',
        chapters=[('Payload bay',0),('First release',5.02),('Unfurling arrays',8.32),('Inside the stack',14.56),
                  ('Satellite view',19.19),('Night side',26.03),('Final group',40.12),('All 24 clear',46.48)]))
    for _,path,guide,_,images in assets:
        for item in [path,guide]+[pic[0] for pic in images]:assert (out/item).exists(),item
    doc=(p/'index.html').read_text(encoding='utf8')
    for name,data in [('MOVIES',shows),('ASSETS',assets),('SITES',sites),('PERFORMANCE',rows('metrics')),('TRACES',timeline())]:
        doc=doc.replace('__'+name+'__',json.dumps(data,ensure_ascii=False,separators=(',',':')))
    (out/'Start.html').write_text(doc,encoding='utf8')
if __name__=='__main__':build()

