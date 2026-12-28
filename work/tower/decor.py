"""Secondary surface hardware. Source tags describe where dimensions are visual estimates."""
from geom import *
from s04 import WINCH_Y,HEAD_Z,TRAVEL_Z
EST='Service-equipment appearance estimated from photographed surface features. Internal routing not surveyed.'
def cabinet(g,p,u,n,w=.76,h=1.48,deep=.405,detail=1):
    u=normal(u);n=normal(n);p=V(p)
    loc=lambda x,y,z:p+u*x+n*y+Z*z
    wallpart(g,p,u,(w,deep,h),'steel',detail,.029)
    wallpart(g,loc(0,0,h*.506),u,(w+.077,deep+.095,.056),'alloy',detail,.018)
    wallpart(g,loc(0,deep*.5+.022,.018),u,(w-.03,.044,h-.105),'beam',0,.012)
    wallpart(g,loc(0,deep*.5+.053,.010),u,(w-.065,.032,h-.145),'hatch',0,.006)
    wallpart(g,loc(0,deep*.5+.075,-h*.3),u,(w*.63,.022,h*.233),'vent',0)
    wallpart(g,loc(w*.328,deep*.5+.102,0),u,(.034,.071,.216),'dark',0,.011)
    for sign in (-1,1):
        wallpart(g,loc(-w*.457,deep*.48,h*.345*sign),u,(.073,.084,.121),'alloy',0,.009)
        q=loc(w*sign*.21,0,-h*.5)
        g.disk(q,Z,.045,.107,'brass',0,8)
    for k in (0,1):
        g.disk(loc(.146-.085*k,deep*.5+.083,h*.339),n,.024,.036,'lamp' if k else 'brick',0,8)
    for x in (-.156,.132):
        g.hose([loc(x,.025,-h*.48),loc(x,.025,-h*.58),loc(x,-.04,-h*.65),loc(x,-deep*.302,-h*.68),loc(x,-deep*.82,-h*.68)],.019,'seal',0,7)
def light(g,p,u,n,kw=1.):
    # Rectangular floodlight and independently bracketed glass.
    u=normal(u);n=normal(n);p=V(p)
    loc=lambda a,b,z:p+(u*a+n*b+Z*z)*kw
    g.member(loc(0,-.30,-.36),loc(0,0,-.36),.115*kw,.119*kw,'steel',1,.019)
    g.member(loc(-.43,0,-.36),loc(.43,0,-.36),.066*kw,.077*kw,'dark',1)
    for side in (-1,1):
        g.member(loc(.395*side,0,-.36),loc(.395*side,0,.066),.065*kw,.065*kw,'dark',1)
        g.disk(loc(.408*side,0,0),u,.074*kw,.058*kw,'alloy',0,10)
    tilted=normal(n-Z*.545);txt=normal(Z+n*.545)
    g.fitted(p,u,txt,(.736*kw,.27*kw,.482*kw),'char',1,.034*kw)
    g.fitted(p+tilted*(.14*kw),u,txt,(.686*kw,.08*kw,.416*kw),'alloy',1,.023*kw)
    g.fitted(p+tilted*(.181*kw),u,txt,(.617*kw,.03*kw,.343*kw),'lamp',1,.017*kw)
    for j in (-1,1):
        g.member(p+tilted*(kw*.201)+u*(kw*j*.108)+txt*(kw*.169),p+tilted*(kw*.201)+u*(kw*j*.108)-txt*(kw*.169),.009,.012,'beam',0)
    for j in range(5):
        q=p-tilted*(kw*.148)+u*(kw*(j-2)*.124)
        g.member(q+kw*.144*txt,q-kw*.144*txt,.024,.049,'dark',0)
def camera_pod(g,p,u,n):
    p=V(p);u=normal(u);n=normal(n);q=p+Z*.194
    g.member(p-n*.366,p,.097,.094,'dark',1,.017)
    g.disk(p+Z*.058,Z,.122,.116,'beam',1,12)
    g.shell(p+Z*.126,Z,.103,.07,.052,'alloy',0,12)
    g.rod(p+Z*.115,q,.079,'char',1,12)
    g.member(q-n*.115,q+n*.311,.184,.202,'white',1,.023)
    g.member(q+Z*.112-n*.127,q+Z*.112+n*.374,.207,.023,'alloy',0)
    g.disk(q+n*.32,n,.088,.052,'char',1,12)
    g.disk(q+n*.351,n,.063,.025,'lens',0,12)
    g.hose([q-n*.11,p-.21*n+.16*Z,p-.268*n-.174*Z,p-.421*n-.209*Z],.018,'seal',0,8)
