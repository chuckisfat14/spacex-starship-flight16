"""Summarise measurements from final F5 playtests, the two releases and the local archive."""
from place import *
import hashlib
from performance import labels,builds
def digest(path):
    with path.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def verify(b):
    c=rows(b+'city')
    v=c['views']
    stops=[]
    assert 'F16 FAILED' not in c['log']
    for i in range(1,10):
        g,a=v[f'G{i}'],v[f'A{i}']
        assert g['place']==a['place'] and g['state']=='Walk' and a['state']=='Fly' and g['support']!='Air'
        for q in (a,g):
            assert q['Status']=='Ready' and sum(q[f'LOD{j}'] for j in range(3))==16
        stops.append(dict(name=g['place'],floor=g['support'],avatarXYZ=g['avatar'],flyCamera=a['eye'],districtsByLod=[a[f'LOD{j}'] for j in range(3)]))
    pad=v['G1']
    assert pad['stackCount']==110 and pad['models'][0]==pad['models'][1]>0
    rev=rows(b+'review')
    assert rev['End']['releaseParts']==1 and rev['Scenes']['State']=='Menu' 
    assert rev['Over']['cam']=='Overhead' and rev['ChaseS']['cam']==rev['ChaseB']['cam']=='Chase'
    assert rev['Auth']['DebrisMode']=='Authored' and rev['Live']['DebrisMode']=='Live'
    assert rev['RGround']['floor']!='Air' and rev['RFly']['State']=='Fly' and rev['TP']['Location']=='Tower wreckage'
    assert rev['Freeze']['State']=='Paused' and rev['Twist']['Collapse'] 
    assert abs(rev['End']['gravity']-196.2)<.1
    assert len(rev['Twist']['sound'])==9 and min(rev['Twist']['sound'].values())>0
    log=(p/(b+'review.log')).read_text('utf8')+'\n'+c['start']
    controls=dict(loadedSoundDurationSeconds=rev['Twist']['sound'],menu=True,groundShortcuts=True,overhead=True,panelChase=['S','B'],pause=True,speedChange=True,
        scriptedMode=True,returnToLive=True,boosterWreck=rev['RFly']['Location'],walkableWreck=rev['RGround']['floor'],
        towerWreck=rev['TP']['Location'],gravityAfterReset=round(rev['End']['gravity'],3))
    trip=rows(b+'journey')
    sm=trip.pop('samples')
    end=sm[-1]
    assert all(x['tower']==sm[0]['tower']>0 and x['city']=='Ready' and x['expired']==0 for x in sm)
    assert end['launched']==965 and end['travelling']==0 and end['phase']=='Complete'
    assert abs(trip['replay']['ship']-266)<.01 and abs(trip['replay']['booster']-12.95)<.01 
    assert abs(trip['replay']['gravity']-196.2)<.01 and trip['replay']['roots']==1
    assert all(t in trip['states'] for t in ('Hot staging','Stage separation','All engines off','Ship impact','Booster impact'))
    trip.update(finalSample=end,observations=len(sm),observedTowerStayedIntact=True,cityReadyThroughout=True)
    trip['states']=list(dict.fromkeys(x['phase'] for x in sm))
    trip['cues']=sorted(trip['cues'])
    trip['replay']['rootsNote']='The single permanent object is the backup ground.'
    city=dict(positions=stops,materialsLoaded=pad['models'][0],materialsExpected=pad['models'][1],stackColliders=pad['stackCount'],
              sampleReadinessSeconds=round(float(log.split('F16 READY ')[1].split()[1]),2))
    paths={}
    for spec,m in [('1B',1),('1S',7),('4S.5',4),('5B',5),('2S',2),('3B',3)]:
        a=rows(b+'field'+spec)
        f=a['frames']
        burst=f['burst']
        assert burst['actual']>0 and burst['spun']>0
        if m not in (2,3): assert min(burst['spread'])>0
        assert f['reset']['all']==0 and f['walk']['actual']==0 and abs(f['reset']['g']-196.2)<.1
        bad=sum(t['lost'] for t in f.values())
        assert bad==0,(b,m,bad)
        res=dict(timeOfImpact=a['impact'],initialSpeedFactor=a['speed'],secondsAfterContact=burst['t'],
            measuredFreeBodies=burst['actual'],spinningBodies=burst['spun'],velocityBins=burst['spread'],
            boundsAtBurst=burst['bounds'],belowGradeLimit=bad,observedPeak=max((t.get('kin') or {}).get('Peak',0) for t in f.values()),
            restingAndPausedInExplore=f['walk']['rest'],resetFreeBodies=f['reset']['actual'],resetGravity=f['reset']['g'],highestCentreAtReview=f['walk']['ymax'],maxRiseStuds=max((t.get('kin') or {}).get('PeakRise',0) for t in f.values()))
        if 'frozen' in f:
            assert f['frozen']['actual']==f['pause']['actual']==0
            assert f['frozen']['bounds']==f['pause']['bounds']
            assert f['quarter']['actual']>0 and abs(f['quarter']['g']-34.335/16)<.01
            res['slowMotion']=dict(heldObjects=f['frozen']['all'],heldBoundsUnchanged=True,
                      movingAtQuarterSpeed=f['quarter']['actual'],quarterSpeedGravity=f['quarter']['g'])
        if m in (2,3,4,5):
            tower=rows(b+'_Live'+str(m)+('_R1' if m in (4,5) else ''))['tower']
            assert tower['Collapse']==(m in (4,5))
            assert tower['Displaced']==(289 if m in (4,5) else 1)
            assert tower['Fragments']==(244 if m in (4,5) else 25)
            res['towerContact']={k:val for k,val in tower.items() if k not in ('Settled','TornEdges')}
        paths[labels[m]]=res
        print(builds[b],labels[m],burst['t'],burst['actual'],burst['spun'],burst['spread'])
    spike=rows(b+'stress')
    assert spike['correctedVy']<=72 and spike['correctedSpin']<=52 and spike['positionRise']<175 and spike['endY']<108
    assert spike['afterReset']==1 and spike['terminated']==0 and spike['contactsLimited']>0
    spike['note']='Abnormal upward velocity and angular impulse injected into one falling body only in a separate test. The intervention count covers every capped impulse in that interval across the entire debris field.'
    return dict(controls=controls,fullPlayback=trip,locations=city,liveMotion=paths,injectedImpulse=spike)
