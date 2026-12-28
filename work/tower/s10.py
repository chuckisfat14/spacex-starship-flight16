"""Cyclic rig animation and independent reference solution."""
from geom import *
from arms import TRUCK_Y,TIP_Y
from s07 import SQD_RETRACTION
from s04 import HEAD_Z,TRAVEL_Z
SIDE=[('L',-1),('R',1)]
def timeline():
    data=[]
    def add(name,prop,axis,keys):
        assert keys[0][0]==1 and keys[-1][0]==571
        data.append((name,prop,axis,keys))
    add('MZ_Carriage','location',2,[(1,132),(211,132),(301,114.55),(451,114.55),(541,132),(571,132)])
    for t,s in SIDE:
        add('MZ_Pivot_'+t,'rotation_euler',2,[(1,0),(31 if s<0 else 34,0),(91,radians(ANGLE)*s),(121,radians(ANGLE)*s),(181,0),(571,0)])
        # Radial shoe release and reset. Subtle separate sled action on each bearing beam.
        add('MZ_Stabilizer_'+t,'location',0,[(1,-.55*s),(12,-.55*s),(31,-.23*s),(181,-.23*s),(197,-.55*s),(571,-.55*s)])
        y=TRUCK_Y-PIVOT_Y
        add('MZ_Sled_'+t,'location',1,[(1,y),(182,y),(207,y-.88),(491,y-.88),(538,y),(571,y)])
        y=TIP_Y-PIVOT_Y
        add('MZ_Pusher_'+t,'location',1,[(1,y),(188,y),(207,y+1.13),(491,y+1.13),(530,y),(571,y)])
    add('MZ_SQD','rotation_euler',2,[(1,radians(QD_PARK)),(301,radians(QD_PARK)),(345,0),(407,0),(451,radians(QD_PARK)),(571,radians(QD_PARK))])
    y=FACE[1]-QD[1];near=y+SQD_RETRACTION
    add('MZ_SQD_Tip','location',1,[(1,near),(345,near),(361,y),(391,y),(407,near),(571,near)])
    return data
def sample(keys,frame):
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if a<=frame<=b:
            t=(frame-a)/(b-a)
            return x+(y-x)*(t*t*(3-2*t))
    return keys[-1][1]
def curves(o):
    ac=o.animation_data.action
    return [fc for l in ac.layers for s in l.strips for bag in s.channelbags for fc in bag.fcurves]
def keyed(o,prop,index,keys):
    assert len(keys)>1
    for f,v in keys:
        getattr(o,prop)[index]=v
        o.keyframe_insert(data_path=prop,index=index,frame=f,group='Mechanical controls')
    o.animation_data.action.name='Sequence  •  '+o.name
    fc=curves(o)[0]
    for i,q in enumerate(fc.keyframe_points):
        q.interpolation='BEZIER'
        q.handle_left_type='FREE';q.handle_right_type='FREE'
        a,b=keys[i]
        lower=(a-keys[i-1][0])/3 if i else 5.
        upper=(keys[i+1][0]-a)/3 if i<len(keys)-1 else 5.
        q.handle_left=(a-lower,b)
        q.handle_right=(a+upper,b)
    fc.update()
    fc.modifiers.new('CYCLES')