def trunk_lines(b):
    # The pipes sit behind the open rear risers, along the inside of the frame.
    g=b.part('Main_Service_Risers','pipe',role='Paired vertical service lines',source=EST)
    det=b.part('Riser_Clamps','mech',detail=1,source=EST)
    couplers=b.part('Riser_Flanges','pipe',detail=0,source=EST)
    for k,(x,y,r,topz,m) in enumerate([(-2.15,3.99,.284,72.46,'alloy'),(-2.77,3.63,.261,71.69,'white'),
        (2.48,3.79,.195,140.35,'alloy'),(2.94,3.42,.183,139.79,'seal'),(1.97,4.27,.125,140.86,'steel')]):
        g.rod((x,y,4.7),(x,y,topz-.44),r,m,2 if k<3 else 1,16)
        for j in range(1,N_BAYS+1):
            p=V((x,y,BASE+.35+PITCH*(j-1)))
            if p.z>=topz-.67:break
            det.disk(p+Z*.27,Z,r+.057,.132,'dark',1,14)
            if j%2:
                couplers.flange(p+Z*1.17,Z,r,'alloy',0,6)
            n=normal((1 if x>=0 else -1,1,0))
            det.member(p+Z*.271,p+n*.73+Z*.271,.113,.138,'beam',1,.012)
            wallpart(det,p+n*.59+Z*.22,perp(n),(.312,.196,.27),'dark',0,.016)
        if k<2:
            path=[(x,y,topz-.446),(x-.163,y,topz-.144),(x-.447,y,topz),(-4.76,y,topz),(-7.97,y,topz),(-10.41,y,topz),(-11.02,y-.22,topz),(-11.49,y-.51,topz),(-11.81,y-.71,topz+.35),(-11.87,y-.74,73.57)]
            g.hose(path,r,m,2,16)
            for d in (-6.77,-8.84,-10.37):
                couplers.flange((d,y,topz),X,r,'steel',0,6)
                det.member((d,y,topz-.22),(d,y,73.65),.119,.118,'beam',1,.013)
        else:
            g.hose([(x,y,topz-.443),(x,y-.11,topz-.132),(x,y-.365,topz),(x,1.54,topz)],r,m,1,12)
    # Exterior ladder-type cable tray with fastening saddles spans two column faces.
    for side in (1,2):
        c,u,n,h=wall(side)
        off=3.96 if side==1 else -3.96
        pos=lambda dx,dn,z:c+u*(dx+off)+n*dn+Z*z
        tray=b.part(f'Vertical_Containment_{side}','pipe',detail=1,role='Utility ladder and conduit bundle',source=EST)
        bundle=b.part(f'Cable_Bundle_{side}','pipe',detail=1,source=EST)
        clasp=b.part(f'Cable_Tray_Clips_{side}','pipe',detail=0,source=EST)
        for sign in (-1,1):
            tray.member(pos(sign*.374,.483,10),pos(sign*.374,.483,CROWN),.068,.196,'dark',1,.01,u)
        for j in range(6):
            x=(j-2.5)*.107
            bundle.rod(pos(x,.596,10),pos(x,.596,CROWN),.039 if j else .047,'wire' if j<4 else 'alloy',1 if j in (1,4) else 0,8)
        for i in range(N_BAYS):
            z=BASE+i*PITCH
            tray.member(pos(0,.11,z),pos(0,.623,z),.096,.143,'steel',1,.012)
            for j in range(5):
                h0=z+.21+PITCH*j/5
                wallpart(clasp,pos(0,.466,h0),u,(.746,.085,.062),'beam',0)
            for k in range(2):
                h0=z+.74+PITCH*.5*k
                wallpart(clasp,pos(0,.639,h0),u,(.772,.044,.083),'beam',0)
                for sign in (-1,1):clasp.bolt(pos(sign*.337,.673,h0),n,.026)
