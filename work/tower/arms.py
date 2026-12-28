"""Independent left/right flight 16 arm assemblies. One stage per handed build."""
from geom import *
from s04 import TOP,BOTTOM
DS=[.74,4.93,9.19,13.68,18.15,22.72,26.62]
LOWER=[114.43,118.17,121.91,125.41,125.84,126.06,126.33]
HI=130.69
TUBE_X=(5.195,6.375)
HINGE_HI=129.16
HINGE_LO=113.81
TRUCK_Y=-27.20
TIP_Y=-37.97
SHOE_Z=120.42
HEADLOC=(10.56,-3.37,123.3)
RODLOC=(7.23,-15.62,123.3)
def aname(sign):return 'L' if sign<0 else 'R'
def make_refs(sign):
    side=aname(sign)
    group='left' if sign<0 else 'right'
    pivot=V((sign*PIVOT_X,PIVOT_Y,PIVOT_Z))
    pin=direct_empty('MZ_Pivot_'+side,pivot,'pivot','Car','CIRCLE',1.53,'Animate local Z. Positive swing for right, negative for left.')
    pin.lock_location=(True,)*3;pin.lock_rotation=(True,True,False);pin.lock_scale=(True,)*3
    arm=direct_empty('MZ_Arm_'+side,pivot,group,'Hinge'+side,'ARROWS',1.12,'Complete independently selectable arm carried by this journal.')
    direct_empty('MZ_Contact_'+side,(sign*CONTACT_X,SHIP_Y,RAIL),'ref','Arm'+side,'ARROWS',1.,'Nominal level bearing surface')
    for name,pt,role in [('Sled',(sign*5.03,TRUCK_Y,RAIL),'Inner sled. Local Y travel.'),('Pusher',(sign*5.03,TIP_Y,RAIL),'Telescoping outer stop. Local Y travel.'),('Stabilizer',(sign*5.1,SHIP_Y,SHOE_Z),'Lower contact shoe. Local X travel.')]:
        e=direct_empty('MZ_'+name+'_'+side,pt,group,'Arm'+side,'CUBE',.36,role)
        e.lock_scale=(True,True,True);e.lock_rotation=(True,True,True)
        e.lock_location=(False,True,True) if name=='Stabilizer' else (True,False,True)
    a=V((sign*HEADLOC[0],*HEADLOC[1:]));b=V((sign*RODLOC[0],*RODLOC[1:]))
    direct_empty('MZ_Drive_Base_'+side,a,'ref','Car','PLAIN_AXES',.4,'Fixed trunnion on the moving carriage')
    direct_empty('MZ_Drive_Eye_'+side,b,'ref','Arm'+side,'PLAIN_AXES',.4,'Outer clevis follows this arm')
    for name,p,dest,owner in [('Ram',a,b,'Car'),('Rod',b,a,'Arm'+side)]:
        o=direct_empty('MZ_'+name+'_'+side,p,'pivot',owner,'ARROWS',.52,'Local +Y faces the opposed trunnion')
        vec=dest-p;o.rotation_euler.z=atan2(-vec.x,vec.y)
    bpy.context.view_layer.update()
