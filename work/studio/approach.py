from route import *
from scipy import ndimage as nd
from collections import Counter
from heapq import heappop,heappush
def approach():
    w=1560;h=1480;origin=np.array([-3260,-1530]);scale=3
    obs=Image.new('L',(w,h),0);roadImg=Image.new("L",(w,h))
    g=ImageDraw.Draw(obs);rd=ImageDraw.Draw(roadImg)
    def uv(xy):return [tuple(x) for x in (np.array(xy)-origin)*scale]
    blocks=[]
    for n,d,pts,z in objects:
        if z<-12.85 or n in ('Road','PadSlab','Bank','TransportRamp') or pts[:,0].min()>-2740 or pts[:,0].max()<-3260:continue
        g.polygon(uv(pts),255)
        blocks.append((n,d,Polygon(pts)))
    for num,(a,t) in W.items():
        if t.get('highway') in ['service','secondary','tertiary']:rd.line(uv(a),255,width=int(scale*3.5))
    clearance=nd.distance_transform_edt(~np.asarray(obs).astype(bool))/scale
    dist=nd.distance_transform_edt(~np.asarray(roadImg).astype(bool))/scale
    start,end=uv([way(140641138)[21],[-3006.4,-1158.6]])
    source=tuple(map(int,start));goal=tuple(map(int,end))
    print('ends',source,goal,clearance[goal[1],goal[0]])
    def calc(limit):
        costs=1+np.minimum(dist,8)*.071+np.maximum(11-clearance,0)**2*.034
        parent={source:None};dists={source:0};queue=[(0,0,source)]
        while queue:
            ev,base,node=heappop(queue)
            if node==goal:break
            if base>dists[node]: continue
            i,j=node
            for di,dj in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1),(-1,1),(1,-1)]:
                x=i+di;y=j+dj
                if x<1 or y<1 or x>=w or y>=h or clearance[y,x]<limit:continue
                k=(x,y)
                new=base+costs[y,x]*(1 if not di*dj else 1.41421)
                if dists.get(k,1e32)<=new:continue
                parent[k]=node;dists[k]=new;heappush(queue,(new+math.hypot(x-goal[0],y-goal[1]),new,k))
        if goal not in parent:return None
        path=[goal]
        while path[-1]!=source:path.append(parent[path[-1]])
        return np.array(path[::-1])/scale+origin
    for lim in [6.95,6.23,5.5,4.93]:
        path=calc(lim)
        if path is not None:break
    if path is None:return
    ls=LineString(path).simplify(.84)
    print(lim,ls.length, [(round(x,1),round(y,1)) for x,y in ls.coords])
    print([(n,round(block.distance(ls),1),tuple(round(t) for t in block.centroid.coords[0])) for n,d,block in blocks if block.distance(ls)<7.8][:23])
    diagram((-3200,-1010),440,460,2.2,'delivery.png',path,40)
if __name__=='__main__':approach()