def electrical(b):
    doors=b.part('Gallery_Electrical_Panels','power',detail=1,source=EST)
    housings=b.part('Portal_Switchgear','power',detail=1,source=EST)
    flood=b.part('Gallery_Floodlights','power',detail=1,role='Blue-white inspection floodlight banks',source=EST)
    line=b.part('Gallery_Distribution','pipe',detail=1,source=EST)
    for f in (1,2):
        c,u,n,h=wall(f)
        loc=lambda x,y,z:c+u*x+n*y+Z*z
        k=1 if f==1 else -1
        for i in range(1,N_BAYS,2):
            z=BASE+PITCH*i
            p=loc(k*3.04,.44,z+1.54)
            cabinet(doors,p,u,n,w=.629,h=1.16,deep=.314)
            for dy in (-.317,.41):
                line.member(loc(k*3.057,.158,z+1.54+dy),loc(k*3.057,.42,z+1.54+dy),.121,.119,'beam',0)
            line.member(loc(k*3.06,.29,z+.11),loc(k*3.06,.29,z+2.05),.084,.128,'beam',1)
            line.hose([loc(k*3.04,.53,z+.97),loc(k*3.05,.55,z+.757),loc(k*3.23,.57,z+.642),loc(k*3.92,.553,z+.642)],.042,'wire',0)
            if not (i%4==1 or i==21):continue
            for j in (-1,1):
                a=loc(j*2.10,.684,z+.38)
                light(flood,a,u,n,.73)
                line.hose([a-.213*Z,a-.31*Z-n*.29,a-.42*Z-n*.415,loc(k*3.03,.24,z-.14)],.029,'seal',0)
        for j in (-1,1):
            light(flood,loc(j*3.19,4.139,10.31),u,n,.93)
            camera_pod(flood,loc(j*4.49,4.12,9.77),u,n)
        for i in range(2):
            cabinet(housings,loc(-.14+.34*i,3.879,2.29),u,n,w=.285,h=.68,deep=.314)
        wallpart(housings,loc(0,3.717,1.53),u,(.90,.096,.112),'caution',0)
        for j in (-1,1):
            for step in range(4):
                # Short approach stairs up to the rear equipment bay.
                wallpart(housings,loc(j*2.39,3.57+.289*step,.965-.222*step),u,(1.84,.321,.17),'grate',1)
            for l in (-1,1):
                x=j*2.39+l*.851
                p=loc(x,3.49,.88);q=loc(x,4.55,.18)
                housings.member(p,q,.118,.183,'beam',1)
                stanchions(housings,p+Z*.17,q+Z*.16,h=.96,space=1.2,mat='safety',d=0,roundbar=True)
            wallpart(housings,loc(j*2.39,3.512,1.175),u,(1.73,.088,.04),'safety',0)
    # Main front-facing ledges receive paired banks, kept below the moving channel.
    for f in (0,3):
        c,u,n,h=wall(f)
        for x in (-3.99,3.99):
            a=c+u*x+n*.91+Z*(BASE+12*PITCH+.36)
            light(flood,a,u,n,.88)
            line.member(a-Z*.43,a-Z*.43-n*.60,.133,.154,'dark',1,.012)
            camera_pod(flood,a+u*.68-Z*.31,u,n)
def crown_work(b):
    plates=b.part('Roof_Splice_Details','mech',detail=1,source=EST)
    cabs=b.part('Crown_Equipment','power',detail=1,source=EST)
    lamps=b.part('Top_Flood_Units','power',detail=1,source=EST)
    conduct=b.part('Crown_Wiring','pipe',detail=1,source=EST)
    for i in range(4):
        c,u,n,h=wall(i)
        loc=lambda x,y,z:c+u*x+n*y+Z*z
        for j in (-1,1):
            q=loc(j*(h-1.23),.935,ROOF-.18)
            light(lamps,q,u,n,1.)
            plates.member(q-Z*.427,q-Z*.41-n*.487,.17,.17,'dark',1,.022)
            camera_pod(lamps,q-u*j*.724-Z*.512,u,n)
            for t in (.71,2.44):
                p=loc(j*(h-1.12),.795,CROWN+t)
                wallpart(plates,p,u,(.861,.087,.467),'steel',1,.03)
                for x in (-.29,0,.29):
                    for z in (-.122,.122):plates.bolt(p+u*x+n*.044+Z*z,n,.039)
            p=loc(j*4.28,-.26,ROOF+.122)
            plates.box(p,(.218,.178,.216),'alloy',0,.019)
            lamps.disk(p+Z*.175,Z,.076,.143,'brick',0,12)
            lamps.disk(p+Z*.257,Z,.084,.037,'char',0,12)
        p=loc(.0,-.37,ROOF+.043)
        conduct.member(p-u*4.91,p+u*4.91,.094,.073,'beam',0)
        if i in (1,2):
            for off in (-2.19,2.19):
                p=loc(off,-1.32,ROOF+.421)
                cabinet(cabs,p,u,-n,w=.918,h=.77,deep=.593)
                conduct.hose([p-Z*.198,p-n*.401-Z*.332,p-n*.78-Z*.349,p-n*.90-Z*.371-u*.521],.041,'seal',0)
    for i in range(-4,5):
        a=normal((1,1,0));v=perp(a)
        q=a*i*1.23+Z*(ROOF+.013)
        plates.member(q-v*5.98,q+v*5.98,.047,.022,'beam',0)
    # Roof access hatch with two inset panel handles.
    a=normal((1,-1,0));q=V((2.,-2.74,ROOF+.091))
    wallpart(plates,q,a,(2.12,1.53,.143),'dark',1,.048)
    wallpart(plates,q+Z*.086,a,(1.981,1.397,.061),'grate',1,.032)
    for s in (-1,1):
        c=q+a*.58*s
        plates.member(c+Z*.122-perp(a)*.346,c+Z*.122+perp(a)*.346,.044,.04,'alloy',0)
