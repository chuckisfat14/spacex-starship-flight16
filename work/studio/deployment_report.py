"""Compose the release report from local Studio observations and independently decoded films."""
from recovery_checks import *
import sys

def sample(n, leaf):
    return rows(f'flight{n}/{leaf}')

def inputs(n):
    d=sample(n,'input')
    a,b=d['baseline'],d['afterKeys']
    for key in ('view','place','time','speed','mode','phase','light','physics','map','sensors','visible','menu'):
        assert a[key]==b[key],(n,key,a[key],b[key])
    assert d['paused']['phase']=='Paused' and d['resumed']['phase']!='Paused'
    assert d['free']['mode']==5 and d['rotate']['bearing']!=d['free']['bearing']
    assert d['zoom']['distance']<d['free']['distance']
    assert abs(d['recenter']['distance']-d['free']['distance'])<.05
    assert all(d[k]['time']==d['free']['time'] for k in ('rotate','zoom','recenter'))
    assert d['freeOrbit']['orb'] and not d['freeBooster']['orb'] and d['switchBack']['orb']
    assert d['freeBooster']['view'].startswith('B23') and d['return']['mode']==0
    assert d['sensors']['dot']==d['sensors']['label']=='ffbe6b'
    assert d['starlink']['mode']==6 and not d['clean']['visible'] and d['restored']['visible']
    f=sample(n,'fly')
    assert f['keys']['pos']==f['start']['pos'] and f['forward']['pos']!=f['keys']['pos']
    assert f['higher']['pos'][1]>f['forward']['pos'][1] and f['speed']['rate']=='Fast'
    return dict(viewer=d,explore=f)

def mechanics(n):
    bay=sample(n,'cargo')
    ext=sample(n,'clearance_1-12')+sample(n,'clearance_13-24')
    assert len(bay['times'])==len(set(bay['times']))==len(ext)==24
    assert [row['cleared'] for row in bay['checks']]==[0,2,11,24,24,6,22,6]
    assert bay['maxStackErrorM']<.002 and bay['reverseSeekErrorM']<.002
    assert bay['doorClosedErrorStuds']<.002
    for i,r in enumerate(ext,1):
        assert r['i']==i and r['t']==bay['times'][i-1] and r['beforeZ']>-4.5>r['afterZ'],r
        if i<24:assert abs(r['drop']-.324)<.002
    turns=sample(n,'turns')
    assert 175<turns[0]['angle']<182 and turns[1]['peak']<.01
    prop=sample(n,'propulsion')
    assert prop['maxGeometryErrorStuds']<.012 and prop['maxExitErrorStuds']<.005 and prop['maxAxisError']<.0001
    assert [k['n'] for k in prop['checks']]==[33,3,13,0,12,3,6,1,0,1,0,0,3,3,2,1,0]
    return dict(deployment=bay,slotCrossings=ext,attitude=turns,propulsion=prop)

def instrumentation(n):
    t=rows('telemetry'+str(n))
    assert t['n']==10482 and t['zeroG']<.001
    t['horizontalBearingsDeg']=[round(math.degrees(math.atan2(x,-z))%360,4) for x,y,z in t['motion']]
    t['examplesOrder']=['stage','timeS','positionM','velocityMps','accelerometerMps2','gyroDegS','fieldMicrotesla','timeScale']
    t['engineOrder']=['timeS','boosterActive','shipActive']
    return t

def build_edition(n,runs,walk):
    return dict(continuous={k:continuous(j,k) for k,j in runs.items()},panels=panels(n),hold=hold_results(n),
                walk={k:paths(n,k) for k in walk},exits=exits(n),contact=contact(n),
                impactRegression=impacts(n),telemetry=instrumentation(n),**inputs(n),**mechanics(n))

def city_capture(n):
    visits=rows(f'flight{n}/Citycity')['views']
    summary={}
    for i in range(1,10):
        walk,fly=(visits[a+str(i)] for a in ('G','A'))
        assert walk['place']==fly['place'] and walk['support']!='Air'
        assert walk['state']=='Walk' and fly['state']=='Fly'
        item=summary[walk['place']]={}
        for camera,row in [('Walk',walk),('Fly',fly)]:
            assert row['Status']=='Ready' and row['mcount']>0
            assert sum(row['LOD'+str(k)] for k in range(3))>0
            file=f'Review/Starbase/Stop_{i:02d}_{camera}.jpg'
            assert (rb/file).read_bytes()==(p/f"flight{n}/City{'G' if camera=='Walk' else 'A'}{i}.png").read_bytes()
            item[camera]=dict(file=file,streamedMeshCount=row['mcount'],lodCounts=[row['LOD'+str(k)] for k in range(3)])
    assert len(summary)==9
    return summary