def main():
    tests={edition:verify(b) for b,edition in builds.items()}
    manifest=rows("release")
    for key in ['local','portable']:
        cfg=manifest[key]
        assert digest(rb/cfg['filename'])==cfg['sha256']
    assert digest(rb/'Flight16_Stack.zip')==manifest['content']['sha256']
    clips={}
    for key in ['Flight16','Debris']:
        x=rows(key+'_meta')
        path=rb/'Review'/(key+'.mp4')
        assert path.stat().st_size==x['bytes'] and not x['errors']
        clips[key]={**x,'sha256':digest(path)}
    obj=dict(release=manifest,notes=[
        'Local, unpublished Roblox Studio Play tests. The test copies suppress sound output and use the release scripts. The ready time is a single run.',
        'The uninterrupted flight starts at T-10 s. The two shutdowns, ballistic paths and destructive impacts are fictional game sequences.',
        'Live motion tests start before the selected contact on separate runs. Direct jumps past a previous crash do not re-simulate that earlier event. A second crash can occur in a later sample.',
        'Positions, rise and range use studs. Max range is the largest horizontal displacement of a body from its own launch point. Bounds are min and max X, Y and Z in that order.',
        'Velocity bins use signs of X, Y, Z in order +++, -++, ++-, -+-, +-+, --+, +--, ---. Bodies must exceed 8 studs/s horizontally and 1 stud/s vertically in scene time. Spinning means over 0.2 rad/s in real time.',
        'The below-grade count checks sampled body centres below Y = -66 studs. The backup grade at about -45.7 studs covers the launch complex. Reset and Explore intentionally anchor moving bodies.',
        'The separate performance runs use 9.8 seconds after contact or 7 seconds for small scrapes. Frame_times.csv contains every interval used. Authored is the Choreographed setting.',
        'The motion and timing runs are independent. The instantaneous number of free bodies may differ from the last periodic count. Tower contact test results exclude the fixed foundation.'
    ],tests=tests,performance=rows('metrics'),video=clips)
    if (p/'native_edit.json').exists(): obj['editMode']=rows('native_edit')
    (rb/'Validation.json').write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
if __name__=='__main__':main()

