"""Accessible ring decks, switchback stairs, fixed ladders and outriggers."""
from geom import *
from s02 import L
def galleries(b):
    structure=b.part('Deck_Beams','access',role='Gallery framing, inward cantilevers')
    grids=b.part('Gallery_Treads','access',role='Inset grating floors')
    guards=b.part('Gallery_Guards','access',detail=1)
    flanges=b.part('Deck_Edges','access',detail=0)
    for i in range(4):
        c,u,n,h=wall(i)
        a=h-1.15
        centre=c-n*1.19
        loc=lambda x,y,z:centre+u*x+n*y+Z*z
        for k in range(N_BAYS+1):
            z=BASE+.35+k*PITCH
            for q in (-.59,.59):
                length=a+q*.93
                structure.member(loc(-length,q,z-.255),loc(length,q,z-.255),.18,.31,'beam',2,.013)
                flanges.member(loc(-length,q,z-.409),loc(length,q,z-.409),.255,.048,'steel',0)
            for x in (-3.73,-1.7,0,1.7,3.73):
                structure.member(loc(x,-.635,z-.20),loc(x,.98,z-.20),.11,.22,'dark',1)
                if k and abs(x)>2.5:
                    # Reach the actual V below the gallery, even in the inverted top bay.
                    za=1.96 if k<N_BAYS else 4.08
                    structure.member(loc(x,-.58,z-.385),loc(x,1.19,z-za),.118,.134,'beam',1)
                    wallpart(flanges,loc(x,1.04,z-za),u,(.35,.16,.33),'steel',0,.012)
            if i==2 and k in (20,16):
                end=-1.18
                stanchions(guards,loc(-a+.6,.58,z),loc(end,.58,z),space=1.93,mat='steel')
                stanchions(guards,loc(-end,.58,z),loc(a-.6,.58,z),space=1.93,mat='steel')
            else: stanchions(guards,loc(-a+.65,.58,z),loc(a-.65,.58,z),space=1.91,mat='steel')
            if i==2:
                stanchions(guards,loc(-a+.68,-.58,z),loc(0.,-.58,z),space=1.55,mat='steel')
            elif i==3:
                stanchions(guards,loc(-a+1.80,-.58,z),loc(a-.68,-.58,z),space=1.55,mat='steel')
            else:stanchions(guards,loc(-a+.68,-.58,z),loc(a-.68,-.58,z),space=1.9,mat='steel')
            for g in (-1,1):
                # Slightly undercut at the mitred corners.
                wallpart(grids,loc(0,g*.325,z-.062),u,(2*(a+.33*g),.636,.12),'grate',2)
                flanges.member(loc(-a+.7,g*.62,z+.096),loc(a-.7,g*.62,z+.096),.036,.177,'dark',0)
    for i in (20,16):
        c,u,n,h=wall(2)
        z=BASE+.35+i*PITCH
        pos=lambda x,y,z:c+u*x+n*y+Z*z
        side=b.part(f'Outrigger_{i:02}','access',role='Cantilever maintenance gallery',source='December 21 catch side profile. Platform depth and support details estimated.')
        for j in (-1,1):
            side.member(pos(j*1.42,-.72,z-.26),pos(j*1.42,3.86,z-.26),.20,.38,'beam',2,.01)
            side.member(pos(j*1.42,.06,z-2.92),pos(j*1.42,3.46,z-.42),.205,.22,'dark',2,.013)
            side.member(pos(j*1.42,.06,z-4.68),pos(j*1.42,.06,z-.05),.215,.235,'beam',2,.013)
            for bzh in (-4.56,-2.92,-1.40):
                wallpart(side,pos(j*1.42,.205,z+bzh),u,(.37,.11,.48),'steel',1,.017)
                for xoff in (-.105,.105):
                    side.bolt(pos(j*1.42+xoff,.26,z+bzh),n,.044)
            side.member(pos(j*1.42,.08,z-1.4),pos(j*1.42,1.9,z-.4),.12,.13,'beam',1)
            stanchions(side,pos(j*1.42,-.5,z),pos(j*1.42,3.87,z),space=1.25,mat='alloy',d=1)
            wallpart(side,pos(0,1.65+j*1.1,z-.076),u,(2.82,2.175,.143),'grate',2)
            for m in range(4):
                for h in (-.22,.22):side.bolt(pos(j*1.575,.08+.16*m,z-.235)+n*h,u*j,.038)
        side.member(pos(-1.52,3.83,z-.28),pos(1.52,3.83,z-.28),.125,.36,'beam',2)
        stanchions(side,pos(-1.42,3.87,z),pos(1.42,3.87,z),space=1.12,roundbar=True)
        side.member(pos(-1.35,3.93,z-.226),pos(1.35,3.93,z-.226),.027,.114,'caution',0)
