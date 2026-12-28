"""Final no-edit verification. All geometry reads come from the frozen export set."""
from params import *
import csv, hashlib, re, shutil, subprocess, sys
from urllib.parse import unquote
from PIL import Image
def load(p): return json.loads(p.read_text(encoding='utf-8'))
def checksum(f):
    with f.open('rb') as r: return hashlib.file_digest(r,'sha256').hexdigest()
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
def near(pt,ref,tol=1e-4): return dist(pt,ref)<=tol
def read_image(f):
    with Image.open(f) as im:
        assert im.format=='PNG'
        d={'pixels':list(im.size),'mode':im.mode}
        im.verify()
    with Image.open(f) as im:
        im.load()
        assert im.width>0 and im.height>0
    return d
def studs(p): return [K*p[0],K*p[2],-K*p[1]]
def png_inventory():
    imgs={}
    for dest in (T,O/'Review'):
        for f in sorted(dest.glob('*.png')):
            info=read_image(f)
            if dest==T:
                res=4096 if 'Shell' in f.name else 2048
                assert info['pixels']==[res]*2
            else: assert min(info['pixels'])>1000
            imgs[f.relative_to(O).as_posix()]=info
    assert sum(1 for p in imgs if p.startswith('Textures/'))==12 and len(imgs)==26
    return imgs
