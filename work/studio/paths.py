"""Prepare measured Studio samples for the offline path viewer."""
from tracks import *
labels={'1B':'Booster impact','1S':'Ship impact','4S':'Ship strike','5B':'Booster strike','2S':'Ship scrape','3B':'Booster scrape'}
def load_sample(spec):
    data=json.loads((folder/(spec+'.json')).read_text(encoding='utf-8'))
    binary=(folder/(spec+'.bin')).read_bytes()
    ints=np.frombuffer(binary,dtype='<i2')
    a=0
    full=data['bodies']
    assert full==specs[spec]==len(data['types'])
    rows=[]; times=[]
    origins=np.zeros((full,3))
    prev=0
    for i in range(data['frames']):
        t,n=map(int,ints[a:a+2]); a+=2
        assert n>=prev and (not times or times[-1]<t)
        pts=ints[a:a+n*3].reshape(n,3).astype(float)/4
        a+=n*3
        coords=np.full((full,3),np.nan);coords[:n]=pts
        origins[prev:n]=pts[prev:n]
        prev=n;rows.append(coords);times.append(t)
    assert prev==full and a==len(ints)
    P=np.array(rows)
    assert np.nanmin(P[:,:,1])>-66
    delta=(P-origins[None,:,:])/3.5
    r=np.nanmax(np.linalg.norm(delta[:,:,[0,2]],axis=2),axis=0)
    y=np.nanmax(delta[:,:,1],axis=0)
    lo=np.nanmin(P,axis=(0,1));hi=np.nanmax(P,axis=(0,1))
    kind=np.array(data['types'])
    vehicle=(kind==1);tower=(kind==2)
    towerCount=int(tower.sum())
    vehicleCount=int(vehicle.sum())
    print(spec,full,'main',vehicleCount,'tower',towerCount,'maxRise',round(y.max(),1),'maxSide',round(r.max(),1),'last',times[-1],'above grade',round(hi[1],1),flush=True)
    s=spec[0]=='1'
    if s: assert vehicleCount==(102 if spec[1]=='B' else 119) and towerCount==0
    elif spec[0] in '45': assert towerCount==289
    else: assert towerCount==1 and vehicleCount==0
    groups={}
    for tag,mask in [('all',kind>=0),('vehicle',vehicle),('tower',tower),('shards',~(vehicle|tower)),('large',vehicle|tower)]:
        if not mask.any(): continue
        groups[tag]=dict(count=int(mask.sum()),maxRadius=round(float(r[mask].max()),2),medianRadius=round(float(np.median(r[mask])),2),maxRise=round(float(y[mask].max()),2),
            beyond25m=int((r[mask]>25).sum()),beyond50m=int((r[mask]>50).sum()))
    info=dict(name=labels[spec],impact=data['impact'],samples=len(times),maxSampleGapMs=int(np.diff(times).max()),
        lastTime=times[-1],groups=groups,firstPositions=origins.mean(axis=0).round(2).tolist(),low=lo.tolist(),high=hi.tolist())
    return info,dict(**info,types=data['types'],raw=base64.b64encode(binary).decode())
def main():
    allData={}
    log={}
    for key in specs:log[key],allData[key]=load_sample(key)
    review=rb/'Review'
    (review/'Displacement.json').write_text(json.dumps(dict(notes=['Positions from a separate Studio playtest of the full edition. Frames sampled roughly every 0.1 seconds. Each trajectory starts when its assembly root first appears.',
        'maxRadius and medianRadius measure horizontal motion in metres from the first observed position of each body. maxRise is the greatest gain in height in metres. They are lower bounds on full travel.',
        'beyond25m and beyond50m count bodies whose horizontal motion exceeded the specified distance at least once. Tower refers to major tower members. Large includes tower members and vehicle panels and assemblies. Shards includes small fragments from either source.',
        'Bounds and initial mean position are Roblox XYZ in studs with Y up. Last time and maximum sample interval are milliseconds. These gameplay trials do not predict any real event.'],runs=log),indent=2)+'\n',encoding='utf8')
    html=(p/'viewer.html').read_text('utf8')
    (review/'Paths.html').write_text(html.replace('__TRAJECTORIES__',json.dumps(allData,separators=(',',':'))),encoding='utf8')
if __name__=='__main__':main()

