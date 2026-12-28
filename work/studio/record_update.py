"""Film the game in a local, muted QA place. Only the Studio client viewport is recorded."""
from capture import Project, start, film, here
from mission_test import take, fire
from timing import Scene, pipe
from pathlib import Path
import citytest, rider_movie, ride_return, payload_cut, recovery_cut, math, sys, json, shutil, time
import numpy as np
from PIL import Image

def viewport(prefix):
    with Image.open(here/(prefix+'.png')) as img:
        raw=np.asarray(img.convert('L'))
        h,w=raw.shape
        middle=raw[h//4:h*3//4,w//5:w*4//5]
        print('Viewport',prefix,img.size,round(middle.std(),2),flush=True)
        assert middle.std()>3.6,'Studio client viewport did not render 3D geometry'

def retain(name,result):
    target=here/'f16_takes'
    target.mkdir(exist_ok=True)
    artifacts=result['media']['artifacts']
    for key,src in list(artifacts.items()):
        path=target/(name+'_'+key+Path(src).suffix)
        shutil.copyfile(src,path)
        artifacts[key]=str(path)
    (here/(name+'.json')).write_text(json.dumps(result,indent=1))

def verify(name,a,b):
    s=Scene(name,True)
    assert min(s.time)<=a+.051 and max(s.time)>=b-.051,(s.time[0],s.time[-1])
    assert s.size[0]>=1500 and s.size[1]>=720,s.size
    # Test the beginning, middle and end for a blank viewport.
    raw=pipe(['-i',s.url,'-an','-vf','fps=4,scale=90:42','-pix_fmt','gray','-f','rawvideo','-'])
    img=np.frombuffer(raw,dtype='uint8').reshape((-1,42,90))[:,8:-8,12:-12]
    missing=(img.std(axis=(1,2))<1.7)&(abs(img.mean(axis=(1,2))-26)<5)
    assert len(img)>7 and missing.sum()<2,(name,'No rendered viewport')
    print('OK',name,len(s.time),s.size,flush=True)

def record(c,n,tasks):
    start(c)
    assert c.exec('return (workspace:FindFirstChild("FlightPlayback") and game.ReplicatedStorage:FindFirstChild("SilentTest")) and "Ready" or "Not loaded"').strip()=='Ready'
    if 'exits' in tasks:
        ride_return.check(c,int(n))
    if 'stills' in tasks:
        take(c,'flight'+n+'/BTruck',"f('mode',8) f('angle',1) jump(164)",1.55)
        viewport('flight'+n+'/BTruck')
        citytest.visit(c,'flight'+n+'/City',range(1,10))
        viewport('flight'+n+'/CityG1')
        viewport('flight'+n+'/CityA1')
        fire(c,"f('mode',1) f('speed',1) f('seek',41.4)",4.8)
        c.exec("task.delay(.09,function() workspace.FlightPlayback.Director:Fire('walk') end)")
        time.sleep(1.27)
        take(c,'flight'+n+'/Aftermath',"f('view')",1.1)
        fire(c,"f('mode',8) jump(-8)",.58)
    if 'rider' in tasks:
        take(c,'flight'+n+'/CheckPad',"f('mode',8) f('angle',0) jump(-5)",.92)
        viewport('flight'+n+'/CheckPad')
        rider_movie.record(c)
        print('DONE rider',flush=True)
    for key,items in [('bay',payload_cut.seq),('main',recovery_cut.seq)]:
        for name,a,b,_ in items:
            if key not in tasks and name not in tasks:continue
            if name not in tasks and (here/(name+'.json')).is_file():
                try:verify(name,a,b)
                except (AssertionError,KeyError,FileNotFoundError,ValueError):pass
                else:continue
            begin=round(max(-10,a-.66),2)
            end=round(min(252,b+.42),2)
            speed=max(.5,math.ceil((end-begin)/26.55*100)/100)
            for attempt in range(2):
                result=film(c,name,8,begin,end,'Live',6 if key=='bay' else 0,speed)
                retain(name,result)
                try:verify(name,a,b)
                except AssertionError:
                    if attempt:raise
                    time.sleep(.55)
                else:break
        if key in tasks:print('DONE',key,flush=True)
    print('End of recording',flush=True)

if __name__=='__main__':
    n=sys.argv[1]
    assert n.isdigit() and int(n)>=69
    with Project('LocalRun'+n+'.rbxlx') as c:
        try:record(c,n,sys.argv[2:] or ['exits','stills','rider','bay','main'])
        finally:
            if 'Mode: Play' in c.status():c.play(False)
