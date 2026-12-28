from forge import *
from shell import cylinder_section,nose_section
from livery import *
from raptors import *
import flaps as f
import ceramics as c
# Re-author the silhouettes, with a textured ceramic surface at standoff.
def joinmesh(m,*extra):
    for b in extra:
        assert m.key==b.key
        off=len(m.v)
        m.v.extend(b.v);m.f.extend(tuple(x+off for x in face) for face in b.f)
        m.s.extend(b.s);m.uv.extend(b.uv);m.count+=b.count
    return m
def merged(*items):
    pack={}
    for b in items:
        if b and b.count:joinmesh(pack.setdefault(b.key,Mesh(b.key)),b)
    return list(pack.values())
def distance_heat(i,lvl):
    m=Mesh(TILE);b=Mesh()
    for lo,hi,extent in c.sides(i):
        fn,dx,h,da=c.panel_data(lo,hi,extent)
        # A complete register every 28 columns. U and V stay inside the atlas.
        edges=[-dx,dx] if dx<14.7 else [-dx,-9.,9.,dx] if dx<37 else [-dx,-22.,0.,22.,dx]
        edges=sorted(set(v for v in edges if -dx<=v<=dx))
        for x0,x1 in zip(edges,edges[1:]):
            steps=max(3,ceil((x1-x0)*da/tau*(96 if lvl==1 else 48)))
            if i==7:steps=max(2,ceil((x1-x0)*da/tau*(36 if lvl==1 else 20)))
            ysteps=1 if i<0 else (4 if lvl==1 else 2)
            if i==7 and hi-lo<.5:ysteps=3 if lvl==1 else 2
            # U repeats only by an integer. V repeats every even row.
            base=floor(x0)-1
            assert (x1-base)<=32.001
            ribbon(m,fn,arc(x0,x1,steps),arc(.003,h-.003,ysteps),(-.008,.044 if lvl==1 else .051),uv=lambda u,v:((u-base)/32,(v+2)/36))
        def span(z):
            end=c.limits(z,extent) if i<0 or i<=1 else radians(103 if i<5 else 180)
            return max(end,radians(extent+.5))
        if extent<180:
            for s in [-1,1]:
                def outer(t,z,d):
                    return skin(s*lerp(radians(extent)-.029,span(z),t),z,d)
                clips=sorted(set([lo+.001,hi-.001]+[z for z in [8.55,9.40,12.35,14.5,37.42,38.95] if lo+.001<z<hi-.001]))
                if i>=0:clips=sorted(set(clips+[(lo+hi)/2]))
                if i in (-21,0,-5,-6,-8):
                    clips=sorted(set(clips+arc(lo+.001,hi-.001,8)))
                    clips=[v for k,v in enumerate(clips) if k==0 or v-clips[k-1]>.0002]
                ribbon(b,outer,arc(0,1,6 if lvl==1 else 4),clips,(-.016,.023 if lvl==1 else .031),ABLATIVE)
            if i==4:
                ribbon(b,lambda aa,z,d:skin(aa,z,d),arc(radians(101.3),radians(258.7),30 if lvl==1 else 21),[46.67,47.06,47.52],(-.018,.028),ABLATIVE)
    if i==7:joinmesh(m,c.crown(lvl))
    return m,b
def dist_flap(fw,s,lvl):
    m=Mesh(TILE)
    shape,fn=c.flapmap(fw,s)
    for y0 in ([0,30] if not fw else [0,28]):
        poly=c.clip(shape,c.rect(-1,y0,28,y0+(30 if not fw else 28)))
        if not poly:continue
        uv=[((u+1)/32,(v-y0+2)/36) for u,v in poly]
        m.loft([[fn(u,v,d) for u,v in poly] for d in (-.007,.041)],uv0=uv,uv1=uv)
    return joinmesh(m,c.armorskin(fw,s,lvl))
def edge_lod(fw,s,lvl):
    m=f.edge_dress(fw,s,2)
    if lvl==1:
        p=f.inset(blade(fw),.12)
        for j in range(1,8):
            z=lerp(min(z for x,z in p),max(z for x,z in p),j/8)
            low,high=f.xmax(p,z)
            v=panelpoint(fw,s,low,z,f.thick(fw))
            z1=max(min(z-(.38 if fw else .014)*(high-low),max(z for x,z in p)-.001),min(z for x,z in p)+.001)
            da,db=f.xmax(p,z1)
            w=panelpoint(fw,s,db,z1,f.thick(fw))
            if (v-w).length>.1:m.beam(v,w,.014,.016,PANEL)
    return m
def small_joints(fw,s):
    m=Mesh()
    start=Vec(hinge(fw,s,0));end=Vec(hinge(fw,s,1));W=(end-start).normalized()
    m.rod(start,end,.067 if fw else .136,GRAPHITE,9)
    for t in ([.059,.493,.893] if fw else [.073,.315,.59,.905]):
        p=start.lerp(end,t);d=.149 if fw else .212
        m.rod(p-W*d,p+W*d,d*.92,PANEL,8)
        m.beam(p+Y*.143-X*s*d*1.96,p+Y*.171+X*s*d*1.6,.118,.074,SATIN)
    return m
