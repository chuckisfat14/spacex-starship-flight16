from stress import *
from collections import OrderedDict
import json,numpy as np
def bake():
    raw=load(read(w/'bake.luau'),'bake')
    events={}
    samples={}
    for ln in raw.splitlines():
        if ln.startswith('EVENT'):
            _,mode,t,cell,region,member,speed,count,chips,end,start,last,fps=ln.split('\t')
            entry=events[mode]={'time':float(t),'cell':cell,'region':region,'member':member,'speedMps':float(speed),'released':int(count),'chips':int(chips),'duration':float(end)-float(t),'impactFrame':int(start),'last':int(last),'fps':int(fps),'rows':{}}
            entry['rims']={}
        elif ln.startswith('RIM'):
            _,name,key,x,y,z,birth=ln.split('\t')
            entry['rims'][name]=dict(id=key,extents=list(map(float,[x,y,z])),birth=float(birth))
        elif ln.startswith('BODY'):
            _,name,key,*info=ln.split('\t')
            x,y,z,birth,release,hit,end=map(float,info)
            entry['rows'][name]=dict(id=key,extents=[x,y,z],birth=birth,release=release,hit=hit,end=end)
        elif ln.startswith(('M,','C,','V,')):
            kind,frame,name,*pose=ln.split(',')
            if kind=='C':entry['position']=list(map(float,pose[:3]))
            else:
                k=mode+'|'+name
                if k not in samples:samples[k]=[]
                samples[k].append(list(map(float,[frame,*pose])))
    for mode,r in events.items():
        for name,info in r['rows'].items():
            k=mode+'|'+name
            assert len(samples[k])>1,k
            ids=np.array(samples[k])[:,0]
            assert np.abs(np.diff(ids)-1).max()<1e-8
        print('Case',mode,r['cell'],len(r['rows']),'bodies',sum(len(v) for k,v in samples.items() if k.startswith(mode+'|')),'poses')
    np.savez_compressed(w/'motion.npz',**{k:np.array(v,dtype='f') for k,v in samples.items()})
    (w/'motion.json').write_text(json.dumps(events,indent=1),encoding='utf8')
if __name__=='__main__':bake()