def controller():
    bin=W/'runtime'/'luau'
    def local_test(*args):
        r=subprocess.run(args,cwd=W,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        assert r.returncode==0, r.stdout
        return r.stdout.strip()
    local_test(sys.executable,W/'test_module.py')
    local_test(bin/'luau-compile.exe','--null',FB/'Booster23Controller.luau')
    test=local_test(bin/'luau.exe',W/'exercise.luau')
    total=int(re.search(r'ALL TESTS PASSED\s+(\d+)\s+vector comparisons',test).group(1))
    runs=[line.split() for line in test.splitlines() if line.startswith('PASS')]
    assert len(runs)==6 and total==2454
    return {'runtime':'Luau 0.751 CLI','scope':'Local transform and object-tree harness with simulated Roblox objects. Excludes Studio asset import, physics and performance.',
        'module_source_matches_xml':True,'compile':True,'vector_comparisons':total,
        'cases':[dict(lod=int(row[1]),local_Z_up=row[2]=='true',visual_meshes=int(row[3])) for row in runs],
        'checks':['Clone source meshes','Reconstruct poses and pivots','With and without collision meshes','Create sockets and markers','Rotate and reset fins and steerable engines','Release components','Create and center 36 fragment templates']}
def confirm_assignments():
    b=load(FB/'Booster23.json')
    f=load(FB/'Fragments.json')
    refs=(O/'References.md').read_text(encoding='utf-8')
    owner=b['primaries']
    c=rows(FB/'Components.csv')
    nozz=rows(FB/'Nozzles.csv')
    assert len(c)==len(owner)==len(b['collision'])==60
    assert len(nozz)==len(b['engines'])==33
    assert len(f['library'])==36 and len(f['linked_examples'])==288
    assert b['studs_per_metre']==K and b['ship']==[0,0,H]
    assert set(b['levels'])=={'LOD0','LOD1','LOD2'}
    maps={(FB/path).resolve() for family in b['materials'].values() for path in family.values()}
    assert maps==set(T.glob('*.png'))
    sources=set()
    supported=0
    for level,items in b['levels'].items():
        assert set(n for n,p in items.items() if p['role']=='primary')==set(owner)
        for n,it in items.items():
            if it['type']!='MESH': continue
            assert it['owner'] in owner and it['material'] in b['materials']
            assert 0<it['tris']<=20000
            assert near(studs(it['pivot_m']),it['pivot_stud'])
            for key in it['source'].split(', '):
                assert key and '| '+key+' |' in refs,key
                sources.add(key)
            supported+=1
        for row in c:
            name=row['Primary']; item=owner[name]; proxy=item['proxy']
            assert item['assembly']==row['Assembly'] and row['Collision']==proxy
            assert b['collision'][proxy]['owner']==name
            assert near(item['pivot_m'],items[name]['pivot_m'])
            assert near(item['pivot_stud'],items[name]['pivot_stud'])
            assert near(item['pivot_stud'],[float(row['Studio '+a+' (stud)']) for a in 'XYZ'])
            details=sorted(n for n,it in items.items() if it['owner']==name and n!=name and it['type']=='MESH')
            assert details==sorted(item[level+'_children'])
            assert details==sorted(x for x in row[level+' details'].split(' | ') if x)
        for row,e in zip(nozz,b['engines']):
            name=e['primary']; slot=e['id']; socket=e['socket']
            assert slot==int(row['Slot']) and socket==row['Exit'] and name==row['Engine']
            assert items[socket]['parent']==name and near(items[socket]['pivot_m'],e['exit'])
            assert near(e['roblox'],studs(e['exit'])) and near(e['roblox'],items[socket]['pivot_stud'])
            assert near(e['roblox'],[float(row['Studio '+a+' (stud)']) for a in 'XYZ'])
            assert near(items[name]['pivot_stud'],[x+d for x,d in zip(e['roblox'],[0,9.10,0])])
            assert (slot<=13)==e['gimballed']==(row['Gimbal']=='True')
        for name,where in [('B23_Ship_Interface','ship'),('B23_Contact_L','contactL'),('B23_Contact_R','contactR')]:
            assert near(items[name]['pivot_m'],b[where])
    assert supported==288
    return {'all_visual_levels_mesh_count':supported,'registered_sources':sorted(sources),'matched_owners_per_level':len(owner),
        'matched_proxies':len(b['collision']),'nozzle_rows_per_level':len(nozz),'engine_pivots_above_exits_studs':9.10,
        'contact_markers_per_level':2,'registered_material_images':len(maps),'fragment_templates':len(f['library']),'linked_examples':len(f['linked_examples'])}
def verify_local_links():
    n=0
    for f in O.rglob('*.md'):
        for dest in re.findall(r'\]\(([^)]+)\)',f.read_text(encoding='utf-8')):
            if dest.startswith(('https://','http://','#')):continue
            p=f.parent/unquote(dest.split('#')[0])
            assert p.exists() or p.resolve()==(O/'Validation.json').resolve(),(f,dest)
            n+=1
    return n
def main():
    master=O/'Booster23.blend'; lib=O/'Booster23_Fragments.blend'
    assert set(O.glob('*.blend'))=={master,lib}
    saved=load(W/'packed_checks.json');fbx=load(W/'fbx_checks.json')
    stack=load(W/'stack_check.json');seat=load(W/'seat_check.json')
    checks=[load(CHK/f'{i:02d}.json') for i in range(1,11)]
    assert all((ST/f'{i:02d}.blend').is_file() and check['stage']==i for i,check in enumerate(checks,1))
    assert not checks[6]['inter_engine_intersections']
    assert len(fbx)==6 and set(fbx)=={p.name for p in FB.glob('*.fbx')}
    assert all(saved[k]['packed']['byte_matches']==12 for k in saved)
    assert saved['master']['translation_test']['primaries']==60
    worst_pivot=max(item[part]['max_pivot_error_studs'] for part in ['raw','roundtrip'] for item in fbx.values())
    worst_bounds=max(item[part]['max_bounds_error_studs'] for part in ['raw','roundtrip'] for item in fbx.values())
    assert max(worst_pivot,worst_bounds)<.001
    for fname,item in fbx.items():
        raw=item['raw'];rt=item['roundtrip']
        assert raw['nodes']==rt['nodes'] and raw['triangles']==rt['triangles']
        assert raw['unit_factor']==100 and raw['axis_up']=='Y' and raw['largest_mesh']<=20000
        assert rt['png_maps']==(0 if 'Collision' in fname else 12)
        assert 0<=rt['uv_bounds'][0]<rt['uv_bounds'][1]<=1
        assert all(rt[k]==0 for k in ('edge_errors','nonpositive_volumes','zero_uv_triangles','zero_area_triangles'))
        if 'LOD' in fname:
            lod=Path(fname).stem[-4:];d=saved['master'][lod]
            assert d['meshes']==raw['meshes'] and d['triangles']==checks[8][lod]['triangles']==raw['triangles']
    assert stack['booster_stage']==seat['booster_checkpoint']=='Booster23'
    assert stack['ship_stage']==seat['tower_checkpoint']=='11'
    assert not stack['raised_1mm']['touched'] and not seat['one_mm_clear']
    assert len(stack['stacked']['touched'])==1 and stack['stacked']['touched'][0][:2]==['B23_HotStage','S43_B01_Skirt_Heel']
    assert stack['stacked']['touched'][0][3:]==[76.,76.]
    assert {tuple(row[:2]) for row in seat['touching']}=={('B23_Fin_'+s,'T2_'+s+'_Contact_Tread') for s in 'LR'}
    for s,x in [('L',-PADX),('R',PADX)]:assert near(seat['contact_'+s],[x,-33.5,129])
    imgs=png_inventory();lua=controller();manifest=confirm_assignments()
    result={'result':'PASS','blender_version':'5.3.0','packed_projects':2,'fbx_files':6,'fbx_meshes':sum(x['raw']['meshes'] for x in fbx.values()),
            'largest_single_mesh':max(x['raw']['largest_mesh'] for x in fbx.values()),
            'max_pivot_error_studs':worst_pivot,'max_bounds_error_studs':worst_bounds,'fbx_error_threshold_studs':.001,
            'pbr_images':12,'review_images':14,'ship_seat_z_m':76.0,'catch_surface_z_m':129.0,
            'ship_and_tower_clear_after_one_mm_lift':True,'local_luau_vector_checks':lua['vector_comparisons']}
    assert result['fbx_meshes']==420
    # Stage 11 is the exact frozen master, with the same packed bytes.
    shutil.copyfile(master,ST/'11.blend')
    assert checksum(master)==checksum(ST/'11.blend')
    shutil.copyfile(O/'Review'/'12_LODs.png',O/'Progress.png')
    record(11,result,'Both packed projects and all six FBXs passed. Ship 43 and Tower 2 each touch the booster only at their intended seats. A 1 mm lift clears both static tests.')
    log=O/'Progress.md'
    text=log.read_text(encoding='utf-8')
    text=text.replace('[Build index]', '[Booster project](Booster23.blend) · [Breakup library](Booster23_Fragments.blend) · [Model guide](Guide.md) · [Studio guide](Studio/StudioGuide.md) · [Reference register](References.md) · [Validation results](Validation.json)\n\n[Build index]')
    text=text.replace('![Latest rendered view]', '![Three Blender detail levels from close-up to distant]')
    log.write_text(text,encoding='utf-8')
    links=verify_local_links()
    output=O/'Validation.json'
    files={f.relative_to(O).as_posix():checksum(f) for f in sorted(O.rglob('*')) if f.is_file() and f!=output}
    checks.append(load(CHK/'11.json'))
    report={'asset':'Flight 16 • Super Heavy Booster 23','summary':result,
        'scope':['Blender project, FBX geometry, source registration and static assembly checks.',
                 'The Studio helper was exercised in a Luau command-line harness. Engine-specific import, collision cooking, frame time and physics are outside this report.',
                 'The fit tests describe the delivered digital geometry. See References.md for the limits of the photograph-based reconstruction.'],
        'stages':checks,'packed_blender':saved,'fbx':fbx,'manifest_cross_checks':manifest,'controller':lua,
        'static_fit':{'method':'Triangle comparisons on close-up models in Blender metres. Contact rows contain two objects and a count of overlapping triangle pairs. For Ship they also show the highest booster and lowest Ship vertices at the joint.','ship_43':stack,'tower_2':seat},
        'png_verification':imgs,'verified_relative_document_links':links,'file_sha256_excluding_report':files}
    txt=json.dumps(report,indent=2,ensure_ascii=False)
    assert '\\Users\\' not in txt
    output.write_text(txt+'\n',encoding='utf-8')
    assert verify_local_links()==links and load(output)['summary']['result']=='PASS'
    print('Validation passed',result,'links',links,'files',len(files)+1)
if __name__=='__main__':main()
