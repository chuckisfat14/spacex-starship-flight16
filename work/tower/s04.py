"""A travelling truss assembly separate from all fixed guide structures."""
from geom import *
TOP=130.38;BOTTOM=112.61
TRAVEL_Z=129.65;HEAD_Z=142.40;WINCH_Y=-11.96;RADIUS=1.09
def make_carriage(b):
    g=b.part('Carriage_Wrap','car','Car',role='C-frame engaging three exterior skate tracks')
    outer=b.part('Carriage_Chords','car','Car')
    gus=b.part('Carriage_Nodes','car','Car',detail=1)
    apron=b.part('Carriage_Steps','car','Car',detail=1)
    brk=b.part('Carriage_Skirts','car','Car',detail=1)
    bolts=b.part('Carriage_Pins','mech','Car',detail=0)
    for sign in (-1,1):
        side='L' if sign==-1 else 'R'
        u=normal((sign,1,0));n=normal((sign,-1,0))
        a=V((0,-10.53,0));end=V((sign*10.53,0,0));ln=(end-a).length
        pos=lambda d,r,z:a+u*d+n*r+Z*z
        for z in (TOP,BOTTOM):
            for off in (0,1.88):
                for dz in (-.89,.78):
                    g.member(pos(.01,off,z+dz),pos(ln,off,z+dz),.46,.48,'char',2,.057)
                for i in range(7):
                    g.member(pos(i*ln/6,off,z-.89),pos(i*ln/6,off,z+.78),.21,.242,'char',1,.022)
                    if i<6:
                        flip=1 if i%2 else -1
                        g.member(pos(i*ln/6,off,z-.8*flip),pos((i+1)*ln/6,off,z+.793*flip),.21,.234,'dark',1,.022)
                    p=pos(i*ln/6,off,z)
                    if off!=0:
                        for h in (-.83,.77):
                            wallpart(gus,p+n*.267+Z*h,u,(.51,.089,.48),'dark',1,.022)
                            for x in (-.153,.153):
                                for y in (-.13,.13):bolts.bolt(p+n*.32+Z*(h+y)+u*x,n,.043)
            for i in range(7):
                d=i*ln/6
                for t in (-.86,.84):g.member(pos(d,-.10,z+t),pos(d,1.96,z+t),.205,.21,'char',2,.02)
            g.member(pos(ln,0,z),pos(ln,2,z),.52,1.9,'char',1,.037)
            # The narrow service deck runs on the outside of the traveling yoke.
            if z==TOP:
                for j in range(6):
                    wallpart(apron,pos((j+.5)*ln/6,.95,z+1.093),u,(ln/6-.03,1.924,.14),'grate',1)
                stanchions(apron,pos(.7,1.83,z+1.16),pos(ln-.3,1.83,z+1.16),space=1.4,mat='dark')
                stanchions(apron,pos(ln-.26,1.8,z+1.16),pos(ln-.26,.03,z+1.16),space=1.4,mat='beam')
            if z==BOTTOM:
                for j in range(6):
                    wallpart(brk,pos((j+.50)*ln/6,2.08,z-.09),u,(ln/6-.06,.112,1.47),'dark',1,.031)
                brk.member(pos(0,2.18,z-.76),pos(ln,2.18,z-.76),.08,.13,'char',1)
        # Two long diagonals with an open centre, a deep hinge apron and angled stays.
        for d in (.2,ln-.27):
            outer.member(pos(d,.34,BOTTOM),pos(d,.34,TOP),.601,.64,'char',2,.064,ux=u)
            outer.member(pos(d,1.52,BOTTOM),pos(d,1.52,TOP),.52,.57,'char',1,.055,ux=u)
            for j in range(7):
                zz=BOTTOM+(TOP-BOTTOM)*j/6
                outer.member(pos(d,.03,zz),pos(d,1.75,zz),.21,.26,'char',1,.015)
                if j<6:
                    outer.member(pos(d,.22 if j%2 else 1.54,zz),pos(d,1.54 if j%2 else .22,zz+(TOP-BOTTOM)/6),.158,.182,'char',1,.012)
        outer.member(pos(.5,.84,BOTTOM),pos(ln-.24,.84,TOP-.73),.58,.66,'char',2,.044)
        outer.member(pos(.5,1.47,BOTTOM),pos(ln-.24,1.47,TOP-.73),.26,.29,'char',1,.021)
        outer.member(pos(.21,1.1,TOP-.55),pos(ln*.51,1.1,(TOP+BOTTOM)/2),.43,.47,'char',2,.044)
        # Pivot foundations remain on the carriage when the upright journals turn.
        for z,span in ((BOTTOM,.99),(TOP,.90)):
            pin=V((sign*PIVOT_X,PIVOT_Y,z))
            for down in (-.5,.48):
                k=pin+Z*down
                outer.member(k,pos(1.37,1.29,z+down),.42,.41,'char',2,.051)
                outer.member(k,pos(ln*.53,1.17,z+down),.42,.41,'char',2,.05)
                outer.member(k,pos(ln*.84,1.81,z+down),.28,.38,'char',1,.024)
            gus.box(pin+Y*.75,(2.11,1.65,1.62),'char',2,.15)
            gus.box(pin,(2.02,1.75,.47),'dark',1,.10)
            for side2 in (-1,1):
                gus.box(pin+X*side2*.79+Y*.067,(.24,1.75,1.65),'char',1,.03)
                for h in (-.59,-.23,.23,.59):
                    bolts.bolt(pin+X*side2*.79-Y*.824+Z*h,-Y,.059,0,True)
        # Electrical drive reaction pads. Slewing ram and sliding rod are built with each arm.
        anchor=V((sign*10.56,-3.37,123.3))
        for d in (-1,1):
            p=anchor+Z*.49*d
            outer.member(p,pos(ln-.38,1.7,123.6+d*2.98),.35,.37,'char',1,.022)
            outer.member(p,pos(ln-.26,.6,123.6+d*2.98),.34,.34,'char',1,.018)
            outer.box(p,(1.27,1.20,.19),'char',1,.11)
        gus.disk(anchor,Z,.235,1.39,'alloy',1,18)
        for t in (-1,1):gus.disk(anchor+Z*.62*t,Z,.369,.145,'dark',1,18)
    for z in (TOP,BOTTOM):
        g.member((-PIVOT_X,PIVOT_Y+.17,z),(PIVOT_X,PIVOT_Y+.17,z),.73,.90,'char',2,.072)
        g.member((-1.98,-11.80,z),(.0,-11.80,z),.52,1.36,'dark',1,.06)
        g.member((.0,-11.80,z),(1.98,-11.80,z),.52,1.36,'dark',1,.06)
