"""Control hierarchy, opposing telescoping links and retractable Tower 2 quick-disconnect."""
from geom import *
from s04 import HEAD_Z,TRAVEL_Z
from arms import TRUCK_Y,TIP_Y
SQD_AXIS=V(QD)
SOCKET=V(FACE)
SQD_RETRACTION=4.
# The elbow clears the front legs in both parked and engaged poses.
RACK=[(-12,2.80,75.37),(-12.,-1.26,75.36),(-11.12,-4.78,75.59),
    (-8.15,-8.38,75.80),(-5.33,-11.20,76.05),(-2.45,-13.69,76.43),
    (0.,-16.76,76.79),(0.,-20.38,77.13),(0.,-24.06,77.42)]
TOP_Z=79.18
def hinge(b):
    a=SQD_AXIS
    foundations=b.part('SQD_Mount','sqd','Static',role='Fixed outboard pivot support')
    trunnion=b.part('SQD_Journal','sqd','SQD',origin=a,role='Quick-disconnect rotating spindle')
    det=b.part('SQD_Trunnion_Rings','mech','SQD',detail=1)
    studs=b.part('SQD_Ring_Studs','mech','SQD',detail=0)
    for z in (73.59,81.56):
        p=V((a.x,a.y,z))
        foundations.box(p,(2.56,2.36,.72),'char',2,.27)
        for v in ((-8.52,.13,z),(-4.47,4.31,z)):
            foundations.member(p,v,.536,.637,'dark',2,.06)
            foundations.member(p+X*.37,V(v)+Z*(-3 if z<80 else 2.59),.42,.42,'char',2,.057)
        foundations.member(p+X*.12,(-7.1,2.73,z+.47),.38,.44,'dark',1,.05)
        foundations.disk(p+Z*(-.40 if z>80 else .40),Z,1.14,.23,'beam',1,28)
    trunnion.rod((a.x,a.y,73.62),(a.x,a.y,81.50),.738,'char',2,32)
    for z in (74.33,75.25,78.87,80.87):
        q=V((a.x,a.y,z))
        trunnion.disk(q,Z,1.019,.43,'dark',2,28)
        for s in (-1,1):
            det.shell(q+Z*s*.205,Z,1.111,.732,.147,'beam',1,28)
            det.shell(q+Z*s*.314,Z,.984,.705,.097,'alloy',1,28)
            for i in range(16):
                studs.bolt(q+Z*s*.291+V((math.cos(i*pi/8),math.sin(i*pi/8),0))*1.04,Z*s,.055)
    for j in (-1,1):
        trunnion.member(a+X*.64*j-Z*5.18,a+X*1.48*j-Z*4.76,.51,.54,'char',1,.09)
        trunnion.member(a+X*.64*j-Z*1.46,a+X*1.48*j-Z*1.10,.51,.54,'char',1,.09)
        trunnion.member(a+X*1.48*j-Z*4.72,a+X*1.48*j-Z*1.14,.46,.48,'char',2,.051)
def at(i,off=0,delta=0):
    p=V(RACK[i])
    d=V(RACK[min(i+1,len(RACK)-1)])-V(RACK[max(0,i-1)])
    d.z=0
    u=perp(normal(d))
    return p+u*off+Z*delta
def top(i,off=0,delta=0):
    v=at(i,off);v.z=TOP_Z+delta
    return v