def simpleport(a,z,r):
    m=Mesh()
    p=Vec(skin(a,z,.016))
    m.rod(p-az(a)*.067,p+az(a)*.039,r*1.18,SATIN,12)
    m.rod(p,p+az(a)*.047,r*.86,RUBBER,12)
    return m
def detailbands(z,h,pitch,lvl):
    m=Mesh()
    n=round(11.31/pitch)
    if lvl==2:
        # Repeating strip on the fittings sheet for a readable band at distance.
        ribbon(m,lambda x,v,d:skin(x,v,d),arc(radians(108),radians(252),21),[z-h*.5,z+h*.5],(-.02,.042),PANEL)
    else:
        for i in range(n):
            a=radians(108.+144.*(i+.5)/n)
            p=Vec(pos(a,z,R+.007))
            m.box(p,(pitch*.482,h,.058),PANEL if z>10 else SATIN,axes(a))
    return m
def items(lvl):
    extra={hull_id(i):[] for i in range(1,22)}
    extra.update({nose_id(i):[] for i in range(8)})
    extra[hull_id(1)]+=[sill(lvl),liner(1,2)]
    extra[hull_id(2)]+=[liner(2,2)]
    for z,h,pitch in [(5.516,.886,.117),(21.900,.856,.245),(31.966,.841,.138)]:
        extra[hull_id(ceil(z/PITCH))].append(detailbands(z,h,pitch,lvl))
    for a,z,k in [(-134,8.08,.341),(139,24.71,.328),(187,34.074,.317),(136,30.66,.164),(-136,30.66,.164),(150,30.66,.164),(-150,30.66,.164)]:
        extra[hull_id(ceil(z/PITCH))].append(simpleport(radians(a),z,k))
    extra[nose_id(1)].append(xmark())
    if lvl==1:extra[nose_id(5)].append(noselens(1))
    for s in [-1,1]:
        extra[hull_id(19)].append(stencil(s,lvl))
        extra[nose_id(1)].append(antennae(s,lvl))
        if lvl==1:
            for i in range(1,22):extra[hull_id(i)].append(markers(s,i))
    for i in list(range(-21,0))+list(range(8)):
        name=c.sectionname(i)
        main=cylinder_section(-i,lvl) if i<0 else nose_section(i,lvl)
        yield name,merged(main,*distance_heat(i,lvl),*extra[name])
    for fw in [True,False]:
        for s in [-1,1]:
            body=flap_id(fw,s)
            patch=aft_patch(lvl) if not fw and s==-1 else None
            yield body,merged(f.panel(fw,s,lvl),dist_flap(fw,s,lvl),edge_lod(fw,s,lvl),patch)
            cover='S43_'+('Fore' if fw else 'Aft')+'Aero_'+getside(s)
            yield cover,merged(f.static_aero(fw,s),c.aero_tps(fw,s,lvl),small_joints(fw,s))
    yield CLOSURE,merged(plate(2))
    for j,vac,a,p in sockets():
        vals=[bellmesh(vac,p,lvl),upper(vac,p,a,2)]
        if lvl==1:vals.extend([bands(vac,p,2),collector(vac,p,a,1)])
        yield engine_name(j),merged(*vals)
    for s in [-1,1]:
        yield seat_id(s),merged(seat(s,lvl))
        yield race_id(s),merged(linebody(s,lvl),rail_bands(s,lvl) if lvl==1 else None)
    yield DOOR,merged(door_mesh(lvl))
    yield QD,merged(sqd(lvl))
def build_lod(level):
    key=f'L{level}_';ct=sub(f'LOD{level}_Ship')
    root=empty(key+'S43_Ship',(0,0,0),ct,radius=1.72)
    count=0;bounds=[]
    for primary_name,parts in items(level):
        o=get(primary_name);p=origin(o)
        main=None
        for i,mesh in enumerate(parts):
            tag=key+primary_name+('' if i==0 else '_'+mesh.key)
            obj=mesh.emit(tag,ct,p,main or root,'lod',o['references'],index=primary_name)
            obj['level']=level
            obj['replaces']=primary_name
            if not i:
                main=obj
                obj['collision']='COL_'+primary_name
                for name in ['hinge_axis','hinge_start_m','hinge_end_m','fold_sign','breakout','gimbal','vacuum','exit_radius_m']:
                    if name in o:obj[name]=o[name]
                if 'hinge_axis' in obj:
                    obj.rotation_mode='AXIS_ANGLE';obj.rotation_axis_angle=(0,*list(obj['hinge_axis']))
            count+=mesh.count
    refresh()
    for ob in ct.objects:
        if ob.type=='MESH':bounds.extend([ob.matrix_world@Vec(u) for u in ob.bound_box])
    h=max(x.z for x in bounds)-min(x.z for x in bounds)
    width=max(x.x for x in bounds)-min(x.x for x in bounds)
    assert abs(h-H)<.017 and abs(width-2*AFT)<.07,(h,width)
    assert len(root.children)==50
    for ob in root.children:assert weld(ob.matrix_world.translation,get(ob['replaces']).matrix_world.translation)
    ct.hide_render=True;ct.hide_viewport=True
    return dict(meshes=sum(o.type=='MESH' for o in ct.objects),triangles=count,primary=len(root.children),height=round(h,5),width=round(width,5))

