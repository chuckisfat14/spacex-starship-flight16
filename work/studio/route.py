from place import *
from PIL import Image,ImageFont,ImageDraw
from shapely.geometry import LineString, Polygon, Point
from scipy.interpolate import PchipInterpolator,CubicSpline
sys.path.append(str(p.parent/'starbase'))
from geo import ways
W={int(i):(ps,t) for i,ps,t in ways}
def way(i):return W[i][0]
def collisions():
    allObjects=[]
    for i in range(1,10):allObjects.extend(rows('../starbase/revchecks/S%02i_collision'%i))
    for n,d,c,s,r,g in allObjects:
        a,b=s[0]/2,s[1]/2
        xy=np.array([[-a,-b],[a,-b],[a,b],[-a,b]])@np.array(r)[:2,:2]+np.array(c)[:2]
        yield n,d,xy,c[2]+s[2]*.5
objects=list(collisions())
def diagram(origin,w,h,scale,filename,route=None,grid=50):
    font=ImageFont.truetype("C:/Windows/Fonts/consola.ttf",13)
    pic=Image.new('RGB',(int(w*scale),int(h*scale)),'#111c24')
    g=ImageDraw.Draw(pic)
    def uv(a):
        return tuple(map(float,(np.array(a)-origin)*[scale,-scale]))
    def points(ar):return [uv(a) for a in ar]
    def intersect(xy):
        return xy[:,0].min()<origin[0]+w and xy[:,0].max()>origin[0] and xy[:,1].min()<origin[1] and xy[:,1].max()>origin[1]-h
    for n,d,pts,z in objects:
        if not intersect(pts):continue
        c='#59616e' if z>-8 else '#314450'
        if z>=0:c='#825555'
        if n in ('PadSlab','Bank','TransportRamp'):c='#354150'
        g.polygon(points(pts),fill=c,outline='#758193')
    for num,(a,t) in W.items():
        if not intersect(a):continue
        if 'highway' in t and t['highway'] not in ('path','footway','track','construction'):
            c='#bc9352' if t['highway'] in ('secondary','tertiary') else '#566878'
            g.line(points(a),c,width=max(2,int(scale*(11 if c=='#bc9352' else 4))))
            g.line(points(a),'#ffdd85' if c=='#bc9352' else '#7895ad',width=1)
        if 'building' in t:g.polygon(points(a),outline='#c0b896')
    for u in np.arange(origin[0],origin[0]+w,grid):
        for v in np.arange(origin[1],origin[1]-h,-grid):
            x,y=uv([u,v])
            g.line([x-3,y,x+3,y],fill='#c7d5dd')
            g.line([x,y-3,x,y+3],fill='#c7d5dd')
            if v==origin[1]:g.text((x+2,y),str(int(u)),font=font)
            if u==origin[0]:g.text((x,y-12),str(int(v)),font=font)
    if route is not None:
        g.line(points(route[:,:2]),'#0ca786',width=int(scale*8))
        g.line(points(route[:,:2]),'#82ffeb',width=2)
    for q in ([0,0],[0,-33.5],[-3017.9,-1170.8]):
        x,y=uv(q);r=4.6*scale
        g.ellipse((x-r,y-r,x+r,y+r),outline='#f9e779',width=2)
    pic.save(p/filename)
def diagrams(route=None):
    diagram((-140,200),360,340,3,'padplan.png',route,20)
    diagram((-3300,-820),900,750,1.24,'bayplan.png',route,50)
if __name__=='__main__':
    print(len(objects))
    diagrams()