def backbone(b):
    g=b.part('SQD_Longerons','sqd','SQD',role='Tapered service truss on the west side')
    web=b.part('SQD_Lattice','sqd','SQD')
    ties=b.part('SQD_Rack','sqd','SQD',detail=1)
    brackets=b.part('SQD_Plates','sqd','SQD',detail=1)
    deck=b.part('SQD_Gallery','sqd','SQD',detail=1)
    fix=b.part('SQD_Splice_Studs','sqd','SQD',detail=0)
    for i in range(len(RACK)):
        width=1.42 if i<7 else 1.30
        lo=at(i);hi=top(i);side=normal(at(i,1)-lo);t=-perp(side)
        for sign in (-1,1):
            u=side*sign
            l=at(i,width*sign);h=top(i,width*sign)
            web.member(l,h,.294,.32,'char',2,.03)
            if i<len(RACK)-1:
                w=1.42 if i<6 else 1.30
                nl=at(i+1,w*sign);nh=top(i+1,w*sign)
                g.member(l,nl,.386,.421,'char',2,.037)
                g.member(h,nh,.338,.388,'char',2,.035)
                web.member(l if i%2==0 else h,nh if i%2==0 else nl,.244,.26,'char',2,.027)
                if sign<0:
                    deck.member(h+u*.446+Z*.046,nh+u*.446+Z*.046,.92,.147,'grate',1)
                    for fraction in (.10,.88):
                        point=line(h,nh,fraction)
                        deck.member(point+u*.84-Z*.092,point-Z*.089,.132,.13,'beam',1)
                        deck.member(point+u*.84-Z*.114,point-Z*.74,.091,.094,'dark',1)
                    stanchions(deck,h+u*.888+Z*.119,nh+u*.888+Z*.119,mat='dark',space=1.65,d=1)
            for j,v in enumerate((l,h)):
                v=v+u*.20
                wallpart(brackets,v,t,(.683,.064,.526),'dark',1,.021)
                for dx in (-.215,0,.215):
                    for dz in (-.16,.16):fix.bolt(v+t*dx+Z*dz+u*.037,u,.041)
                if j==1:brackets.member(v-u*.52-Z*.29,v-u*.52+Z*.24,.12,.1,'dark',1,.016)
        g.member(at(i,-width),at(i,width),.327,.36,'char',2,.039)
        g.member(top(i,-width),top(i,width),.311,.31,'char',2,.027)
        ties.member(top(i,-1.28,-1.12),top(i,1.28,-1.12),.232,.302,'dark',1,.025)
        if i<len(RACK)-1:
            x=1.38 if i%2 else -1.38
            ties.member(at(i,x),at(i+1,-x),.163,.176,'dark',1,.013)
            ties.member(top(i,-x),top(i+1,x),.163,.176,'dark',1,.013)
    # Paired extensible track housings terminate well short of the vehicle.
    for k in (-1,1):
        a=V((k*1.01,-15.53,78.66));h=a-Y*8.99
        g.member(a,h,.379,.461,'char',2,.047)
        for j in range(6):ties.box(a-Y*(j*1.49+.53),(.533,.287,.541),'beam',1,.014)
        g.member(a+Y*.15,top(5,k*.81,-.81),.22,.23,'dark',1,.03)
        ties.member(a+Y*.06,top(6,k*.91),.227,.236,'char',1,.021)
        ties.member(h,top(8,k*.93),.23,.233,'dark',1,.014)
        for j in (0,1):
            p=a-Y*(j*4.76+.47)+Z*.273
            brackets.disk(p,X,.203,.409,'char',1,16)
            brackets.disk(p+X*.205*k,X,.136,.058,'alloy',0,12)
