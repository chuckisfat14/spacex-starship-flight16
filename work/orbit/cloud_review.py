"""Check the North Pacific swath join in the orbiting camera's original framing."""
import review,terrain
from check import getcurve
from review import *
import hashlib
target=Q/'swath'
target.mkdir(exist_ok=True)
def preview():
    review.w=1920
    review.h=903
    stamp=163.5
    f=pose(float(getcurve('lap')(stamp)),True,float(getcurve('heights')(stamp)))
    im=Image.fromarray(review.earth(f))
    return im.crop((1260,490,1920,820))
if __name__=='__main__':
    base=target/'original'
    base.mkdir(exist_ok=True)
    registration=terrain.swath
    def version(folder,corrected):
        terrain.cache=folder
        terrain.swath=registration if corrected else lambda _,alpha,*rest:alpha
        tile(14)
        quantize(14,'high')
        quantize(14,'low')
        terrain.cache=cache
        for k in ['T','C']:
            dest=planet(14,k)
            terrain.cache=folder
            dest[:]=terrain.read(14,k)
            terrain.cache=cache
        return preview()
    previous=version(base,False)
    now=version(target,True)
    assert previous.tobytes()!=now.tobytes()
    sheet=Image.new('RGB',(660,660))
    sheet.paste(previous,(0,0))
    sheet.paste(now,(0,330))
    sheet.save(target/'review.png')
