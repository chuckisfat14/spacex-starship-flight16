"""Sea oats, salt grasses and sandy hummocks. Scatter is constrained to the low coastal flats in the two impact views."""
from place import *
from PIL import Image
import random,math
from math import sin,cos,pi,hypot
rng=random.Random(53988)
r=rng.random
u=rng.uniform
pick=rng.choice
land=np.load(p/'classes.npy')
v2=b'version 2.00\n'
# Each strip runs in V from sunlit tip to green-brown interior.
tints=[
 ((212,188,124),(77,65,35)),((169,160,88),(62,54,26)),((185,174,111),(81,64,39)),((152,161,102),(58,66,35)),
 ((149,154,89),(49,54,33)),((137,138,71),(41,44,22)),((112,121,70),(36,46,30)),((143,146,83),(44,53,32)),
 ((113,129,78),(52,56,30)),((197,182,142),(104,91,65)),((183,157,124),(93,76,52)),((204,183,148),(123,100,63)),
 ((167,155,122),(77,63,47)),((226,207,169),(127,111,80)),((204,184,143),(102,86,66)),((114,109,71),(52,44,28))]
n=256
y,x=np.indices((n,n))
sl=np.asarray(tints)[x//16].astype('f')
v=(y/n)**.923
tx=sl[:,:,0]*(1-v[:,:,None])+sl[:,:,1]*v[:,:,None]
a=np.random.default_rng(8441)
tx+=a.normal(0,5,(n,n,1))+a.normal(0,3,(1,n,1))+np.sin(x*.8+y*.008)[:,:,None]*3.8
Image.fromarray(np.uint8(tx)).save(lib/'Coast'/'Scrub.png')
dst=lib/'Scrub'
dst.mkdir(exist_ok=True)
met=[]
def flat_ok(x,y,limit):
    return hypot(x-limit[0],y-limit[1])>10 and y< -390 and (x<491 or hypot(x-479.44,y+1553.24)<119)
def ground(x,y):
    return land[round((5000-y)/10-.5),round((11000+x)/10-.5)]
class Patch:
    def __init__(self):self.v=[];self.t=[]
    def point(self,xyz,strip,w,t,no=(0,0,1)):
        x,y,z=xyz
        self.v.append([x,z-13.046,-y,no[0],no[2],-no[1],(strip+.5+w*.34)/16,.05+.9*t])
        return len(self.v)-1
    def rock(self,x,y,z,r0,h0,col,n):
        phase=u(0,2*pi);f=u(.62,1.14)
        top=self.point((x+u(-.28,.28)*r0,y+u(-.23,.26)*r0,z+h0),col,0,u(.1,.35))
        rim=[];base=[]
        for j in range(n):
            t=phase+(2*pi*j+u(-.63,.63))/n
            a,b=cos(t),sin(t)
            w=r0*u(.6,1.17)
            rim.append(self.point((x+w*.89*a,y+w*.89*f*b,z+h0*u(.42,.81)),col,u(-1,1),u(.21,.66),(.65*a,.65*b,.76)))
            base.append(self.point((x+w*a,y+w*f*b,z-.018),col,u(-1,1),.965,(.84*a,.84*b,.54)))
        for j in range(n):
            i=(j+1)%n
            self.t.extend([(top,rim[j],rim[i]),(rim[j],base[j],rim[i]),(rim[i],base[j],base[i])])
    def leaf(self,x,y,z,theta,L,H,w,col,hinge):
        co,si=cos(theta),sin(theta)
        dx,dy=si*w,-co*w
        pt=self.point
        normal=(co*.54,si*.54,.842)
        tip=pt((x+co*L+.139*H,y+si*L+.044*H,z+H),col,u(-1,1),u(.028,.21),(.1,.1,.99))
        a=pt((x-dx,y-dy,z),col,-.82,.99,normal)
        b=pt((x+dx,y+dy,z),col,.82,.99,normal)
        if hinge:
            tx=x+.392*co*L+.06*H
            ty=y+.392*si*L
            tz=z+H*.786
            c=pt((tx-dx*.55,ty-dy*.55,tz),col,-.41,.42,normal)
            d=pt((tx+dx*.55,ty+dy*.55,tz),col,.41,.42,normal)
            self.t.extend(((b,a,d),(a,c,d),(c,tip,d),(d,a,b),(d,c,a),(d,tip,c)))
        else:self.t.extend(((b,a,tip),(tip,a,b)))
    def tuft(self,x,y,scale,seed):
        strip=pick([1,3,5,6,7,8,3,1] if seed else [0,0,1,2,3,4])
        n=rng.randrange(5,10)
        h=u(.49,.91)*scale
        for j in range(n):
            theta=j*2.4+u(-.27,.27)
            ls=u(.06,.54)
            a=u(.064,.194)*scale
            self.leaf(x+a*cos(theta),y+a*sin(theta),-.055,theta,ls*scale,h*u(.82,1.17)*(1-.736*ls),u(.04,.109)*scale,strip if r()<.7 else pick([2,4,5,7]),ls>.28 and r()<.44)
        if seed and r()<.39:
            t=u(0,2*pi)
            self.leaf(x,y,-.04,t,.09,h*1.42,.019,2,False)
            self.leaf(x+.09*cos(t)+h*.128,y+.09*sin(t)+.041*h,h*.995,t,.137,.219,.036,0,False)
    def shrub(self,x,y,s):
        a=u(.61,.91)*s
        for k in range(rng.randrange(2,6)):
            ang=k*2.4
            dx,dy=x+cos(ang)*s*.36,y+sin(ang)*s*.36
            b=pick([6,7,4,8,15])
            h=u(.39,.95)*s
            if k==0:h+=s*.25
            self.rock(dx,dy,-.09,a,h,b,6)
            for j in range(9):
                t=j*2.4+ang
                rr=u(.15,.76)*a
                self.leaf(dx+rr*cos(t),dy+rr*sin(t),.36*h,t,u(.18,.49)*s,u(.22,.73)*h,.16*s,pick([b,b,3,6,8]),False)
    def save(self,region):
        if not self.v:return
        a=np.array(self.v,dtype='<f4')
        a[:,:3]*=3.5
        lo=a[:,:3].min(0);hi=a[:,:3].max(0)
        c=(hi+lo)/2
        a[:,:3]-=c
        a[:,3:6]/=np.linalg.norm(a[:,3:6],axis=1,keepdims=True)
        faces=np.array(self.t,dtype='<u4')
        assert len(faces)<12000 and faces.max()<len(a) and a[:,6:].min()>=0 and a[:,6:].max()<=1
        v=a[:,:3][faces]
        area=np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1)
        assert area.min()>1e-6
        arr=np.ones((len(a),40),'u1')*255
        arr[:,:32]=a.view('u1')
        arr[:,32:36]=[127,0,0,127]
        name=f'{region}_{len(met):02}'
        (dst/(name+'.mesh')).write_bytes(v2+struct.pack('<HBBII',12,40,12,len(a),len(faces))+arr.tobytes()+faces.tobytes())
        met.append(dict(name=name,mat='Scrub',ctr=c.tolist(),pivot=c.tolist(),size=(hi-lo).tolist(),tri=len(faces)))
        self.v=[];self.t=[]