def skate_bogies(b):
    for idx in (0,1,3):
        x,y=FACEPTS[idx];n=normal((x,y,0));u=perp(n)
        tag=('Nose','East','','West')[idx]
        m=b.part(tag+'_Trucks','car','Car',role='Guide interface, estimated roller housing layout')
        ring=b.part(tag+'_RollingStock','mech','Car',detail=1)
        pins=b.part(tag+'_Bearings','mech','Car',detail=0)
        for z in (TOP-.45,BOTTOM+.45):
            loc=lambda du,dn,dz:V((x,y,z))+u*du+n*dn+Z*dz
            wallpart(m,loc(0,2.182,0),u,(2.27,.98,3.69),'char',2,.095)
            for side in (-1,1):
                wallpart(m,loc(side*.778,1.73,0),u,(.24,1.23,3.63),'dark',1,.064)
                wallpart(m,loc(side*.98,1.92,0),u,(.173,1.70,3.20),'char',1,.042)
                for dz in (-1.16,0,1.16):
                    p=loc(side*.375,1.565,dz)
                    ring.disk(p,u,.342,.46,'seal',1,20)
                    for k in (-1,1):
                        ring.disk(p+u*.214*k,u,.375,.037,'alloy',1,18)
                    ring.disk(loc(side*.99,1.565,dz),u,.326,.21,'beam',1,16)
                    ring.shell(loc(side*1.117,1.565,dz),u,.279,.175,.12,'alloy',0,16)
                    ring.disk(loc(side*1.13,1.565,dz),u,.168,.13,'char',0,12)
                    for i in range(6):
                        phi=2*pi*i/6
                        pins.bolt(loc(side*1.184,1.565+.228*cos(phi),dz+.228*sin(phi)),side*u,.028)
                    pins.bolt(loc(side*1.189,1.565,dz),side*u,.085)
                for dz in (-1.65,1.65):
                    wallpart(m,loc(side*.735,1.37,dz),u,(.26,.88,.27),'alloy',1,.05)