def plumbing(b):
    pipes=b.part('SQD_Trunk_Pipes','pipe','SQD',role='Insulated silver risers and flexible transfer joints')
    clamps=b.part('SQD_Trunk_Fittings','mech','SQD',detail=1)
    tube=b.part('SQD_Secondary_Services','pipe','SQD',detail=1)
    heads=b.part('SQD_Moving_Feed','sqd','Head',role='Translating service interface carrier')
    detail=b.part('SQD_Moving_Couplings','sqd','Head',detail=1)
    knobs=b.part('SQD_Face_Hardware','sqd','Head',detail=0)
    for s in (-1,1):
        r=.314 if s==1 else .294
        dx=.593*s
        path=[top(i,dx,.485) for i in range(1,6)]+[V((dx-.79,-14.76,79.65)),V((dx-.14,-15.36,79.65)),V((dx,-15.58,79.65)),V((dx,-24.32,79.65))]
        for y in (-16.86,-20.26,-23.47):
            q=V((dx,y,79.65))
            clamps.disk(q,Y,r+.065,.175,'beam',1,20)
            clamps.disk(q-Y*.106,Y,r+.049,.056,'alloy',0,18)
            clamps.member(q-Z*.216,q-Z*.484,.15,.19,'dark',1,.01)
        # Swept, visibly segmented elbow into the fixed joint.
        path=[top(1,dx,-1.54),top(1,dx,-.74),top(1,dx,-.14),top(1,dx,.187)-Y*.163,top(1,dx,.445)-Y*.52,top(1,dx,.485)-Y*.82]+path[1:]
        pipes.hose(path,r,'alloy',2,18)
        for i in (1,3,5,7):
            pos=path[i+4];end=path[i+5]
            axis=normal(end-pos)
            clamps.flange(line(pos,end,.40),axis,r,'steel',1)
            clamps.disk(line(pos,end,.76),axis,r+.044,.133,'beam',0,16)
        for i in range(2,6):
            q=top(i,dx,.489);a=normal(top(i+1,dx)-top(i-1,dx))
            clamps.shell(q,a,r+.069,r-.019,.12,'beam',1,16)
            clamps.member(q-Z*.31,q-Z*.55,.12,.176,'char',0)
        p=V((dx,-24.18,79.65))
        pipes.disk(p,Y,r+.048,.39,'dark',1,20)
        clamps.flange(p-Y*.15,Y,r+.041,'alloy',1)
        for t in range(4):
            path=[top(i,s*(.573+.187*t),-.858) for i in range(1,9)]
            tube.hose(path,.073 if t<1 else .052,'dark' if t%2 else 'alloy',1,8)
        x=s*.593
        # The exposed swan neck and two separate face rings sit directly aft of the Ship patch.
        path=[(x,-19.87,79.65),(x,-24.0,79.65),(x,-25.61,79.65),(x,-25.94,79.71),
              (x,-26.25,79.93),(x,-26.45,80.16),(x,-26.75,80.32),(x,-27.14,80.34),
              (x,-27.44,80.30),(x,-27.64,80.19),(x,-27.89,80.10),(x,-28.48,80.10)]
        heads.hose(path,r*.79,'polish',2,16)
        heads.member((s*1.01,-19.88,78.66),(s*1.01,-28.19,78.66),.215,.285,'alloy',2,.018)
        heads.member((s*1.01,-27.99,78.66),(s*1.01,-28.17,80.51),.235,.222,'char',2,.028)
        heads.member((s*1.01,-26.16,78.66),(s*1.01,-28.11,79.94),.18,.18,'dark',1,.016)
        q=V((x,-28.295,80.10))
        heads.disk(q,Y,.405,.527,'dark',2,24)
        heads.disk(q-Y*.338,Y,.472,.172,'alloy',1,24)
        heads.disk(q-Y*.452,Y,.419,.106,'seal',2,20)
        detail.shell(q-Y*.461,Y,.377,.237,.088,'steel',1,24)
        detail.shell(q-Y*.343,Y,.533,.382,.113,'beam',1,24)
        detail.disk(q-Y*.499,Y,.233,.009,'lens',0,16)
        detail.flange(q+Y*.385,Y,r*.935,'steel',1)
        for i in range(12):
            v=q+Y*(-.402)+(X*cos(i*pi/6)+Z*sin(i*pi/6))*.468
            knobs.bolt(v,-Y,.037)
        for i in range(3):
            x1=s*(1.18+.064*i)
            path=[(s*1.085,-25.03+i*.067,78.71),(x1,-25.51,78.92),(x1,-26.04,79.15),
                  (x1,-26.73,79.20),(x1,-27.89,79.65),(s*1.019,-28.04,80.17)]
            detail.hose(path,.031,'wire' if i else 'seal',0,8)
        for i in range(4):
            q=V((x,-25.03-i*.13,79.65))
            detail.disk(q,Y,.288,.055,'alloy' if i%2 else 'wire',0,16)
    for y,z in ((-24.13,78.66),(-26.02,78.66),(-28.06,78.66),(-28.16,79.46),(-28.16,80.692)):
        heads.member((-1.16,y,z),(1.16,y,z),.188,.25,'char',2,.026)
    detail.box((0,-28.139,79.95),(2.36,.194,1.38),'dark',1,.052)
    detail.box((0,-28.315,79.106),(1.559,.385,.457),'hatch',1,.047)
    for x in (-.94,.94):
        detail.box((x,-28.41,79.27),(.25,.39,.677),'steel',1,.013)
        knobs.box((x,-28.608,79.27),(.187,.056,.457),'vent',0)
        knobs.disk((x,-28.632,78.96),Y,.081,.06,'brick',0,10)
