"""Keep every uninterrupted measurement. Complete only unfinished windows."""
from bench import *
from pathlib import Path
def usable(a,r):
    base=a.split('_')[0]
    m=int(base[-1]); mode=base[:-1]
    if r.get("mode")!=m or r.get("selected")!=mode:return False
    limit=7000 if m in (2,3) else 9800
    last=-10000; span=0; f=r.get('frames',[])
    if not f or f[0][0]>=0:return False
    for t,ms in f:
        if t<=last:return False
        if last>=-2000 and abs(t-last-min(100,ms))>4:return False
        last=t
        if t>=limit:break
        if t>=0:span+=ms
    if last<limit or abs(span-limit)>125: return False
    metrics=r['analysis']
    if mode=='Live':
        expected={1:486,7:479,4:1012,5:1019,2:26,3:26}
        if metrics.get('Flights')!=expected[m] or metrics.get('Expired',0)>0:return False
    if mode=='Authored' and metrics.get('Peak',0):return False
    return True
def required(parts):
    todo=[]
    for a in parts:
        path=here/("LocalRun30_"+a+".json")
        if path.is_file() and usable(a,json.loads(path.read_text())): continue
        todo.append(a)
        if path.exists():
            fn=here/("Incomplete30_"+a+".json")
            if not fn.exists():fn.write_bytes(path.read_bytes())
    return todo
def main(parts):
    name="LocalRun30"
    todo=required(parts)
    print("Pending",todo,flush=True)
    if not todo:return
    with Project(name+'.rbxlx') as c:
        try:
            start(c)
            for a in todo:
                base=a.split('_')[0]
                for i in range(3):
                    c.exec("local b=workspace.FlightPlayback.Director b:Fire('speed',1) return 'normal'")
                    report=measure(c,int(base[-1]),base[:-1])
                    report['analysis']=analyze(report)
                    if usable(a,report):break
                    print('Discarded interrupted window',a,report.get('elapsed'),flush=True)
                    time.sleep(.8)
                else:raise ValueError("No uninterrupted trial for "+a)
                path=here/(name+'_'+a+'.json')
                path.write_text(json.dumps(report))
                print("Complete",a,report['analysis']['all'],flush=True)
        finally:c.play(False)
if __name__=='__main__':main(sys.argv[1:])
