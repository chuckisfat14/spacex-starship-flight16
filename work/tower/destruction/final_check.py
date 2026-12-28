from package import *
import re,struct
from PIL import Image
def load(k):return json.loads(read(w/(k+'.json')))
def num(n):return float(round(float(n),6))
def fingerprint(f):
    return {'file':f.relative_to(dst).as_posix(),'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
def validateFiles():
    for file in (s/'TowerDamage.luau',s/'TowerMap.luau',s/'Flight.luau',dst.parent/'Roblox'/'MechazillaController.luau'):
        assert file.read_bytes()==(src/file.name).read_bytes(),file
    for f in src.glob('*.luau'):
        assert f.stat().st_size<200000
    for f in dst.rglob('*.png'):
        with Image.open(f) as im:
            assert im.width>=1200 and im.height>=900
            im.verify()
    assert len(list((dst/'Previews').glob('*.png')))==7
    t=read(dst/'Guide.md')
    for link in re.findall(r'\]\(([^)]+)\)',t):
        assert (dst/link).exists() or link=='Validation.json',link
    for k in ('stress','demo','pairs','stock','test'):
        assert 'PASS' in read(w/(k+'.log')),k
    assert len(json.loads(read(dst/'Sections.json'))['contacts'])==1405
    assert len(json.loads(read(dst/'Timing.json'))['modes'])==4
    assert len(list(src.glob('*.luau')))==6
def run():
    validateFiles()
    rec=load('map_report')
    mesh=load('mesh_check')
    report={'asset':'Tower 2 cinematic impact kit','scope':'Offline geometry, Luau playback in a math harness, Blender evaluation, and FBX imports. The main Roblox place has separate integration tests.',
        'detection':{'shipSphereSamples':rec['samples']['S'],'boosterSphereSamples':rec['samples']['B'],'orientedMemberBoxes':sum(rec['proxy_counts'].values()),
        'byType':rec['proxy_counts'],'minimumSpeedMps':.65,'collapseSpeedMps':40,'closedLaunchInterfacesIgnoredUntilSeconds':1.55},
        'exportComparison':{},'fbx':load('fbx_test'),'blender':load('study_test'),
        'luau':{'testMethod':'Official Luau CLI with simulated Vector3, CFrame, Instance, RunService and Workspace methods. Uses the production contact and motion modules.',
        'ratesFps':[15,30,60],'forwardReverseSeekReplayReset':'pass','normalLaunchUntriggeredBothLODs':True,'sequentialEvents':['two local hits','local followed by full collapse'],
        'additionalCastsPerStage':len(re.findall(r'line\(kind,"',read(w/'stress.luau'),re.M))+1,
        'additionalCastsCover':['2000-stud single-frame sweep','mixed crossing speeds','threshold bounds','unarmed subthreshold touch','both arms','footing','roof','service arm','open corridor','miss above and beside','pure rotation'],
        'standaloneDemoCases':8,'stockLibraryAndCellTests':'pass','modeTests':[]}}
    for lod,entries in mesh.items():
        total=sum(q[0] for q in entries.values())
        exceed=sum(q[-1] for q in entries.values())
        report['exportComparison'][lod]={'originalVertexSamples':total,'within0.04Stud':total-exceed,'worstDistanceStuds':num(max(q[-2] for q in entries.values())),
            'method':'Nearest vertex in replacement meshes at the same launch pose. Splits and re-capped line ends can differ locally.'}
    for ln in read(w/'test.log').splitlines():
        if not ln.startswith('OK L'):continue
        code,idx=ln.split()[1:3]
        q=dict(re.findall(r'(\w+)=([.0-9]+)',ln))
        report['luau']['modeTests'].append({'lod':int(code[-1]),'mode':int(q['mode']),'timeSeconds':float(q['t']),'speedMps':float(q['speed']),'released':int(q['moved']),'chips':int(q['chips']),'disabledOriginalProxies':int(q['disabled']),'settledPileEnvelopes':int(q['proxies']),'settledAtSeconds':float(q['end'])})
    assert len(report['luau']['modeTests'])==8
    assert report['luau']['additionalCastsPerStage']==15
    report['blender']['totalChecks']=sum(row['checkedPoses'] for row in report['blender']['studies'])
    assert report['blender']['totalChecks']==282240
    gaps=load('support_test')
    near=load('pile_test')
    ground=[]
    for case in ['4_7','5_7']:
        small=[abs(v) for k,v in gaps[case].items() if k.startswith('Shard')]
        solid=[v for k,v in gaps[case].items() if k.startswith('T2F_')]
        assert len(small)==244 and len(solid)==289
        assert max(small)<.002 and max(near[case].values())<1
        ground.append({'mode':int(case[0]),'secondsFromHit':8.7,'maximumShardGradeDeviationStuds':num(max(small)),
            'maximumGapToTerrainOrNeighborStuds':num(max(near[case].values())),
            'maximumStructuralTerrainOverlapStuds':num(-min(solid)),
            'terrainOverlapAbove0.25Stud':sum(x<-.25 for x in solid)})
    report['restingGeometry']={'level':'L0','method':'Full mesh vertex support against the terrain model and sampled neighboring surfaces for both bundled high-speed paths. Intersections are permitted for the cinematic stack. This is a geometric proximity check, not a rigid-body simulation.','cases':ground}
    hashes=[fingerprint(f) for f in sorted(dst.rglob('*')) if f.is_file() and f.name!='Validation.json']
    report['files']=hashes
    (dst/'Validation.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    print('VALIDATED',len(hashes),'files',sum(q['bytes'] for q in hashes),'bytes')
    print('SUPPORT',ground)
    print('POSES',report['blender']['totalChecks'])
if __name__=='__main__':run()