class ArmBuild:
    def __init__(self,b,sign):
        self.b=b;self.sign=sign;self.side=aname(sign)
        self.group='left' if sign<0 else 'right';self.u=sign*X
    def part(self,name,owner='Arm',grp=None,detail=2,origin=None,role='',source=''):
        return self.b.part(self.side+'_'+name,grp or self.group,owner+self.side,origin,detail,role,source or 'Pad 2 F16 photographs. Member section, pin and fastener sizes estimated.')
    def point(self,x,d,z):
        return V((x*self.sign,PIVOT_Y-d,z))
    def journal(self):
        side=self.side;sgn=self.sign;pos=self.point
        h=self.part('Spindle','Hinge','pivot',origin=pos(PIVOT_X,0,PIVOT_Z),role='Turning upright and reinforced journal')
        v=self.part('Journal_Flanges','Hinge','pivot',detail=1)
        t=self.part('Journal_Studs','Hinge','mech',detail=0)
        w=self.part('Journal_Plates','Hinge','pivot')
        h.rod(pos(PIVOT_X,0,HINGE_LO-.86),pos(PIVOT_X,0,HINGE_HI+1.29),.48,'dark',2,28)
        for x in (5.17,6.19):
            w.member(pos(x,.32,HINGE_LO+.3),pos(x,.32,HINGE_HI-.43),.29,.46,'char',2,.03)
            w.member(pos(x,.7,HINGE_LO+.3),pos(x,.7,HINGE_HI-.43),.27,.19,'char',1,.018)
        for j,z in enumerate((HINGE_LO,HINGE_LO+1.12,118.59,123.7,HINGE_HI-.73,HINGE_HI)):
            q=pos(PIVOT_X,0,z)
            r=.778 if j in (0,5) else .67
            h.disk(q,Z,r,.48,'char',2,24)
            for s in (-1,1):
                v.shell(q+Z*s*.224,Z,r+.096,.48,.119,'beam',1,24)
                v.shell(q+Z*s*.325,Z,r-.085,.46,.10,'alloy',1,24)
                for k in range(12):
                    delta=V((cos(k*pi/6),sin(k*pi/6),0))*(r+.027)
                    t.bolt(q+delta+Z*s*.289,Z*s,.045)
            w.box(q-Y*.80,(1.27,.41,.31),'char',1,.042)
            for sign in (-1,1):
                w.box(q+self.u*sign*.68-Y*.61,(.08,.93,.53),'dark',1,.035)
        for z in (115.52,118.21,121.,123.72,126.40,128.08):
            v.disk(pos(PIVOT_X,0,z),Z,.52,.106,'alloy',0,22)
        # Offset front head to join the top chord without sweeping into the fixed hinge cap.
        for x in TUBE_X:
            w.member(pos(x,.67,HINGE_HI-.42),pos(x,1.81,HI),.47,.49,'char',2,.048)
        w.box(pos(5.78,1.45,HINGE_HI+.47),(1.72,1.26,.37),'char',1,.042)
    def truss(self):
        p=self.point;u=self.u;sgn=self.sign
        gus=self.part('Gussets',detail=1)
        riv=self.part('Truss_Fixings',detail=0)
        web=self.part('Sway_Bracing')
        strip=self.part('Truss_Splices',detail=1)
        for j,x in enumerate(TUBE_X):
            label='Inner' if j==0 else 'Outer'
            ex=u if j else -u
            top=self.part(label+'_TopChord',role='Top longeron')
            top.member(p(x,1.60,HI),p(x,26.74,HI),.46,.55,'char',2,.067)
            strip.member(p(x+.02,1.69,HI+.293),p(x+.02,26.70,HI+.293),.53,.046,'dark',1,.016)
            for i,d in enumerate(DS):
                if i==0:continue
                a=p(x,d,LOWER[i]);c=p(x,d,HI)
                vertical=self.part(f'{label}_Post_{i:02}')
                vertical.member(a,c,.346,.367,'char',2,.045)
                if i<=3:
                    # Reinforced plate stiffeners taper visually towards the cantilever.
                    strip.member(a+.25*Z,c-.34*Z,.403,.204,'dark',1,.019)
                low=self.part(f'{label}_Lower_{i:02}',role='Individual lower chord member')
                prev=p(x,DS[i-1],LOWER[i-1])
                low.member(prev,a,.481,.50,'char',2,.06)
                if i<=3:
                    low.member(prev-Z*.55,a-Z*.55,.305,.308,'char',2,.041)
                    for t in (.18,.60,.89):
                        q=line(prev,a,t)
                        strip.member(q-Z*.595,q,.196,.159,'char',1,.02)
                    for t in (0,1):
                        q=line(prev,a,t)
                        strip.member(q-Z*.73,q+Z*.22,.52,.395,'dark',1,.052)
                diag=self.part(f'{label}_Diagonal_{i:02}',role='Sloping truss web, descending towards the nose')
                near=p(x,DS[i-1],HI) if i>1 else p(x,.74,HINGE_HI-.45)
                diag.member(near,a,.35 if i<=3 else .30,.418 if i<=3 else .354,'char',2,.04)
                if i==1:
                    diag.member(p(x,.74,118.16),p(x,d,123.09),.29,.32,'char',1,.026)
                    diag.member(p(x,.74,123.29),p(x,d,123.09),.29,.32,'char',1,.026)
                for k in (0,1):
                    origin=a if k==0 else c
                    off=ex*.249
                    r=1 if k==0 else -1
                    # Axis choice ensures the local plate polygon always has +Z height.
                    xx=(1 if ex.x>0 else -1)*Y
                    poly=[(-.565,-.17*r),(.565,-.17*r),(.565,.27*r),(.249,.65*r),(-.242,.65*r),(-.565,.27*r)]
                    gus.profile(origin+off,ex,xx,poly,.081,'dark',1)
                    for y in (-.371,-.162,.162,.371):
                        for z in (.035,.237):
                            riv.bolt(origin+ex*.29+Y*y+Z*r*z,ex,.033)
                    # Field welds at the ties.
                    strip.member(origin+ex*.225-Y*.57,origin+ex*.225+Y*.57,.022,.063,'weld',0,.003)
        for i,d in enumerate(DS):
            if i==0:continue
            for z in (HI,LOWER[i]):
                web.member(p(5.16,d,z),p(6.45,d,z),.35,.39,'char',2,.043)
                if i>1:
                    zprev=HI if z==HI else LOWER[i-1]
                    a,b=(5.25,6.34) if i%2 else (6.34,5.25)
                    web.member(p(a,DS[i-1],zprev),p(b,d,z),.154,.176,'dark',1,.014)
            web.member(p(5.24,d,LOWER[i]+.26),p(6.33,d,HI-.26),.137,.15,'char',1,.014)
        # Tip fork. The nose stop rides beneath a narrow shelf beyond the truss.
        for x in TUBE_X:
            web.member(p(x,26.62,126.3),p(x,27.60,130.73),.32,.36,'char',2,.045)
            web.member(p(x,26.48,130.74),p(x,27.76,130.74),.42,.41,'char',2,.052)
        web.member(p(5.10,27.36,130.74),p(6.44,27.36,130.74),.42,.42,'char',2,.033)
        strip.member(p(5.05,27.66,130.66),p(6.43,27.66,130.66),.13,.23,'dark',1,.013)
    def rails(self):
        p=self.point;u=self.u
        beam=self.part('Catch_Beam',role='Padded bearing beam. Inner face 4.62 m from centreline at zero yaw.')
        bed=self.part('Contact_Tread',role='Rail upper face at 132.00 m. Centre bearing at 4.82 m.')
        metal=self.part('Rail_Detail',detail=1)
        nuts=self.part('Rail_Hardware',detail=0)
        d0=9.25;d1=27.73
        beam.i_beam(p(5.012,d0,131.43),p(5.012,d1,131.43),.768,.89,'char',2,.104)
        beam.member(p(5.401,d0,131.61),p(5.401,d1,131.61),.167,.46,'dark',1,.022)
        # The central tread is deliberately uninterrupted across the captured locus.
        for left,right in [(9.25,12.42),(12.425,15.58),(15.585,18.92),(18.925,21.05),(21.055,24.35),(24.355,27.73)]:
            bed.member(p(4.96,left,131.939),p(4.96,right,131.939),.68,.122,'seal',2,.017)
            metal.member(p(5.37,left,131.904),p(5.37,right,131.904),.113,.106,'polish',1,.022)
            metal.member(p(4.678,left,131.705),p(4.678,right,131.705),.044,.127,'beam',1,.007)
        for k in range(24):
            d=d0+.28+.773*k
            for x in (4.836,5.21):
                metal.box(p(x,d,131.412),(.298,.084,.734),'dark',1,.01)
                for z in (131.22,131.60):nuts.bolt(p(x-.155 if x<5 else x+.159,d,z),(-u if x<5 else u),.038)
            metal.member(p(5.01,d,131.035),p(6.392,d,131.035),.188,.154,'dark',1,.021)
        for d in (14.4,18.64,22.72,26.55):
            # Spherical bearing seats on the underside of the cross ties.
            metal.box(p(5.51,d,130.36),(.71,.63,.251),'char',1,.054)
            metal.disk(p(5.49,d,130.18),Z,.268,.185,'beam',1,16)
            metal.disk(p(5.49,d,130.11),Z,.202,.12,'alloy',0,16)
        # Outer rail service strip and its low-profile edge guard.
        for i in range(1,7):
            d=2.+(i-1)*4.15
            beam.member(p(6.118,d,131.10),p(6.118,d+4.13,131.10),1.14,.135,'grate',1)
        metal.member(p(6.615,1.95,131.20),p(6.615,27.22,131.20),.106,.167,'char',1)
        stanchions(metal,p(6.65,2.,131.15),p(6.65,14.85,131.15),h=.845,space=1.6,mat='dark',d=1,roundbar=True)
        stanchions(metal,p(6.65,14.90,131.15),p(6.65,27.25,131.15),h=.65,space=1.8,mat='dark',d=1,roundbar=True)
        # Roller sled and outer telescoping end stop stay out of the ship contact zone.
        slide=self.part('Sled','Slide',role='Independent translating rail sled')
        push=self.part('Tip_Pusher','Push',role='Independent translating outer pusher')
        for target,g,direction in ((TRUCK_Y,slide,-1),(TIP_Y,push,1)):
            c=V((self.sign*5.071,target,132.1))
            g.box(c+u*.14+Z*.047,(.426,1.014,.282),'char',2,.029)
            g.box(c+Y*direction*.492+u*.137+Z*.218,(.414,.158,.615),'dark',1,.034)
            g.box(c+Y*direction*.588+u*.137+Z*.225,(.376,.057,.535),'seal',1,.02)
            for t in (-.29,.29):
                g.disk(c+u*.37+Y*t-Z*.212,u,.158,.131,'beam',1,16)
                g.disk(c+u*.445+Y*t-Z*.212,u,.088,.053,'alloy',0,12)
                g.bolt(c+u*.47+Y*t-Z*.212,u,.048)
            g.member(c+u*.175-Y*direction*.48,c+u*.175-Y*direction*2.32,.163,.133,'alloy',1,.018)
        beam.member(p(5.24,8.31,132.12),p(5.24,15.31,132.12),.30,.245,'dark',1,.04)
        beam.member(p(5.24,27.76,132.12),p(5.24,28.27,132.12),.30,.245,'dark',1,.04)
        for i in range(3):
            x=6.05+i*.16
            metal.rod(p(x,27.53,131.13),p(x,28.93-i*.31,131.13),.056,'dark',1,10)
            metal.disk(p(x,28.93-i*.31,131.13),Y,.069,.077,'alloy',0,10)
    def drive(self):
        u=self.u;s=self.sign
        start=V((s*HEADLOC[0],*HEADLOC[1:]));end=V((s*RODLOC[0],*RODLOC[1:]))
        axis=normal(end-start);side=perp(axis)
        base=self.part('Electric_Drive','Ram','mech',role='Articulated electric drive envelope. Carriage anchor to rotating arm.',source='Main actuation is electric per SpaceX V3 update. Casing, rail and stroke inferred.')
        rod=self.part('Slew_Shaft','Rod','mech',role='Opposed sliding rod. Tracks the fixed trunnion.')
        start2=start+axis*.36
        base.rod(start2,start+axis*6.73,.294,'char',2,20)
        base.disk(start,Z,.435,.69,'dark',1,20)
        for j in range(5):
            q=start+axis*(.59+1.45*j)
            base.disk(q,axis,.351,.11,'beam',1,20)
            for delta in (-1,1):base.disk(q+axis*.067*delta,axis,.337,.018,'alloy',0,16)
        for j in (-1,1):
            base.rod(start+axis*1.54+side*.29*j,start+axis*6.50+side*.29*j,.043,'alloy',1,10)
        base.member(start+axis*.62+Z*.403,start+axis*2.66+Z*.403,.391,.442,'dark',1,.038)
        for j in range(11):base.disk(start+axis*(.90+j*.114)+Z*.439,axis,.246,.058,'char',0,12)
        for j in (-1,1):
            base.hose([start+axis*.83+Z*.55+side*.14*j,start+axis*.48+Z*.58+side*.14*j,start+axis*.48+Z*.80+side*.14*j,start+axis*1.63+Z*.83+side*.14*j,start+axis*2.14+Z*.58+side*.14*j],.036,'seal',0)
        base.disk(start+axis*6.72,axis,.33,.214,'dark',1,20)
        base.shell(start+axis*6.84,axis,.285,.16,.055,'alloy',0,18)
        rod.rod(end-axis*.26,end-axis*6.69,.163,'polish',2,16)
        rod.disk(end-axis*.62,axis,.232,.245,'beam',1,16)
        rod.disk(end,Z,.358,.624,'dark',2,16)
        lugs=self.part('Slew_Clevis')
        for d in (-1,1):
            lugs.member(end+Z*.42*d,end-u*.983+Z*.42*d,.75,.147,'char',1,.024)
            lugs.member(end+Z*.42*d,end-u*.97+Z*2.31*d,.29,.244,'char',1,.014)
            lugs.disk(end+Z*.519*d,Z,.244,.1,'beam',1,18)
            lugs.bolt(end+Z*.562*d,Z*d,.099)
        lugs.disk(end,Z,.18,1.26,'alloy',1,16)
    def stabilizer(self):
        p=self.point;u=self.u
        g=self.part('Lower_Stays',role='Triangulated carrier of the lower stabilizing shoe')
        shoe=self.part('Lower_Pad','Shoe',role='Retractable alignment interface')
        q=V((self.sign*5.86,SHIP_Y,SHOE_Z))
        for w in (-.20,.20):
            g.member(p(5.86+w,22.72,126.1),q+u*w,.208,.212,'char',2,.041)
            g.member(p(5.86+w,14.30,125.47),q+u*w,.185,.208,'char',2,.037)
        g.box(q,(.94,.73,.64),'char',2,.085)
        for d in (-1,1):
            g.disk(q+u*.459*d,u,.365,.061,'beam',1,16)
            g.disk(q+u*.497*d,u,.23,.034,'alloy',1,14)
        for k in range(6):
            phi=k*pi/3
            g.bolt(q+u*.492+Y*.286*cos(phi)+Z*.286*sin(phi),u,.044)
        slide=V((self.sign*4.79,SHIP_Y,SHOE_Z))
        shoe.rod(slide,slide+u*.98,.146,'alloy',1,14)
        shoe.box(slide,(.187,.78,.48),'dark',1,.035)
        shoe.box(slide-u*.119,(.079,.758,.45),'seal',1,.02)
        for d in (-1,1):shoe.disk(slide+u*.068+Y*d*.286,Z,.108,.403,'char',0,12)
def full_arm(sign,stage):
    make_refs(sign)
    b=Book(stage)
    a=ArmBuild(b,sign)
    a.journal();a.truss();a.rails();a.drive();a.stabilizer()
    b.commit()
