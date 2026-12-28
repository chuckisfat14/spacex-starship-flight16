import sys,json,bpy,numpy as np
from pathlib import Path
W0=Path(__file__).resolve().parent
sys.path.insert(0,str(W0))
from study import *
bpy.ops.wm.open_mainfile(filepath=str(PROJECT))
assert len(bpy.data.scenes)==6
assert scene().name.startswith('01')
assert scene().frame_current==1
assert len([x for x in bpy.data.images if x.name.startswith(ATLAS) and x.packed_file])==4
for i in bpy.data.images:
    if i.name.startswith(ATLAS):
        assert i.packed_file and Path(bpy.path.abspath(i.filepath)).is_file()
        assert tuple(i.size)==(4096,4096)
data=json.loads((W/'motion.json').read_text(encoding='utf8'))
arr=np.load(W/'motion.npz')
report={'blenderVersion':bpy.app.version_string,'scenes':len(bpy.data.scenes),'packedMaps':4,'studies':[]}
for mode,prefix in [('4','01'),('5','02'),('2','03'),('3','04')]:
    s=next(s for s in bpy.data.scenes if s.name.startswith(prefix))
    active(s)
    d=data[mode]
    assert len([o for o in s.objects if o.type=='MESH' and o.get('piece') and not o['piece'].startswith('Shard')])==290
    assert s.frame_end==d['last'] and s.render.fps==24
    error=0.;visited=0;camera=set()
    targets={}
    for n,info in {**d['rows'],**d['rims']}.items():
        o=s.objects[prefix+'   /   '+n.removeprefix('T2F_')]
        keys=arr[mode+'|'+n].astype('d')
        matrices=R@keys[:,4:].reshape((-1,3,3)).transpose((0,2,1))@R.T
        pos=keys[:,1:4]@R.T/3.5
        target=np.concatenate((matrices,pos[:,:,None]),axis=2)
        targets[o]=(int(keys[0,0]),target,n.startswith(('Shard','Rim')))
    for frame in list(range(1,s.frame_end+1))+list(range(s.frame_end,0,-17)):
        s.frame_set(frame)
        camera.add(s.camera.name)
        for ob,(first,values,frag) in targets.items():
            if frag:
                assert ob.hide_render==(frame<first) and ob.hide_viewport==(frame<first),(ob.name,frame,first)
            if frame<first and frag:continue
            idx=min(max(frame-first,0),len(values)-1)
            exp=values[idx]
            pose=np.asarray(ob.matrix_world,dtype='d')[:3].copy()
            pose[:,:3]/=np.asarray(ob.scale)[None,:]
            e=np.max(np.abs(pose-exp))
            assert e<.0004,(ob.name,frame,idx,e,pose,exp)
            error=max(error,float(e));visited+=1
    assert len(camera)==(1 if mode in ('4','5') else 2),camera
    checks=dict(scene=s.name,frameCount=s.frame_end,impactFrame=25,
                stage=s['stage'],section=d['cell'],speedMps=d['speedMps'],released=d['released'],fragments=d['chips'],
                fixedEdges=len(d['rims']),checkedPoses=visited,maxComponentError=error,
                secondsToRest=d['duration'],cameraCount=len(camera))
    print('MATCH',checks,flush=True)
    report['studies'].append(checks)
(W/'study_test.json').write_text(json.dumps(report,indent=2))
print('STUDY PASS')
