"""Check transport and wheel sweeps against individually batched site meshes."""
from nightdata import *
from PIL import Image,ImageDraw,ImageFont
def surfaces():
    for key in ['P0','T1']:
        for row in rows(key):
            if np.array(row['ctr'])[1]-np.array(row['size'])[1]*.5>3.5*90:continue
            data=(lib/key/(row['name']+'.mesh')).read_bytes()
            nv,nf=struct.unpack_from('<II',data,17)
            a=np.ndarray((nv,8),dtype='<f4',buffer=data,offset=25,strides=(40,4))
            idx=np.frombuffer(data,dtype='<u4',offset=25+40*nv).reshape((-1,3))
            pos=(a[:,:3]+np.array(row['ctr']))/3.5
            yield key,row['name'],pos[idx]
    for d,k,pos,n in surface():
        if pos[:,:,0].max()<-50 or pos[:,:,0].min()>165 or pos[:,:,2].max()<-8 or pos[:,:,2].min()>103:continue
        for j in np.unique(k):yield 'City',d+str(j),pos[k==j]
def overview():
    im=Image.new('RGB',(1000,678),'#151a21')
    draw=ImageDraw.Draw(im)
    def xy(x,z):return (round(x*17+113),round(z*17+125))
    for x in range(-5,51,5):
        draw.line((xy(x,-7),xy(x,32)),fill='#344353')
        draw.text(xy(x,-6),str(x))
    for z in range(-5,32,5):
        draw.line((xy(-6,z),xy(52,z)),fill='#344353')
        draw.text(xy(-6,z),str(z))
    for key,name,pos in surfaces():
        loc=pos.mean(axis=1)
        sel=(pos[:,:,1].max(axis=1)>.12)&(pos[:,:,1].min(axis=1)<2.45)&(loc[:,0]<52)&(loc[:,0]>-6)&(loc[:,2]>-7)&(loc[:,2]<33)
        q=pos[sel]
        if not len(q):continue
        if key!='T1':
            print(name,len(q),np.round(q.min(axis=(0,1)),1),np.round(q.max(axis=(0,1)),1))
        for t in q:
            draw.polygon([xy(x,z) for x,y,z in t],fill={'T1':'#639fb4','P0':'#b99641','City':'#be6864'}[key])
    def rectangle(x,z,a,w,l,col):
        u,v=np.sin(a),np.cos(a)
        pts=[xy(x+i*w*.5*v+j*l*.5*u,z-i*w*.5*u+j*l*.5*v) for i,j in [(1,1),(1,-1),(-1,-1),(-1,1),(1,1)]]
        draw.line(pts,fill=col,width=2)
    track=np.array([list(map(float,r[1:r.index('}')].split(','))) for r in (p/'Road.luau').read_text().splitlines() if r.startswith('{')])
    for d,x,z,y,yaw in track[:33]:
        if d<.01 or 17.8<d<18.8 or 36<d<37.89:
            rectangle(x,z,yaw,10.08 if d<1 else 2.14,16.42 if d<1 else 5.9,'white')
        for k in (-5.05,0,5.05):
            draw.ellipse([xy(x+k*np.cos(yaw)-.05,z-k*np.sin(yaw)-.05),xy(x+k*np.cos(yaw)+.05,z-k*np.sin(yaw)+.05)],fill='#6cff8b')
    for x,z in [(13.63,23.22),(31.67,7.73),(11.17,4.8),(26.89,24.98)]:
        draw.ellipse([xy(x-.2,z-.2),xy(x+.2,z+.2)],fill='yellow')
    for x,z,a in [(26.25,2.16,-.982),(10,8,1.11),(18,4.3,1.12)]:rectangle(x,z,a,2.14,5.86,'#ba75ec')
    im.save(p/'ramp.png')
if __name__=='__main__':overview()
