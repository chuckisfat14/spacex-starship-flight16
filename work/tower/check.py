import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from stage import *
def near(a,b,tol=5e-5):
    assert (Vector(a)-Vector(b)).length<tol,(a,b)
def tally(st):
    bpy.ops.wm.open_mainfile(filepath=str(TRACK/f'{st:02}.blend'))
    s=scene()
    assert s['stage']==st and s.unit_settings.scale_length==1 and s.unit_settings.system=='METRIC'
    s.frame_set(1)
    bpy.context.view_layer.update()
    near(get('MZ_Seat_L_Reference').matrix_world.translation,(-CONTACT_X,SHIP_Y,132.))
    near(get('MZ_Seat_R_Reference').matrix_world.translation,(CONTACT_X,SHIP_Y,132.))
    near(get('MZ_Service_Reference').matrix_world.translation,(0,SHIP_Y,76.))
    near(get('MZ_QD_Reference').matrix_world.translation,(0,-28.80,80.10))
    assert all(name in bpy.data.collections for name in GROUPS.values())
    if st>=2:
        assert len(bpy.data.collections[GROUPS['guide']].objects)==0
        assert bpy.data.materials.get(ATLAS)
    if st>=4:
        near(get('MZ_Carriage').matrix_world.translation,(0,0,RAIL))
    if st>=5:
        for side,k in [('L',-1)]+([('R',1)] if st>=6 else []):
            near(get('MZ_Pivot_'+side).matrix_world.translation,(k*PIVOT_X,PIVOT_Y,PIVOT_Z))
            near(get('MZ_Contact_'+side).matrix_world.translation,(k*CONTACT_X,SHIP_Y,RAIL))
            assert get('MZ_Arm_'+side).parent.name=='MZ_Pivot_'+side
    if st>=7:
        near(get('MZ_Rocket_Captured').matrix_world.translation,(0,SHIP_Y,SEAT_Z))
        assert get('MZ_Pivot_L').parent==get('MZ_Carriage')
        assert get('MZ_Pivot_R').parent==get('MZ_Carriage')
    if st>=8:
        assert len([n for n in bpy.data.materials[ATLAS].node_tree.nodes if n.type=='TEX_IMAGE' and n.image and n.image.has_data])==4 or len([n for n in bpy.data.materials[ATLAS].node_tree.nodes if n.type=='TEX_IMAGE' and n.image and n.image.size[0]>=2048])==4
    levels={}
    max_triangle=0
    bounds_lo=np.array([1e6]*3);bounds_hi=-bounds_lo
    for o in s.objects:
        assert np.isfinite(np.asarray(o.matrix_world)).all(),o.name
        if o.type!='MESH':continue
        assert len(o.users_collection)==1, o.name
        assert all(abs(v-1)<1e-5 for v in o.scale), (o.name,o.scale)
        me=o.data
        level=o.get('level','GUIDE')
        if st>=2:
            assert level!='GUIDE' and o.parent is not None, (o.name,level)
            assert len(me.uv_layers)==1 and len(me.materials)==1,o.name
            uv=np.empty(len(me.loops)*2,dtype=np.float32)
            me.uv_layers[0].uv.foreach_get('vector',uv)
            assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1,(o.name,uv.min(),uv.max())
        tri=len(me.loops)-2*len(me.polygons)
        max_triangle=max(max_triangle,tri)
        assert 0<tri<=20000,(o.name,tri)
        assert not me.validate(verbose=False), o.name
        bm=bmesh.new()
        bm.from_mesh(me)
        bad=[e for e in bm.edges if not e.is_manifold or not e.is_contiguous]
        zero=[f for f in bm.faces if f.calc_area()<1e-11]
        assert not bad and not zero, (o.name,len(bad),len(zero))
        vol=bm.calc_volume(signed=True)
        assert vol>1e-11,(o.name,vol)
        bm.free()
        if level in ['LOD0','GUIDE']:
            bb=np.array([tuple(o.matrix_world@Vector(v)) for v in o.bound_box])
            bounds_lo=np.minimum(bounds_lo,bb.min(axis=0))
            bounds_hi=np.maximum(bounds_hi,bb.max(axis=0))
        count=levels.setdefault(level,dict(meshes=0,triangles=0,vertices=0))
        count['meshes']+=1
        count['triangles']+=tri
        count['vertices']+=len(me.vertices)
    assert abs(bounds_lo[2])<.03 and abs(bounds_hi[2]-HEIGHT)<.03,(bounds_lo,bounds_hi)
    if st>=9: assert set(levels)=={'LOD0','LOD1','LOD2','COL'}
    state={'stage':st,'name':STAGES[st-1],'result':'PASS','reopened':True,'units':'m','budget':max_triangle,'bounds':[list(bounds_lo),list(bounds_hi)],'levels':levels,'checks':['closed edge pairs and consistent winding','finite transforms and applied scale','positive volume and nonzero faces','contact and alignment datums','scene collections','per-object triangle count','layout guides only' if st==1 else 'one material and UV set in unit square']}
    (AUDIT/f'{st:02}.json').write_text(json.dumps(state,indent=2),encoding='utf8')
    print('PASSED',json.dumps(state))
    return state
def progress(st,state):
    status=[]
    for i,n in enumerate(STAGES,1):
        status.append(f"| {i} | {n} | "+('Verified' if i<=st else ('Next' if i==st+1 else 'Planned'))+' |')
    a='\n'.join(status)
    count=state['levels']['LOD0' if st>1 else 'GUIDE']
    b=f"{count['meshes']:,} "+('layout guides' if st==1 else f"visible source meshes and {count['triangles']:,} triangles")
    state_descr='The gold cage marks the Ship interface. The grey and black volumes mark the clearance envelope only.' if st==1 else 'The preview shows the model as built through this checkpoint. Separate collision and lower-detail meshes stay hidden.'
    if st==11: state_descr='Open the master file for the animation and controller layout. The complete handoff includes separate game LODs and collision proxies.'
    msg=f"""# Mechazilla · Starbase Tower 2

**Stage {st} of 11 verified**  |  {STAGES[st-1]}

The checkpoint contains {b}. {state_descr}

![Latest tower preview](Progress.png)

| Stage | Scope | Status |
|---|---|---|
{a}

## Alignment

The tower base is the origin. In Blender, Z points up and the rocket stands towards negative Y. Each metre is 3.5 studs.

| Interface | Blender metres (X, Y, Z) |
|---|---|
| Ship skirt centre at catch | 0, −33.50, 93.45 |
| Left and right bearings | ±4.82, −33.50, 132.00 |
| Ship skirt centre at service | 0, −33.50, 76.00 |
| Connected service face | 0, −28.80, 80.10 |

The December 2026 version of Pad 2 governs this reconstruction. Position and dimension estimates are visual targets for simulation.

[December 19 stack views](https://www.space.com/space-exploration/launches-spacecraft/spacex-stacks-starship-megarocket-ahead-of-flight-16-double-catch-mission-photos) · [Flight 16](https://www.spacex.com/launches/starship-flight-16/) · [Pad 2 changes](https://www.spacex.com/updates/starship-testing-may-2026)
"""
    (OUT/'Progress.md').write_text(msg,encoding='utf8')
if __name__=='__main__':
    st=int(sys.argv[sys.argv.index('--')+1])
    state=tally(st)
    if 'skip_render' not in sys.argv:
        progress_image(st)
        progress(st,state)
