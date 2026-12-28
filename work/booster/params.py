from pathlib import Path
from math import *
import json,time
W=Path(__file__).resolve().parent
O=W.parent.parent/'outputs'/'Booster23'
T=O/'Textures'
FB=O/'Studio'
ST=W/'stages'
CHK=W/'checks'
PV=W/'preview'
K=3.5
R=4.50
H=72.30
Z0=3.25
ZT=69.30
ZFIN=65.46
ZPAD=64.70
PADX=4.82
TOP=132.
PITCH=(ZT-Z0)/36.
AFT=Z0+PITCH*2
FIN_IN=4.69
FIN_OUT=8.64
FIN_HW=1.74
FIN_H=.52
FINS=[('L',270),('R',90),('Rudder',0)]
CHINES=[('Tall_R',160,36.95),('Tall_L',200,36.95),('Short_R',59,28.77),('Short_L',301,28.77)]
ENGINES=[('Core',1.10,[0,108,252],0.),('Inner',2.53,[18+36*n for n in range(10)],.30),('Outer',4.37,[9+18*n for n in range(20)],.50)]
SECTIONS=[('Lower_%02d'%(i+1),3+2*i,4+2*i) for i in range(10)]+[('Common',23,25),('Upper_01',26,27),('Upper_02',28,30),('Upper_03',31,32),('Upper_04',33,35),('Crown',36,36)]
STAGENAMES=['Dimensions and fit','Steel tank sections','Dome and hot-stage truss','Three grid fins and catch pads','Four chines and raceway','Thrust plate and aft skirt','33 individual Raptor 3 engines','Flight 16 exterior details','Distance models and collision review','Separate breakup library','Assembly, export and verification']
def az(deg,r,z):return (sin(radians(deg))*r,-cos(radians(deg))*r,z)
def engines():
    i=0
    for group,r,degs,z in ENGINES:
        for a in degs:
            i+=1
            yield (i,group,a,az(a,r,z))
def record(k,data,summary):
    data['stage']=k;data['label']=STAGENAMES[k-1];data['summary']=summary;data['checked_utc']=time.strftime('%Y-%m-%d %H:%M:%S UTC',time.gmtime())
    (CHK/f'{k:02d}.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
    progress(k)
    print('Stage',k,'verified',summary,flush=True)
def progress(k):
    text=['# Booster 23 · Flight 16','',f'**{k} of 11 stages checked** · '+('Next up is '+STAGENAMES[k].lower() if k<11 else 'Assembly review complete')+'.','',
        '[Build index](../Build%20progress.md) · [Mission record](https://www.spacex.com/launches/starship-flight-16/) · [Flight 16 gallery](https://www.spacexfrance.com/booster-23-plus-belles-images-capture-starship-16/)','']
    if (O/'Progress.png').is_file():text+=['![Latest rendered view](Progress.png)','']
    text+=['| Stage | Result |','| --- | --- |']
    for i in range(1,k+1):
        d=json.loads((CHK/f'{i:02d}.json').read_text(encoding='utf-8'))
        text+=['| '+str(i)+'. '+d['label']+' | '+d['summary']+' |']
    text+=['','## Alignment in metres','','| Datum | Blender coordinates |','| --- | --- |','| Ship interface in booster space | 0, 0, 72.30 |','| Left and right catch seats | ±4.82, 0, 64.70 |','| Booster origin on the launch mount | 0, −33.50, 3.70 |','| Booster origin at catch | 0, −33.50, 64.30 |','','The vehicle is shown in intact launch trim. Local dimensions and catch locations are photo-based estimates used for simulation. The lowest central nozzle exits define the origin.']
    (O/'Progress.md').write_text('\n'.join(text)+'\n',encoding='utf-8')

