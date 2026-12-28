from stress import load,read,w,s
import json,struct,numpy as np
def shots():
    report={}
    for ln in load(read(w/'snapshots.luau'),'shots').splitlines():
        if ln.startswith("SNAP"):
            _,mode,frame,dt=ln.split()
            rec=report[mode+'_'+frame]={'time':float(dt),'parts':[]}
        elif ln.startswith(("Shard","T2F_")):
            name,*p=ln.split(',')
            rec['parts'].append([name,*map(float,p)])
    (w/'shots.json').write_text(json.dumps(report,separators=(',',':')))
    return report
def stage(name):
    meta={r['name']:r for r in json.loads(read(s/'DF.json'))}
    def verts(n):
        info=meta[n]
        data=(s/'Flight16_Stack'/'DF'/(n+'.mesh')).read_bytes()
        nv,nf=struct.unpack_from('<II',data,17)
        pts=np.ndarray((nv,8),dtype='<f4',buffer=data,offset=25,strides=(40,4))[:,:3]
        return np.unique(pts,axis=0)/np.array(info['size'])
    library={n:verts(n) for n in meta}
    def ground(x,z):
        u=.83867057*x+.54463904*(z-117.25)
        v=.54463904*x-.83867057*(z-117.25)
        floor=-13.048*3.5
        h=floor*np.clip(np.maximum.reduce([np.abs(u)-157.5,v-143.5,-v-94.5])/42,0,1)
        h=np.where((u>157.5)&(u<385)&(v>80.5)&(v<129.5),(u-157.5)/227.5*floor,h)
        h=np.where(np.abs(v)<28.9,floor+np.maximum(0,4.24-.03*np.abs(u)),h)
        h=np.where((np.abs(v)<36.22)&(np.abs(u)<36.22),10.02,h)
        h=np.where(np.abs(x)+np.abs(z)<36.13,1.75,h)
        h=np.where(np.abs(x)+np.abs(z)<34.54,3.01,h)
        return h
    stats={}
    for tag in ['2_4','4_7','5_7']:
        chart={}
        for row in name[tag]['parts']:
            n=row[0]
            key=n if n.startswith('T2F_') else 'T2F_'+n.split('_')[0]
            if tag=='2_4' and n.startswith('T2F_') and n!='T2F_Mast08_0':continue
            if n=='T2F_Foot':continue
            c=np.array(row[1:4]);rot=np.array(row[4:13]).reshape((3,3));size=np.array(row[13:16])
            pts=(library[key]*size)@rot+c
            floor=ground(pts[:,0],pts[:,2])
            gap=(pts[:,1]-floor).min()
            chart[n]=float(gap)
        stats[tag]=chart
        for group in ['Shard','T2F_']:
            a=np.array([q for n,q in chart.items() if n.startswith(group)])
            print(tag,group,'ground gaps',np.round(np.percentile(a,[0,1,50,90,99,100]),3),'penetrating',len(a[a<-.25]),'positive',len(a[a>.25]))
    (w/'support_test.json').write_text(json.dumps(stats,indent=2))
if __name__=='__main__':stage(shots())