def capture_details(b):
    for sign,side in ((-1,'L'),(1,'R')):
        arm='Arm'+side;u=X*sign
        m=b.part(side+'_Troughs','pipe',arm,detail=1,role='Arm harness trays and strain relief',source=EST)
        lines=b.part(side+'_Arm_Wiring','pipe',arm,detail=1,source=EST)
        cab=b.part(side+'_Arm_Controls','power',arm,detail=1,source=EST)
        base=b.part(side+'_Car_Electrics','power','Car',detail=1,source=EST)
        leads=b.part(side+'_Car_Leads','pipe','Car',detail=1,source=EST)
        pulse=b.part(side+'_Driver_Enclosures','mech','Car',detail=1,source=EST)
        mbr=b.part(side+'_Drive_Guards','mech',arm,detail=1,source=EST)
        weld=b.part(side+'_Rib_Welds','mech',arm,detail=0,source=EST)
        # Arm wire bank follows the rotating frame. It terminates at a vertical slip ring.
        pos=lambda x,y,z:u*x+Y*y+Z*z
        for topz in (129.983,130.218):
            m.member(pos(6.383,-12.73,topz),pos(6.383,-37.26,topz),.392,.052,'dark',1)
        for i in range(4):
            x=6.27+i*.082
            lines.hose([pos(5.78,-11.45,128.68-.089*i),pos(5.99,-11.81,129.39-.038*i),pos(x,-12.39,129.916),
                     pos(x,-12.84,130.062),pos(x,-36.87,130.062),pos(x,-37.35,130.20),pos(x-.21,-37.48,130.39)],.038,'alloy' if i==3 else 'wire',0 if i<3 else 1,8)
        for i in range(17):
            y=-12.98-i*1.494
            m.box(pos(6.383,y,130.346),(.241,.094,.252),'char',1,.014)
            m.box(pos(6.57,y,130.091),(.063,.083,.303),'beam',0,.011)
            for z in (130.018,130.188):m.bolt(pos(6.61,y,z),u,.027)
            weld.member(pos(6.549,y,130.482),pos(6.549,y,130.92),.017,.031,'weld',0,.003)
        for y in (-15.69,-20.01,-29.01):
            cabinet(cab,pos(6.781,y,129.176),Y,u,w=.704,h=1.081,deep=.389)
            cab.member(pos(6.74,y,129.58),pos(6.73,y,130.47),.099,.118,'beam',1)
            for k in (-1,1):
                cab.member(pos(6.405,y,129.195+k*.39),pos(6.80,y,129.195+k*.39),.13,.105,'dark',1)
            lines.hose([pos(6.951,y+.087,129.65),pos(6.92,y+.212,129.96),pos(6.65,y+.51,130.068),pos(6.469,y+.568,130.08)],.039,'seal',0,8)
        for y in (-21.17,-37.05):
            light(cab,pos(6.987,y,130.93),Y,u,.73)
            camera_pod(cab,pos(7.01,y+.554,130.643),Y,u)
        # Pivot side protection, sealed motor cabinets and strain relief at the lower yoke.
        for z in (116.18,118.46,126.84):
            p=pos(6.417,-11.102,z)
            wallpart(mbr,p,Y,(.768,.218,1.04),'dark',1,.054)
            wallpart(mbr,p+u*.117,Y,(.62,.061,.786),'vent',0,.032)
            for sy in (-.283,.283):
                for sz in (-.42,.42):mbr.bolt(p+u*.143+Y*sy+Z*sz,u,.047)
        d=normal((sign,1,0));n=normal((sign,-1,0));start=V((0,-10.53,0))
        car=lambda x,y,z:start+d*x+n*y+Z*z
        for k in (2.91,10.53,11.709):
            p=car(k,2.28,112.72)
            cabinet(base,p,d,n,w=.957,h=1.257,deep=.55)
            leads.hose([p-Z*.55,p-Z*.83-n*.13,p-Z*.905-n*.42,p-Z*.908-n*.86],.052,'seal',0)
        for k in (2.99,6.65,10.68):
            light(base,car(k,2.162,131.47),d,n,.82)
        for i in range(5):
            dy=i*.093
            path=[car(.57,2.118,129.29-dy),car(1.86,2.315,129.382-dy),car(3.47,2.201,129.53-dy),
                 car(8.53,2.01,129.648-dy),car(11.35,2.16,129.583-dy),car(13.62,2.13,129.053-dy),
                 car(14.083,2.11,128.77-dy),car(14.38,2.08,128.22-dy),car(14.45,2.075,124.56-dy),
                 car(14.14,2.099,123.71-dy),pos(10.78,-3.081,123.89-dy)]
            leads.hose(path,.041,'alloy' if i<2 else 'wire',1 if i==0 else 0,8)
        for y in (1.56,4.56,7.56,10.56,13.56):
            wallpart(leads,car(y,2.215,129.31),d,(.11,.26,.89),'beam',0,.01)
        # Lower array visible on each side of the carriage.
        for k in range(4):
            p=car(4.33+.584*k,2.129,112.75)
            pulse.disk(p,Z,.218,1.59,'char',1,16)
            for h in (-.72,.72):
                pulse.disk(p+Z*h,Z,.24,.088,'beam',1,12)
                pulse.disk(p+Z*h*1.147,Z,.14,.078,'alloy',0,12)
            pulse.hose([p-.891*Z,p-1.02*Z,p-1.122*Z-n*.09,p-1.121*Z-n*.66],.067,'wire',0,8)
        for z in (112.187,113.4):
            pulse.member(car(4.02,2.349,z),car(6.38,2.349,z),.085,.114,'dark',1)