def proof(data):
    editions=data['editions']
    rel=data['release']
    md=['# Flight 16 in Studio | Release checks','',
        '[Satellite release](Deployment.mp4) · [Double recovery](Recovery.mp4) · [Ride the rocket](Ride.mp4) · [Measurements](../Validation.json) · [Play guide](../Guide.md)','',
        '## Flight and payload','',
        'Both editions were played locally with a single client. The test copies muted the sound output. All times below use the compressed simulation clock.','',
        '| Check | Full | Portable |','| --- | ---: | ---: |']
    for name,test in [
        ('Separate exits through the slot',lambda d:str(len(d['slotCrossings']))),
        ('Door movement',lambda d:"%.3f m, %.1f°"%(d['deployment']['doorLiftM'],d['deployment']['doorTiltDeg'])),
        ('Largest stack offset',lambda d:"%.3f mm"%(d['deployment']['maxStackErrorM']*1000)),
        ('Position error after rewind',lambda d:"%.3f mm"%(d['deployment']['reverseSeekErrorM']*1000)),
        ('Nozzle and exhaust checks',lambda d:str(len(d['propulsion']['checks']))),
        ('Maximum exhaust origin error',lambda d:"%.5f studs"%d['propulsion']['maxExitErrorStuds']),
        ('Maximum engine mesh error',lambda d:"%.5f studs"%d['propulsion']['maxGeometryErrorStuds']),
        ('Peak turn rate before deorbit',lambda d:"%.2f°/s"%d['attitude'][0]['peak']),
        ('Telemetry samples',lambda d:f"{d['telemetry']['n']:,}"),
        ('Orbit accelerometer residual',lambda d:"%.6f m/s²"%d['telemetry']['zeroG']),
        ('Outbound and return bearings from north',lambda d:"%.1f° and %.1f°"%tuple(d['telemetry']['horizontalBearingsDeg'])),
        ('Largest gap at either catch',lambda d:"%.3f mm"%(1000*max(d['contact'][k]['maxAnchorGapM'] for k in 'BS'))),
        ('Peak number of free bodies during a strike',lambda d:str(max(a['peakFree'] for a in d['impactRegression'].values())))]:
        md.append('| '+name+' | '+' | '.join(test(x) for x in editions.values())+' |')
    md.extend(['',
        'The dispenser starts full. The first spacecraft crosses the slot at +86.42 s and the last at +126.28 s. The checks counted 2, 11 and 24 at +91, +109.5 and +126.5 s. Seeking back to +100.84 s twice returned to six releases. The door returned to its closed position.','',
        'At +155.2 s the Ship coasts through a gradual turn with all six engines off. At +163.7 s one inner engine is lit. The return flip uses three, then two, then one, with none firing at +233.5 s. [The flight comparison](../References.md) separates confirmed events from the reconstructed steering, stage motion and camera timing.','',
        '## Viewer and walking','',
        'In both editions, the former viewer keys left the state unchanged. Space resumed and paused playback. Dragging and zooming changed the paused free camera. Recenter returned it to its initial range. Switching from Ship in orbit to the booster on the ground and back preserved the clock. The payload chapter, clean view, on-screen flight controls and panel toggles responded. The booster indicator and label both read `#FFBE6B`.','',
        'The booster ramp and the tower lift reached a working **Attach** prompt in each edition. The stair route was also completed in Full. A short tap cancelled. Completing the hold put the R6 avatar in a five-joint ragdoll on the first physics frame at T−10. The line runs from the torso to the original hull. **Detach** returned the avatar to the deck with its original animation controller.','',
        '| Edition | Stage | Observed hold | Active sockets | Travel in 0.84 s |','| --- | --- | ---: | ---: | ---: |'])
    for label,d in editions.items():
        for k,stage in [('B','Booster'),('S','Ship')]:
            h=d['hold'][k]
            md.append(f"| {label} | {stage} | {h['observedHold']:.3f} s | {h['socketCount']} | {h['motionStuds']:.2f} studs |")
    md.extend(['','The separate return tests covered orbit, resetting on the transporter and leaving after the final catch. All six returned control to the same character without a remaining tether. Walking, jumping and idle playback used the default Roblox controller.','',
        '## Continuous runs','',
        '| Edition | Camera or rider | Frames | Average FPS | 95th percentile | Longest frame |','| --- | --- | ---: | ---: | ---: | ---: |'])
    for label,d in editions.items():
        for k,r in d['continuous'].items():
            role={'auto':'Automatic','B':'Booster ride','S':'Ship ride'}[k]
            md.append(f"| {label} | {role} | {r['frames']:,} | {r['timing']['fps']:.2f} | {r['timing']['p95Ms']} ms | {1000*r['maxDt']:.1f} ms |")
    md.extend(['',
        'Each run went from T−10 to +252 s without seeking, including the booster catch, loading, road transport, opposite approach and Ship catch. Full continuous runs preceded the last change to the independent city flight controls. A source comparison found only that module changed. Both final editions were then tested with those controls. Results are observations on one PC.','',
        'Six additional impact cases per edition covered both scrapes, two major strikes and two ground impacts. The live debris checks saw motion in all eight horizontal directions on the major strikes. No tested body was lost and reset cleared every free body. [Paired performance tests](Performance.md) and [recorded paths](Paths.html) are retained from the earlier debris build.','',
        '## Tower, transport and Starbase','',
        'In each edition the contact checks sampled the booster 243 times from +64 to +122 s, including the lift and transfer. The Ship checks used 90 samples from +232 to +252 s. The measured gaps describe alignment of the simulated anchors with the rails. They do not measure the real tower.','',
        'The [transporter](../../Transport/Guide.md) retained all 24 wheel banks and 96 tires after Blender and FBX reimport. All nine Starbase destinations loaded in both walking and flying views in Full. The avatar had ground support at every walking stop. The [field guide](OnBoard.html) includes the controls, lighting and night views.','',
        '## Local release and media','',
        f"Both editions share {len(rel['source'])} compiled scripts. Comparing each test file to its release accounted for the mute flag and renumbered instance references. The full Edit scene contains {data['editMode']['meshParts']:,} local mesh parts. The content archive contains {rel['content']['count']:,} checked files. Studio remains unpublished.",'',
        '| Studio recording | Seconds | Frames | Dimensions | Peak amplitude |','| --- | ---: | ---: | ---: | ---: |'])
    for k,v in data['video'].items():
        md.append(f"| [{k}]({k}.mp4) | {v['duration']:.2f} | {v['frames']:,} | {v['size'][0]} × {v['size'][1]} | {v['peak']:.3f} |")
    md.extend(['','The recordings use Studio client frames, captions and original effects. Decoding checked video frame counts, motion, audio length and peak levels. SHA-256 digests are recorded in the measurement file. The original impact films illustrate the earlier impact build.',''])
    return '\n'.join(md)