def control_setup():
    q=direct_empty('MZ_SQD',QD,'sqd','Static','CIRCLE',2.18,'Swing only about +Z. Stow to −103° after head retracts.')
    q.lock_location=(True,)*3;q.lock_rotation=(True,True,False);q.lock_scale=(True,)*3
    head=direct_empty('MZ_SQD_Tip',FACE,'sqd','SQD','ARROWS',.85,'Translate in local Y. Pull back +4 m before swing.')
    head.lock_location=(True,False,True);head.lock_rotation=(True,)*3;head.lock_scale=(True,)*3
    direct_empty('MZ_SQD_Face',FACE,'ref','Head','ARROWS',1.15,'Centre of the two mobile service rings')
    for side,sgn in (('L',-1),('R',1)):
        for ob,tgt in (('Ram','Eye'),('Rod','Base')):
            o=get('MZ_'+ob+'_'+side)
            c=o.constraints.new('LOCKED_TRACK')
            c.name='Follow opposing pin  ·  keep Z upright'
            c.target=get('MZ_Drive_'+tgt+'_'+side);c.lock_axis='LOCK_Z';c.track_axis='TRACK_Y'
            o.lock_rotation=(True,)*3;o.lock_location=(True,)*3;o.lock_scale=(True,)*3
        p=get('MZ_Pivot_'+side);p['open_degrees']=ANGLE*sgn
        get('MZ_Sled_'+side)['max_y_travel_m']=-2.45
        get('MZ_Pusher_'+side)['max_y_travel_m']=1.40
        get('MZ_Stabilizer_'+side)['retract_x_m']=sgn*.35
    ropes=get('MZ_Hoist_Lines')
    f=ropes.driver_add('scale',2);d=f.driver;d.type='SCRIPTED'
    v=d.variables.new();v.name='station';v.type='TRANSFORMS'
    t=v.targets[0];t.id=get('MZ_Carriage');t.transform_type='LOC_Z';t.transform_space='LOCAL_SPACE'
    d.expression=f'({HEAD_Z-TRAVEL_Z+RAIL:.3f} - station) / {HEAD_Z-TRAVEL_Z:.3f}'
    get('MZ_Carriage')['rail_heights_m']=[LOW,129.,RAIL]
    get('MZ_Tower')['arm_limit_degrees']=ANGLE
    get('MZ_Tower')['sqd_park_degrees']=QD_PARK
    get('MZ_Tower')['sqd_stroke_m']=SQD_RETRACTION
    bpy.context.view_layer.update()
def rig_test():
    car=get('MZ_Carriage')
    limit=0.
    for z,l,r in [(132,0,0),(116,-28,0),(129,0,30),(114.55,-34,34),(132,0,0)]:
        car.location.z=z
        for side,yaw in [('L',l),('R',r)]:get('MZ_Pivot_'+side).rotation_euler.z=radians(yaw)
        bpy.context.view_layer.update()
        for side,yaw in [('L',l),('R',r)]:
            p=get('MZ_Pivot_'+side)
            t=get('MZ_Contact_'+side)
            assert abs(t.matrix_world.translation.z-z)<.00002
            a=get('MZ_Ram_'+side);b=get('MZ_Rod_'+side)
            line=b.matrix_world.translation-a.matrix_world.translation
            assert 8.<line.length<13.35
            for o,sign in ((a,1),(b,-1)):
                e=(o.matrix_world.to_3x3()@Y-normal(line)*sign).length
                limit=max(limit,e)
                assert e<.0001,(o.name,e)
        scale=get('MZ_Hoist_Lines').matrix_world.to_scale().z
        assert abs(HEAD_Z-scale*(HEAD_Z-TRAVEL_Z)-(TRAVEL_Z+z-RAIL))<.00004,scale
    print('DRIVE TRACK ERROR',limit)
def build():
    control_setup()
    b=Book(7)
    hinge(b);backbone(b);plumbing(b)
    b.commit()
    rig_test()
    assert (get('MZ_SQD_Face').matrix_world.translation-SOCKET).length<.00005
