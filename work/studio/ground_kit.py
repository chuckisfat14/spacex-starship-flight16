"""Windblown Boca Chica ground textures, clipped city overlays and native shore patches."""
from mission_kit import *
from soil_probe import readcity,read_mesh
from collections import Counter
from PIL import ImageDraw
from scipy import ndimage as ndi
import time
matlist=['Dune','Prairie','Scrubland','Lawn','Fill','Shell','Apron','Road']
matgrid={0:'Apron',1:'Apron',2:'Road',3:'Shell',4:'Fill',43:'Shell',45:'Prairie',46:'Shell',48:'Road',50:'Lawn'}
colours=[(193,176,143),(144,137,85),(92,98,57),(130,143,84),(183,148,111),(172,163,139),(181,177,167),(82,85,86)]
repeat=[7.31,6.7,6.3,6.15,9.16,6.25,6.31,6.73]
folderG=stage/'Ground'
folderG.mkdir(exist_ok=True)
def make_tiles():
    rng=np.random.default_rng(1602)
    n=1024
    y,x=np.mgrid[0:n,0:n].astype('f')/n
    def field(f):
        a=rng.standard_normal((f,f),dtype='f')
        z=ndi.map_coordinates(a,(y*f,x*f),order=3,mode='grid-wrap')
        return z/z.std()
    def grain(num):
        return rng.standard_normal((num,num),dtype='f')
    def blur(a,r):
        return gaussian_filter(a,r,mode='wrap')
    def line(f,x,width):
        return np.clip((width-np.abs((x*f+.5)%1-.5))*n/f,0,1)
    def fragments(count,scale,palette,grass=False):
        # Alpha masks wrap at edges and are rendered at 2x resolution.
        k=2
        m=n*k
        canvas=Image.new('RGBA',(m,m))
        path=ImageDraw.Draw(canvas)
        points=rng.random((count,5))
        for j,(u,v,s,d,q) in enumerate(points.tolist()):
            xx=u*m;yy=v*m
            t=d*pi*2
            if grass:t=t*.75+.86*sin((u*3+v*4)*pi*2)
            l=scale*(.21+s*s*.84)*k
            ca=cos(t);sa=sin(t)
            if grass:
                w=k*(.37+1.07*q)
                points2=((0,-w*.8),(l*.58,-w*.65),(l,w*(q*3-1)),(l*.42,w*.81),(0,w*.77))
            else:
                w=l*(.3+.61*q)
                points2=((-.48*l,-.1*w),(-.29*l,-.41*w),(.13*l,-.51*w),(.47*l,-.25*w),(.35*l,.28*w),(-.14*l,.49*w))
            color=palette[j%len(palette)]
            coords=[(xx+a*ca-b*sa,yy+a*sa+b*ca) for a,b in points2]
            for ux in ([0,m] if xx<l+2*k else [0,-m] if xx>m-l-2*k else [0]):
                for vy in ([0,m] if yy<l+2*k else [0,-m] if yy>m-l-2*k else [0]):
                    path.polygon([(a+ux,b+vy) for a,b in coords],fill=color)
        raw=np.array(canvas.resize((n,n),Image.Resampling.LANCZOS)).astype('f')
        return raw[:,:,:3],raw[:,:,3]/255
    for typ,base in zip(matlist,colours):
        coarse=field(4);middle=field(19);detail=field(73);micro=field(275);fine=grain(n)
        tone=coarse*3.5+middle*3.7+detail*3.1+micro*3.4+fine*6.3
        rgb=np.array(base,'f')+tone[...,None]
        relief=(.09*detail+.131*micro+.094*fine).astype('f')
        rough=.84+.025*micro+.029*fine
        if typ in ('Prairie','Lawn','Scrubland'):
            dead=typ=='Prairie'
            green=typ=='Scrubland'
            warm=field(11)+middle*.42
            rgb+=warm[...,None]*[9,4,3]
            pile=np.zeros_like(fine)
            for k,(count,l,bright) in enumerate(((131000,6,-32),(99000,8,-2),(59000,11,30),(16500,18,48))):
                b=np.array(base)+bright
                palette=[tuple(np.clip(b+v,0,255).tolist()) for v in ((8,4,9),(-17,-7,-25),(23,16,6),(3,8,-17),(27,6,7))]
                color,alpha=fragments(count,l*(.63 if typ=='Lawn' else 1),palette,True)
                confidence=np.clip(.82-.14*coarse-.11*warm,.16,1)
                dep=blur(np.roll(alpha,(2,1),axis=(0,1)),1.08)
                rgb=rgb*(1-.23*dep[...,None])
                blend=alpha*confidence
                rgb+=blend[...,None]*(color-rgb)
                pile+=(alpha-.68*dep)*(.88+k*.17)
            rgb+=(tone*.67)[...,None]
            rgb+=np.array([11,10,6] if dead else [7,9,4])
            relief+=.62*blur(pile,.46)+.37*micro+.18*detail
            rough+=pile*.023
            if green:rgb+=np.array([-4,-4,-5])
        else:
            edge=(typ=='Road')
            slab=(typ=='Apron')
            shell=typ=='Shell'
            clay=typ=='Fill'
            if slab:
                # Fine broom marks and pale mineral wash. Pad expansion
                # joints are separate geometry in the original apron.
                rgb+=(2.37*field(13)+2.9*field(41)+1.05*np.sin(y*2*pi*264))[...,None]
                rgb+=rng.standard_normal((n,1,1),dtype='f')*1.76
                relief+=rng.standard_normal((n,1),dtype='f')*.048
                rough-=.068
            if not slab and not edge:
                xw=x+.019*field(3)+.004*middle
                wave=np.sin((y*34+x*7+.21*coarse+.051*middle)*2*pi)
                level=4 if clay else 2.5
                rgb+=(level*wave+1.6*coarse+detail*1.85)[...,None]
                relief+=.19*wave
                if clay:
                    stamp=np.clip(.6+.34*coarse+.28*middle,0,1)
                    track=line(3,xw,.091)*stamp
                    block=line(124,y+.036*np.abs(((xw*3+.5)%1)-.5),.223)*track
                    relief-=track*.32+block*.29
                    rgb-=(track*5+block*8)[...,None]
            else:rgb+=micro[...,None]*2.0
            for count,l in ([(68000,3.84),(8500,8.4),(975,13.8)] if shell else
                    [(105000,3.49),(3200,5.33)] if edge else
                    [(22000,2.7),(347,6.4)] if slab else
                    [(36000,3.21),(5407,5.09),(218,12.76)]):
                palette=[tuple(int(j) for j in np.clip(np.array(base)+i,0,255)) for i in (-39,-55,31,50,-21,19)]
                color,a=fragments(count,l,palette)
                border=blur(np.roll(a,(1,1),axis=(0,1)),.91)
                strength=.43 if slab else .68 if edge else .91
                rgb+=((color-rgb)*a[...,None]-(border*(17 if edge else 25))[...,None])*strength
                relief+=a*(.34 if slab else .79 if shell else .58)
                rough-=a*.055
            if edge or shell:rgb+=10
            if not slab and not edge:
                color,a=fragments(2301,9.4,[(157,126,74),(198,177,129),(119,101,63)],True)
                rgb+=(color-rgb)*a[...,None]*.67
                relief+=.36*a
        h=blur(relief,.51)
        dx=np.roll(h,-1,1)-np.roll(h,1,1)
        dy=np.roll(h,-1,0)-np.roll(h,1,0)
        nrm=np.stack((-dx,dy,np.ones_like(dx)*1.27),2)
        nrm=nrm/np.linalg.norm(nrm,axis=2)[...,None]
        # Small-scale occlusion, also visible with the non-beta texture path.
        occlusion=np.minimum(0,h-blur(h,3.65))
        rgb+=np.clip(occlusion[...,None]*31,-27,0)
        rgb+=np.clip((-dx*.62+dy*.49)[...,None]*16,-16,16)
        for suf,arr in [('BaseColor',rgb),('Normal',(nrm+1)*127.5),('Roughness',rough*255)]:
            Image.fromarray(np.clip(np.rint(arr),0,255).astype('u1')).save(folderG/(typ+'_'+suf+'.png'),compress_level=3)
        print('tile',typ,np.round(rgb.mean(axis=(0,1)),2),flush=True)
if __name__=='__main__' and 'tiles' in sys.argv:make_tiles()

def ground_bundle(portable):
    key='Banks' if portable else 'Coast'
    folder2=folderG/key
    lots=(folder2/'lots.json').read_text()
    data=[item('StringValue','Lots',txt('Value',lots)),meshes('GroundSeeds'),imgblob('Tips',folderG/'Tip.png'),imgblob('Stone',folderG/'Stone.png')]
    for mat in matlist:
        for ch in ('BaseColor','Normal','Roughness'):
            size=(1024 if mat in ('Lawn','Prairie','Dune','Fill','Shell','Road') else 512) if ch=='BaseColor' else (512 if ch=='Normal' else 256)
            if portable:size=min(size,512 if ch=='BaseColor' else 256)
            name=mat+'_'+ch
            data.append(imgblob(name,folderG/(name+'.png'),size))
    for row in json.loads(lots):data.append(packing.blob(row[0],(folder2/row[0]).read_bytes()))
    for path in sorted(folder2.glob('G????')):data.append(packing.blob(path.name,path.read_bytes()))
    return folder('GroundPackets',''.join(data))

