"""Validate handoff links, examples, texture headers, manifests and prior measured outputs."""
from params import *
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse
from PIL import Image
import re,json,os,csv,hashlib,struct,zlib,subprocess
def parse(path):
    return json.loads(path.read_text(encoding='utf8'))
def audit(key):
    return parse(AUDIT/(key+'.json'))
def with_script():
    txt=(OUT/'Roblox'/'StudioGuide.md').read_text(encoding='utf8')
    examples=re.findall(r'```lua\n(.*?)\n```',txt,re.S)
    assert len(examples)==3
    api=(HERE/'mock_api.luau').read_text(encoding='utf8')
    luau=(OUT/'Roblox'/'MechazillaController.luau').read_text(encoding='utf8')
    names=[row['name'] for row in parse(OUT/'Reference'/'Rig.json')['meshes']['LOD1']]
    glue="""
V.__index = function(self, key)
    if key == "Magnitude" then return math.sqrt(self:dot(self)) end
    return V[key]
end
local simulated = Instance.new("Model")
simulated.Parent = true
for _, name in ipairs(names) do
    local part = Instance.new("MeshPart")
    part.Name = name
    table.insert(simulated.desc, part)
end
game.ReplicatedStorage = {WaitForChild=function(_,name)
    assert(name=="MechazillaController")
    return loadModule()
end}
local workspace = {WaitForChild=function(_,name)
    assert(name=="Tower2")
    return simulated
end}
local require = function(obj) return obj end
"""
    joins=['assert(ctrl==nil and tower.connection)\nfake.Heartbeat.callback(20)\nassert(tower.currentFrame==571 and not tower.connection)',
        'assert(math.abs(boosterRoot.Position.Y-225.05)<1e-4)\nassert(math.abs(shipRoot.Position.Y-266)<1e-4)\nassert(math.abs(serviceFace.Position.Y-280.35)<1e-4)',
        '''for f=0,60 do
    updateRelease(f/30)
    assert(tower.state.left==34 and tower.state.right==34)
    assert(math.abs(tower.state.height-114.55)<.0001)
    if f<=16 then assert(tower.state.swing==0) end
    if f>=16 then assert(math.abs(tower.state.retract-4)<.0001) end
end
assert(tower.state.swing==-103)
print("STUDIO GUIDE EXAMPLES PASSED")
''']
    code=api+'\nlocal function loadModule()\n'+luau+'\nend\nlocal names={'+','.join(json.dumps(n) for n in names)+'}\n'+glue+'\n'+'\n'.join(e+'\n'+j for e,j in zip(examples,joins))
    path=HERE/'check_examples.luau'
    path.write_text(code,encoding='utf8')
    exe=HERE.parent/'booster'/'runtime'/'luau'
    subprocess.run([str(exe/'luau-compile.exe'),'--null',str(path)],check=True)
    subprocess.run([str(exe/'luau.exe'),str(path)],check=True)
    return len(examples)
def documents():
    docs=list(sorted(OUT.rglob('*.md')))
    local=[]
    for doc in docs:
        txt=doc.read_text(encoding='utf8')
        for target in re.findall(r'\]\(([^)]+)\)',txt):
            if '://' in target:continue
            p=(doc.parent/target).resolve()
            assert p.is_relative_to(OUT)
            assert p.is_file() or p==OUT/'Validation.json',(target,str(doc))
            local.append(str(p))
        assert '¤' not in txt
    return {'local_links':len(local),'local_targets':len(set(local)),'documents':[p.relative_to(OUT).as_posix() for p in docs],'example_blocks_run_offline':with_script()}
def images():
    out={}
    for f in sorted(OUT.rglob('*.png')):
        n=f.relative_to(OUT).as_posix()
        with Image.open(f) as img:
            if n.startswith('Textures'):
                assert img.size==(4096,4096)
                assert img.mode==('RGB' if 'Normal' in n or 'BaseColor' in n else 'L')
            out[n]=dict(size_pixels=list(img.size),mode=img.mode)
            img.verify()
    assert len([k for k in out if k.startswith('Textures')])==4
    assert len([k for k in out if k.startswith('Previews')])==10
    return out