def sqd_details(b):
    from s07 import top,at
    g=b.part('SQD_Cabinets','power','SQD',detail=1,source=EST)
    tray=b.part('SQD_Utility_Rails','pipe','SQD',detail=1,source=EST)
    lo=b.part('SQD_Suspension','mech','SQD',detail=1,source=EST)
    for i in (1,3,5,7):
        d=normal(top(i+1)-top(i-1));n=-perp(d)
        p=top(i)+n*1.659-Z*.934
        cabinet(g,p,d,n,w=.816,h=1.098,deep=.517)
        lo.member(p-Z*.335-n*.331,p+Z*.813-n*.331,.097,.127,'dark',1)
        light(g,p+n*.257-Z*.862,d,n,.657)
    for k in range(3):
        p=[top(i,-1.619-k*.087,-.256) for i in range(1,9)]
        tray.hose(p,.039,'alloy' if k==0 else 'wire',0,8)
    for i in (7,8):
        a=top(i,-1.33,-.194)
        camera_pod(g,a-X*.294,Y,-X)
    base=b.part('SQD_Fixed_Feed','sqd','Static',detail=1,source=EST)
    for j in (-1,1):
        a=V((-9.831,2.82+j*.632,81.64))
        base.disk(a,Z,.258,1.21,'dark',1,16)
        base.disk(a+Z*.677,Z,.346,.246,'char',1,16)
        for i in range(7):base.disk(a+Z*(i*.116-.337),Z,.29,.066,'beam',0,16)
        base.box(a-Z*.602,(.814,.801,.161),'steel',1,.027)
        base.member(a-Z*.576,a-X*1.96-Z*.576,.423,.291,'dark',1,.028)
        base.hose([a+Z*.79,a+Z*.924,a+Z*.944+X*.37,a+X*1.1+Z*1.01,a+X*1.34+Z*.89,a+X*1.44-Z*.646],.062,'seal',0,8)