def evaluate_all():
    s=scene()
    error={'action_channel':0.,'service_center_m':0.,'bearing_center_m':0.,'rope_length_m':0.,'ram_vector':0.,'loop_matrix':0.}
    distance=[1e6,0.]
    progress={}
    tracks=timeline()
    fs=[1,31,34,61,91,121,151,181,211,256,301,345,361,391,407,451,496,541,571]
    first={}
    for f in range(1,572):
        s.frame_set(f)
        vals={}
        for name,prop,index,keys in tracks:
            o=get(name)
            val=sample(keys,f)
            vals[name]=val
            err=abs(val-getattr(o,prop)[index])
            error['action_channel']=max(err,error['action_channel'])
            assert err<.00008,(o.name,f,err,val,getattr(o,prop)[index])
        z=vals['MZ_Carriage']
        for tag,k in SIDE:
            ref=V((k*CONTACT_X,SHIP_Y,RAIL))
            p=V((k*PIVOT_X,PIVOT_Y,PIVOT_Z))
            expected=Matrix.Rotation(vals['MZ_Pivot_'+tag],3,'Z')@(ref-p)+p+Z*(z-RAIL)
            y=get('MZ_Contact_'+tag).matrix_world.translation
            error['bearing_center_m']=max((y-expected).length,error['bearing_center_m'])
            rod=get('MZ_Rod_'+tag);base=get('MZ_Ram_'+tag)
            axis=rod.matrix_world.translation-base.matrix_world.translation
            distance[0]=min(distance[0],axis.length);distance[1]=max(distance[1],axis.length)
            for item,sign in ((rod,-1),(base,1)):
                err=(item.matrix_world.to_3x3()@Y-sign*normal(axis)).length
                error['ram_vector']=max(error['ram_vector'],err)
            if 91<=f<=121:assert abs(y.x)>16.5
        shift=vals['MZ_SQD_Tip']-(FACE[1]-QD[1])
        pos=V(QD)+Matrix.Rotation(vals['MZ_SQD'],3,'Z')@(V(FACE)-V(QD)+Y*shift)
        err=(pos-get('MZ_SQD_Face').matrix_world.translation).length
        error['service_center_m']=max(error['service_center_m'],err)
        rope=get('MZ_Hoist_Lines').matrix_world @ V((0,0,TRAVEL_Z-HEAD_Z))
        error['rope_length_m']=max(abs(rope.z-(TRAVEL_Z+z-RAIL)),error['rope_length_m'])
        if 361<=f<=391:
            assert (get('MZ_SQD_Face').matrix_world.translation-V(FACE)).length<.0001
            assert (get('MZ_Rocket_Captured').matrix_world.translation-V((0,SHIP_Y,76.))).length<.0001
        if 301<f<345 or 407<f<451:assert abs(shift-4.)<.0001
        if f in fs:
            progress[f]={'rail_height_m':z,'left_deg':math.degrees(vals['MZ_Pivot_L']),'right_deg':math.degrees(vals['MZ_Pivot_R']),
                    'sqd_deg':math.degrees(vals['MZ_SQD']),'sqd_retract_m':shift,'face_center':vec(pos),'ship_base':vec(get('MZ_Rocket_Captured').matrix_world.translation)}
        if f in (1,571):
            for o in s.objects:
                if o.type not in ('MESH','EMPTY'):continue
                if f==1:first[o.name]=np.asarray(o.matrix_world)
                else:error['loop_matrix']=max(float(np.max(np.abs(np.asarray(o.matrix_world)-first[o.name]))),error['loop_matrix'])
    assert all(e<.00014 for e in error.values()),error
    assert distance[0]>8. and distance[1]<13.4
    s.frame_set(1)
    report=dict(result='PASS',frames=571,fps=30,period_frames=570,cycle_seconds=19,controls=len(tracks),max_abs_error=error,
        actuator_span_m=distance,samples=progress)
    (AUDIT/'animation.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    print('ANIMATION PASSED',error,distance)
    return report
def build():
    s=scene()
    for side,k in SIDE:
        get('MZ_Sled_'+side)['max_y_travel_m']=-.95
        get('MZ_Stabilizer_'+side)['retract_x_m']=k*.32
    for name,prop,ax,keys in timeline():
        keyed(get(name),prop,ax,keys)
    for f,desc in [(1,'RESET / held'),(31,'Open'),(91,'Clear vehicle'),(121,'Capture'),(181,'Seats closed'),
                   (211,'Descend'),(301,'Swing in'),(345,'Extend'),(361,'Service hold'),(391,'Retract'),
                   (407,'Park'),(451,'Raise'),(541,'Top station'),(571,'Loop')]:
        s.timeline_markers.new(desc,frame=f)
    s.frame_set(1)
    evaluate_all()
    (AUDIT/'channels.json').write_text(json.dumps(timeline()),encoding='utf8')