def stairwell(b):
    steps=b.part('Switchback_Treads','access',detail=1,role='Two runs of 17 treads at each level')
    nosing=b.part('AntiSlip_Nosing','access',detail=0)
    frame=b.part('Stair_Stringers','access',role='Pair of sloped structural stringers per flight')
    rails=b.part('Stair_Handrails','access',detail=1)
    bases=b.part('Landing_Pairs','access',role='Interleaved full and half landings')
    # Interior service stair is an estimate. Riser count chosen for scale and a walkable angle.
    for x in (-3.48,3.48):
        for y in (.08,2.48):
            frame.member((x,y,BASE),(x,y,CROWN+.40),.13,.13,'beam',1,.012)
    for k in range(N_BAYS):
        for lane in (0,1):
            sign=1 if lane==0 else -1
            z0=BASE+.35+PITCH*(k+lane*.5);yc=.62+1.23*lane
            a=V((-2.21*sign,yc,z0));q=V((2.21*sign,yc,z0+PITCH*.5))
            for d in (-1,1):
                p=a+Y*d*.503-Z*.154;v=q+Y*d*.503-Z*.154
                frame.member(p,v,.081,.183,'beam',2,.01)
                for point in (p,v):
                    nose=point+Y*d*.066
                    frame.box(nose,(.36,.077,.215),'steel',0,.011)
                    for j in (-1,1):nosing.bolt(nose+Y*d*.039+X*.114*j,Y*d,.026)
                if (lane==0 and d==-1) or (lane==1 and d==1):
                    stanchions(rails,a+Y*d*.56,q+Y*d*.56,space=1.5,mat='steel')
                    for f in (0,1):
                        v1=line(a,q,f)+Y*d*.56+Z*1.055
                        rails.member(v1,v1+X*(.24*sign*(2*f-1)),.04,.05,'safety',0)
                else: stanchions(rails,a+Y*d*.526,q+Y*d*.526,space=2.,mat='beam',toe=False,d=0)
            for step in range(17):
                center=line(a,q,(step+.5)/17)
                center.z+=PITCH*.25/17-.034
                steps.box(center,(.25,1.03,.068),'grate',1)
                nose=center-X*.114*sign
                nosing.box(nose+Z*.034,(.028,1.02,.009),'safety' if step in (0,16) else 'alloy',0)
                nosing.box(nose-Z*.045,(.012,1.02,.045),'beam',0)
            center=V((-2.92*sign,1.24,z0))
            bases.box(center-Z*.063,(1.405,2.56,.127),'grate',2)
            for d in (-1,1):
                p=center+Y*d*1.23
                bases.member(p-X*.76-Z*.192,p+X*.76-Z*.192,.116,.21,'beam',1)
                stanchions(rails,p-X*.64,p+X*.64,space=1.6,mat='steel')
            edge=center-X*.678*sign
            if lane:stanchions(rails,edge-Y*1.23,edge+Y*1.23,mat='steel')
            if lane==0:
                q=V((-5.64,.65,z0-.061))
                bases.box(V((-4.63,1.03,z0-.061)),(2.,1.31,.123),'grate',1)
                stanchions(rails,(-3.64,.37,z0),(-5.52,.37,z0),mat='beam')
                stanchions(rails,(-3.64,1.67,z0),(-4.8,1.67,z0),mat='beam')
            for dz in (.136,.216):
                bases.member(center-X*.646*sign+Z*(-dz)-Y*1.23,center-X*.646*sign+Z*(-dz)+Y*1.23,.12,.10,'dark',1)
    bases.box((-2.92,1.24,CROWN+.287),(1.41,2.56,.126),'grate',2)
