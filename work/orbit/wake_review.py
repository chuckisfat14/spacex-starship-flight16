"""Inspect the projected edge of the actual local plasma material in each camera."""
from check import getcurve
from review import *
import sys
def project(rim=63,t=184.937,ex=False):
    phase=float(getcurve('lap')(t))
    f=pose(phase,ex,float(getcurve('heights')(t)))
    raw=zstd.ZstdDecompressor().decompress((cache/'Heat.zst').read_bytes())
    heat=np.frombuffer(raw,dtype='u1').reshape(512,512,4)[256:,:,:]/255.
    v,u=np.indices(heat.shape[:2],dtype='f8')
    v/=255
    u/=511
    y=154-u*227
    aft=1-ramp(y,8,56)
    swell=.3+.7*ramp(u,0,.48)
    x=16.53+2.5*u+aft*8.7+v*12*swell+v*v*4
    x+=(rim*(1+.65*v))*np.maximum(0.,u-.56)*ramp(u,.56,.617)
    z=8-v*(38+u*24)-(.11 if rim else .22)*np.maximum(-y,0)
    eye=np.array(f['eye'])
    camera=np.array(f['C'])
    W,H=1080,540
    im=np.zeros((W*H,3))
    for side in ([-1,1] if ex else [-1]):
        for delay in [0,.5]:
            run=(t*2.21+delay+.16*side)%1
            a=np.sin(np.pi*run)**2*.94
            if a<.00001: continue
            pos=np.stack([x*side,y,z],axis=2)+np.array([side*1.65*run,-26*run,-12*run])
            d=(pos-eye)@camera.T
            xy=((d[:,:,:2]/d[:,:,2:]*[1,-1])*(H/2/np.tan(rad(f['view']*.5)))+[W*.5,H*.5])
            q=np.rint(xy).astype('i')
            mask=(d[:,:,2]>1)&(q[:,:,0]>=0)&(q[:,:,0]<W)&(q[:,:,1]>=0)&(q[:,:,1]<H)
            rgb=(heat[:,:,:3]*heat[:,:,3:])[mask]*a
            idx=q[:,:,1][mask]*W+q[:,:,0][mask]
            cover=np.zeros((W*H,3))
            np.maximum.at(cover,idx,rgb)
            im+=cover
    img=Image.fromarray(np.uint8(np.clip(gaussian_filter(im.reshape(H,W,3),(.5,.5,0))*255,0,255)))
    if ex:return img.crop((156,116,704,516))
    return img.crop((478,0,752,220)).resize((548,440))
if __name__=='__main__':
    fits=[0,35,63]
    page=Image.new('RGB',(548*len(fits),840))
    for i,r in enumerate(fits):
        page.paste(project(r),(548*i,0))
        page.paste(project(r,ex=True),(548*i,440))
    page.save(Q/'curtain.png')