def main():
    d=rows('beforeV3/Validation')
    d.pop('fullSubsystemComparison',None)
    d['release']=rows('recovery/manifest')
    d['editMode']=rows('native_edit')
    d['checks']=dict(source='Unpublished Studio client on one PC. QA uses a local mute flag. Full continuous tests precede the last Places.luau fly-input change. Both editions were checked with the final inputs.',
        times='Seconds on the compressed mission clock. Attitude rotation and peak rates are degrees and degrees per second. Slot Z and stack drop are metres in the local dispenser frame.',
        controls='Space only in the simulation viewer. Walking uses Roblox controls and the native proximity prompt.',
        background='Original impact tests, transport, orbital geometry and magnetic model checks are retained as earlier subsystem tests.')
    d['editions']={'Full':build_edition(69,dict(auto=67,S=67,B=67),['B','lift','stairs']),
                   'Portable':build_edition(70,dict(auto=70),['B','lift'])}
    d['editions']['Full']['cityVisits']=city_capture(69)
    for ed in d['editions'].values():
        for k,count,span in [('B',243,[64,122]),('S',90,[232,252])]:
            assert ed['contact'][k]['samples']==count and ed['contact'][k]['timeRange']==span
    for fmt in ('blend','fbx'):
        pack=d['transportRoundTrip'][fmt]
        assert pack['wheelBanks']==24 and pack['vehicleTyres']==96
    d['video']={t:rows(t+'_meta') for t in ['Recovery','Deployment','Ride']}
    for name,val in d['video'].items():
        assert not val['blankViewportSeconds'] and not val['nearBlackSeconds'] and val['peak']<1
        assert val['sha256']==hashlib.sha256((rb/'Review'/(name+'.mp4')).read_bytes()).hexdigest()
    for ed in d['editions'].values():
        for name in ('4S.5','5B'):assert ed['impactRegression'][name]['nonemptyBins']==8
    val=json.dumps(d,indent=2,ensure_ascii=False,allow_nan=False)+'\n'
    assert not re.search(r"Users[\\/]|Players\.|Connected:|rbxassetid://",val,re.I)
    md=proof(d)
    (rb/'Validation.json').write_text(val,encoding='utf8')
    (rb/'Review/Checks.md').write_text(md,encoding='utf8')
    print('Release report saved',len(md),len(val))
if __name__=='__main__':main()