def generate(region,at,N):
    counts=defaultdict(int)
    patch=Patch()
    sites=[]
    for j in range(N):
        d=12+u(0,161)**.96
        t=u(0,2*pi)
        x,y=at[0]+cos(t)*d,at[1]+sin(t)*d
        y+=u(-11,12)
        if not flat_ok(x,y,at) or ground(x,y)==80:continue
        sites.append((x,y,d))
    # group nearby hummocks for frustum culling
    for x,y,d in sorted(sites,key=lambda pt:math.atan2(pt[1]-at[1],pt[0]-at[0])):
        base=ground(x,y)
        sand=base==60
        if not sand and r()<.113:
            patch.shrub(x,y,u(.57,1.76))
            counts['Shrub crowns']+=1
        for i in range(rng.randint(2,6 if sand else 10)):
            t=i*2.4+u(-.4,.4)
            g=r()**1.78*(3.6+.024*d)
            px,py=x+cos(t)*g*1.66,y+sin(t)*g
            if not flat_ok(px,py,at) or ground(px,py)==80:continue
            if r()<(.67 if sand else .12):
                w=.065+r()**2*.535
                patch.rock(px,py,-.029,w,w*u(.16,.58)+.04,pick([9,10,11,12,13,14] if sand else [4,6,7,8,9,15]),5)
                counts['Hummocks']+=1
            else:
                patch.tuft(px,py,u(.35,1.35)*(1 if sand else 1.26),not sand or r()<.27)
                counts['Grass tufts']+=1
        if len(patch.t)>9750:patch.save(region)
    patch.save(region)
    print(region,counts)
generate('Salt_meadow',(247.5451,-707.9001),782)
generate('Sand_flat',(479.4472,-1553.2408),530)
(p/'Scrub.json').write_text(json.dumps(met))
print('Batches, triangles',len(met),sum(q['tri'] for q in met))