def ladders(b):
    rails=b.part('Ladder_Stringers','access',detail=1)
    rungs=b.part('Ladder_Rungs','access',detail=0)
    cages=b.part('Ladder_Cages','access',detail=0)
    # Intermediate platforms break the long climb into individual runs.
    for k in range(N_BAYS+1):
        z=BASE+.35+k*PITCH
        x=1.80 if k%2 else 2.84
        y=-2.82
        height=PITCH if k<N_BAYS else ROOF-z
        for sign in (-1,1):
            a=V((x+sign*.279,y,z))
            rails.member(a,a+Z*(height+1.02),.048,.07,'steel',1,.006)
            for dx in (.42,height*.51,height-.32):
                q=a+Z*dx
                cages.member(q,q-Y*.32,.05,.04,'beam',0)
            if k in (0,N_BAYS):rails.member(a+Z*(height+.14),a+Z*(height+1.04),.055,.085,'safety',0)
        count=round(height/.286)
        for j in range(count):
            p=V((x,y,z+height*(j+1)/count))
            rungs.rod(p-X*.272,p+X*.272,.019,'alloy',0,6)
        for j in range(4):
            path=[V((x+.405*cos(a*pi/9),y+.122+.579*sin(a*pi/9),z+height-3.26+j*1.02))for a in range(10)]
            for l in range(9):cages.member(path[l],path[l+1],.023,.056,'steel',0)
        for j in (0,2,4,6,8):
            a=V((x+.405*cos(j*pi/8),y+.122+.579*sin(j*pi/8),z+height-3.26))
            cages.member(a,a+Z*3.08,.026,.026,'steel',0)
        rails.box((2.19,-3.17,z-.085),(2.33,.56,.15),'grate',1)
        rails.box((3.54,-2.57,z-.085),(.525,1.35,.15),'grate',1)
        rails.member((2.20,-3.21,z-.174),(2.20,-3.21,z+height-.16),.105,.11,'beam',1)
def shaft(b):
    g=b.part('Service_Well','access',role='Rear service riser enclosure • sectional estimate')
    trim=b.part('Well_Cladding','access',detail=1)
    for x in (-.91,.91):
        for y in (3.51,5.26):
            g.member((x,y,BASE),(x,y,CROWN),.137,.137,'beam',2,.017)
    for k in range(N_BAYS):
        z=BASE+.35+k*PITCH
        for x in (-.89,.89):
            trim.box((x,4.38,z+PITCH*.5),(.066,1.72,PITCH-.035),'corr',1)
            trim.box((x,4.38,z+PITCH-.11),(.15,1.84,.16),'dark',1)
        g.box((0,5.26,z+PITCH*.5),(1.79,.12,PITCH-.029),'dark',2)
        trim.box((0,3.51,z+PITCH*.5),(1.79,.095,PITCH-.03),'beam',1)
        trim.box((0,3.44,z+1.22),(1.39,.096,2.44),'steel',0)
        trim.box((0,3.37,z+1.22),(.02,.02,2.44),'seal',0)
        trim.box((.773,3.35,z+1.33),(.128,.10,.28),'hatch',0)
        trim.box((-1.81,3.01,z-.07),(3.66,1.01,.14),'grate',1)
        stanchions(trim,(-3.61,3.50,z),(-.955,3.50,z),mat='steel',d=0)
def build():
    b=Book(3)
    galleries(b);stairwell(b);ladders(b);shaft(b)
    b.commit()
