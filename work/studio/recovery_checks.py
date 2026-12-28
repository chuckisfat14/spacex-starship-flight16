"""Create a clean QA register using existing Studio measurements. No account data or absolute paths."""
from place import *
from collections import Counter
import re,hashlib,math
def read(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def hold_results(n):
    results={}
    for k in 'BS':
        v=rows(f'hold{n}_{k}')
        assert v['native'] and v['key']=='E' and abs(v['hold']-.38)<.001
        vehicle='B23  /  Super Heavy' if k=='B' else 'S43  /  Starship'
        for state,action in (('before','Attach'),('after','Detach'),('restored','Attach')):
            assert {'E',action,vehicle}.issubset(v[state]),(n,k,state,v[state])
        assert v['cancelled'] and v['triggers']==2 and v['held'] and v['inFrame'] and v['sameTime']
        assert v['socketCount']==5 and v['motionStuds']>.008 and v['release'] and not v['heldAfterRelease']
        assert v['activeFirstFrame'] and v['simClock']==-10
        results[k]=v
    w=rows(f'stockTracks{n}')
    assert w['travelStuds']>2 and w['returnStuds']>2 and w['restored'] and w['sameController']
    assert w['inTether']==dict(waiting=True,state='Ragdoll',sockets=5)
    assert w['rig']=='R6' and w['activeMotors']>=6
    assert all(w['clips'][s] for s in ('idle','walking','jump','releasedIdle','releasedWalk','releasedJump'))
    assert w['defaultController'] and w['clips']['walking']['WalkAnim']==w['clips']['releasedWalk']['WalkAnim']
    for phase in ('idle','releasedIdle'):
        assert {'Animation1','Animation2'}.intersection(w['clips'][phase])
    for phase in ('jump','releasedJump'):
        assert {'Jumping','Freefall'}.issubset(w['states'][phase])
    for key in ('JumpAnim','FallAnim'):
        assert w['clips']['jump'][key]==w['clips']['releasedJump'][key]
    results['locomotion']=w
    return results
def paths(n,route):
    history=rows(f'walk{n}_{route}')
    data=history[-1]
    assert data['WalkQA']=='Passed' and data['WalkQARelease'] and data['WalkQAPrelaunch'] and data['WalkQANativeAttach']
    assert data['WalkQANativeShown']=='Attach'
    assert data['RiderSockets']==5 and data['RiderState']=='Ragdoll' and data['RiderRig']=='R6'
    assert data['WalkQARope']=='Black, original hull to torso' and not data['HasSuit']
    return {k:v for k,v in data.items() if k.startswith('WalkQA') or k in ('RiderRig','RiderSockets','RiderStage','RiderState','HasSuit','AvatarSource','RigType')}
def exits(n):
    samples=rows('return'+str(n))
    assert set(samples)=={'orbit','truckReset','postCatch'}
    for key,d in samples.items():
        assert d['rideSockets']==5 and d['rideState']=='Ragdoll'
        assert d['frame']==('Orbit' if key=='orbit' else 'Pad')
        assert d['returnState']=='Walk' and d['same'] and d['free'] and d['motors']>=6
        assert d['noSocket'] and d['noTether'] and d['distance']>2
        assert d['walk']['WalkAnim']==rows('stockTracks'+str(n))['clips']['walking']['WalkAnim']
        assert {'Animation1','Animation2'}.intersection(d['idle'])
    return samples
def continuous(n,stage):
    d=rows(f'continuous{n}_{stage}')
    assert not d['errors'] and d['start']==-10 and d['finish']>=251.98
    assert all(0<x<.002 for x in d['gaps'].values())
    if stage in ('B','S'):
        assert d['rider']==stage and d['maxLength']<9
    names=[b for a,b in d['transitions']]
    assert names.index('Super Heavy caught')<names.index('Leaving Pad 2')<names.index('Mega Bay 1')<names.index('Return from WNW')<names.index('Starship caught')<names.index('Double recovery complete')
    return {k:v for k,v in d.items() if k not in ('samples','regions','inputs','pair')}
def impacts(n):
    stats={}
    for spec in ['4S.5','5B','1B','1S','2S','3B']:
        data=rows(f'LocalRun{n}field{spec}')
        frames=data['frames']
        first=frames['burst']
        assert first['actual']>=15
        bins=[int(i) for i in first['spread']]
        lost=max(q['lost'] for q in frames.values())
        assert lost==0 and frames['reset']['actual']==0
        stats[spec]=dict(unanchoredAtBurst=first['actual'],velocityBins=bins,nonemptyBins=sum(int(s>0) for s in bins),peakFree=max(q['actual'] for q in frames.values()),maxRadialStuds=max(q['maxrad'] for q in frames.values()),lost=lost,unanchoredAfterReset=frames['reset']['actual'])
    return stats
def contact(n):
    c=rows('contact'+str(n))
    assert all(d['loaded']==d['total'] and d.get('active') for d in c['audio'].values())
    stats={}
    for key,m in c['match'].items():
        maximum=max(max(row[1:3]) for row in m)
        assert maximum<.002
        stats[key]=dict(samples=len(m),maxAnchorGapM=maximum,timeRange=[m[0][0],m[-1][0]],railRange=[min(row[3] for row in m),max(row[3] for row in m)])
    stats['soundSourcesSeconds']=c['resources']
    stats['audioChecks']=[{'time':float(t),'layers':data['total'],'loaded':data['loaded'],'audibleBeforeMute':[r[0] for r in data['active']]} for t,data in c['audio'].items()]
    return stats
def panels(n):
    out={}
    for key,a,b in [('open',False,False),('sensors',True,False),('map',False,True),('both',True,True),('lap',True,True),('occlude',False,False),('restore',True,True),('done',False,False)]:
        d=rows(f'inst{n}_{key}')
        assert (d['Instruments'],d['Map'])==(a,b),(key,d['Instruments'],d['Map'])
        out[key]=[d['Instruments'],d['Map']]
    return out