def wheels(b):
    for fixed in (False,True):
        owner='Static' if fixed else 'Car'
        root='Crown' if fixed else 'Moving'
        col='mech' if fixed else 'car'
        z=HEAD_Z if fixed else TRAVEL_Z
        o=V((0,WINCH_Y,z));g=b.part(root+'_SixSheave','mech',owner,role='Six-groove hoist block. Paths and spokes are visual estimates.')
        ax=b.part(root+'_Clevis',col,owner)
        fix=b.part(root+'_Axles','mech',owner,detail=0)
        ax.disk(o,X,.26,3.88,'dark',2,16)
        for sign in (-1,1):
            h=o+X*sign*1.59
            ax.profile(h,X,Y,[(-1.34,-.99),(-.83,-1.39),(.68,-1.39),(1.92,-.59),(1.92,.91),(.66,1.32),(-.84,1.32),(-1.34,.89)],.24,'char',2)
            ax.disk(h+X*.157*sign,X,.56,.201,'dark',1,20)
            ax.disk(h+X*.273*sign,X,.418,.094,'alloy',1,20)
            ax.disk(h+X*.339*sign,X,.249,.124,'beam',0,12)
            for i in range(10):
                phi=2*pi*i/10
                fix.bolt(h+X*sign*.33+Y*.353*sin(phi)+Z*.353*cos(phi),X*sign,.035)
            if fixed:
                for off in (-1.01,1.01):
                    end=V((sign*1.43,-7.86,z+off*1.6))
                    ax.member(h+Z*off,end,.58,.55,'steel',2,.045)
                ax.member(h-Y*1.01-Z*.84,V((sign*.27,-8.91,z-4.52)),.365,.399,'beam',1,.022)
            else:
                ax.member(h+Y*.21-Z*.75,V((sign*3.37,PIVOT_Y,TOP-.92)),.41,.49,'char',1,.03)
                ax.member(h-Y*.54-Z*1.11,V((sign*.91,-11.4,TOP-4.69)),.40,.46,'char',1,.03)
        for i in range(6):
            x=(i-2.5)*.421
            p=o+X*x
            g.disk(p,X,.451,.375,'dark',1,20)
            g.shell(p,X,RADIUS-.035,RADIUS-.23,.25,'beam',2,28)
            for s in (-1,1):
                g.shell(p+X*.126*s,X,RADIUS+.06,RADIUS-.179,.061,'char',1,28)
            for j in range(7):
                angle=j*2*pi/7
                g.member(p,p+(Y*sin(angle)+Z*cos(angle))*(RADIUS-.133),.143,.155,'dark',1)
            # Exposed semicircle of each pass around the sheave.
            chain=[p+Y*RADIUS*cos(t*pi/24)+Z*RADIUS*sin(t*pi/24)*(1 if fixed else -1) for t in range(25)]
            g.hose(chain,.043,'wire',1,8)
    lines=b.part('Hoist_Runs','pipe','Hoist',origin=(0,WINCH_Y,HEAD_Z),role='Length changes with traveling block. Six visible falls on each side.')
    for i in range(6):
        for sign in (-1,1):
            q=V(((i-2.5)*.421,WINCH_Y+sign*RADIUS,TRAVEL_Z))
            lines.rod(q,q+Z*(HEAD_Z-TRAVEL_Z),.043,'wire',2,10)
def build():
    car=direct_empty('MZ_Carriage',(0,0,RAIL),'car','Static','CUBE',1.15,'Move in Z. Both independent arm journals and the lower hoist block are children.')
    car.lock_location=(True,True,False);car.lock_rotation=(True,True,True);car.lock_scale=(True,True,True)
    direct_empty('MZ_Rocket_Captured',(0,SHIP_Y,SEAT_Z),'ref','Car','ARROWS',1.44,'Ship local base at this carriage elevation • +Z up')
    direct_empty('MZ_B23_Captured',(0,SHIP_Y,RAIL-64.70),'ref','Car','ARROWS',1.04,'B23 skirt root reference while the carriage travels')
    direct_empty('MZ_B23_High',(0,SHIP_Y,64.30),'ref','Static','ARROWS',1.06,'Booster catch at rail station Z 129 m')
    direct_empty('MZ_Hoist_Lines',(0,WINCH_Y,HEAD_Z),'mech','Static','PLAIN_AXES',.53,'Upper fixed endpoint of moving suspension ropes')
    b=Book(4);make_carriage(b);skate_bogies(b);wheels(b);b.commit()