def components():
    cfg=parse(OUT/'Reference'/'Rig.json')
    pivots=list(csv.DictReader((OUT/'Reference'/'Pivots.csv').read_text(encoding='utf-8-sig').splitlines()))
    comps=list(csv.DictReader((OUT/'Reference'/'Components.csv').read_text(encoding='utf-8-sig').splitlines()))
    assert len(comps)==len(set(c['object'] for c in comps))==255
    assert len(pivots)==len(set(c['object'] for c in pivots))==36
    assert set(p['object'] for p in pivots)==set(a['name'] for a in cfg['pivots'])
    assert set(cfg['controls'])==set(CONTROLS) and cfg['controls']==CONTROLS
    assert len(cfg['controls'])==19
    all_src=set(c['object'] for c in comps)
    assert Counter(c['object'] for c in comps)==Counter(v for mesh in cfg['meshes']['LOD0'] for v in mesh['source'])
    assert all(c['parent'] in CONTROLS.values() for c in comps)
    assert all(CONTROLS[c['control']]==c['parent'] for c in comps)
    assert len(cfg['collision_boxes_blender'])==244
    reports=audit('fbx')
    for key,entries in cfg['meshes'].items():
        assert key in reports
        if key.startswith('LOD'):
            assert set(b['assembly'] for b in entries)==set(CONTROLS)
        for k in ('native','legacy'):
            res=reports[key][k]
            assert res['objects']==len(entries)
            assert res['triangles']==sum(e['triangles'] for e in entries)
            assert res['max_triangles']==max(e['triangles'] for e in entries)
            assert res['max_triangles']<=20000
        assert (OUT/'FBX'/('Tower2_'+key+'.fbx')).stat().st_size>0
    return dict(source_meshes=len(comps),rig_markers_controls=len(pivots),motion_groups=len(CONTROLS),collections=dict(Counter(c['collection'] for c in comps)),atlas_regions=len(TEX),lod0_member_coverage='255 source objects each occur once in the consolidated export.')
def hashes():
    def digest(file):
        return dict(bytes=file.stat().st_size,sha256=hashlib.sha256(file.read_bytes()).hexdigest())
    return {f.relative_to(OUT).as_posix():digest(f) for f in sorted(OUT.rglob('*')) if f.is_file() and f!=OUT/'Validation.json'}
def run():
    parts=components()
    checking=documents()
    film=audit('film')
    assert (OUT/'Previews'/film['name']).stat().st_size==film['size_bytes']
    stages=[audit('%02d'%n) for n in range(1,12)]
    for i,r in enumerate(stages,1):
        assert r['result']=='PASS' and r['reopened'] and r['stage']==i
        r['largest_mesh_triangles']=r.pop('budget')
        r['world_bounds_m']=r.pop('bounds')
    motion=audit('animation')
    assert motion['result']=='PASS' and motion['frames']==571 and motion['max_abs_error']['loop_matrix']==0
    fit=audit('final_fits')
    assert len(fit['booster_caught']['contact_pairs'])==2 and len(fit['ship_caught']['contact_pairs'])==2
    assert len(fit['ship_serviced']['contact_pairs'])==4 and len(fit['liftoff_initial'])==2
    radial=audit('liftoff')
    assert min(radial['minimum_after_full_retraction_m'].values())>7.65
    assert min(radial['fully_parked_radius_m'].values())>16.34
    runtime=audit('runtime')
    runtime['luau_cli']='0.751'
    runtime['coverage']='All three levels sampled across the cycle. LOD2 visual and four datum transforms compared on all 571 frames. LOD0 and LOD1 on five key frames each. Exterior boxes on six frames. Both collider counts checked.'
    assert runtime['result']=='PASS' and max(runtime['max_absolute_deviation'].values())<.000061
    result=dict(project='Starbase Tower 2, Flight 16',result='PASS for listed offline checks',authoring='Blender 5.3.0',scale=dict(blender_units='metres',model_height_m=HEIGHT,studs_per_metre=SCALE,game_height_studs=HEIGHT*SCALE,studio_axes='(X, Z, -Y) * 3.5',visual_lods=3),
       scope=['Photographic reconstruction. Vehicle fit and transform errors measure the digital files only.',
           'The supported carriage interval is 114.55 to 132.00 metres. No low deck lowering is tested in the delivered rig.',
           'Exterior physical proxies approximate the silhouette. Gallery proxies approximate stairs and platforms.',
           'The visual frame uses overlapping solid members. Geometry checks cover individual closed surfaces and asset-to-vehicle contacts.',
           'Local Luau CLI tests use a CFrame and Instance harness. This record excludes live Studio import, device performance, multiplayer replication and player traversal.'],
       organisation=parts,checkpoints=stages,animation=motion,installed_vehicle_fit=fit,ship_motion_and_parked_clearance=audit('clearance'),
       launch_aperture=radial,fbx_checks=['Parsed FBX 7400, Y up, 100 cm unit metadata, one material, relative PNG paths, finite vectors and one UV set in [0, 1].','Checked triangle winding indices and nonzero triangle areas. Verified all object names, dimensions and centres through both Blender FBX importers.','Baked rigid rig tested at zero import frame offset for all 571 frames.'],
       fbx=audit('fbx'),luau_offline=runtime,png_headers_and_crc=images(),motion_preview=film,documentation=checking,files_excluding_this_report=hashes())
    path=OUT/'Validation.json'
    path.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    assert parse(path)['result']==result['result']
    print(result['result'],path.stat().st_size,checking)
if __name__=='__main__':run()
