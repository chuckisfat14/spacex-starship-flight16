from timing import *
from sheets import sheet,Image
import shutil
takes=p/'f16_takes'
takes.mkdir(exist_ok=True)
def archive(label):
    data=rows(label)
    for k,v in list(data['media']['artifacts'].items()):
        dest=takes/(label+'_'+k+Path(v).suffix)
        if str(dest)==v:continue
        shutil.copyfile(v,dest)
        assert dest.stat().st_size==Path(v).stat().st_size
        data['media']['artifacts'][k]=str(dest)
    (p/(label+'.json')).write_text(json.dumps(data,indent=1))
def preview(name,times=None):
    s=Scene(name,not (p/(name+'_sync.json')).exists())
    if times is None:times=np.linspace(s.time[0]+1.0,s.time[-1]-.93,4)
    files=[]
    for t,i in zip(times,s.getids(np.array(times))):
        f=takes/(name+'_%.1fs.png'%t)
        src=pipe(['-ss',s.stamps[i],'-i',s.url,'-map','0:v:0','-an','-frames:v','1','-vf','scale=430:200','-pix_fmt','rgb24','-f','rawvideo','-'])
        im=Image.frombytes('RGB',(430,200),src)
        im.save(f)
        files.append(f)
    return files
if __name__=='__main__':
    files=[]
    for label in sys.argv[1:]:
        if label.startswith(('Hero','Horizon','CloudCheck')): archive(label)
        files+=preview(label)
    sheet(files,p/'takeCheck.png',4,282)
