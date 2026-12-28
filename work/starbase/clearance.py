from pathlib import Path
from collections import Counter
import json,re,sys
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent/'deps'))
import numpy as np
REV=base/'checks'
def proxies():return sum([json.loads((REV/f'S{j:02}_collision.json').read_text()) for j in range(2,10)],[])
def readposes():
 data=(base.parent/'studio'/'Places.luau').read_text()
 out={}
 for m in re.finditer(r'\{"([^"]+)",(V|site)\((.*?)\),\2\((.*?)\),\2\((.*?)\)',data):
  n,fmt,*vals=m.groups()
  poses=[]
  for triplet in vals:
   x,y,z=np.array(list(map(float,triplet.split(','))))
   poses.append(np.array([x,y,z]) if fmt=='site' else np.array([x,-z,y])/3.5)
  out[n]=poses
 return out
def camera(p,t):
 d=t-p
 flat=np.array([*d[:2],0.0]);flat/=np.linalg.norm(flat)
 pitch=np.clip((d/np.linalg.norm(d))[2]*.72-.14,-.38,.137)
 direction=flat*np.sqrt(1.-pitch*pitch)+[0.,0.,pitch]
 eye=p+[0.,0.,2.25/3.5]
 return eye,eye-direction*(11.5/3.5)
def check(poses,records=None):
 records=records or proxies()
 def distances(p):
  res=[]
  for i,(tag,d,c,s,r,k) in enumerate(records):
   l=np.array(r)@(p-c);sn=np.array(s)/2
   if k==2:dt=np.array([np.linalg.norm(l[:2])-sn[0],abs(l[2])-sn[2]])
   else:dt=abs(l)-sn
   v=np.linalg.norm(np.maximum(dt,0))+min(0,dt.max())
   res.append((round(float(v),4),tag,i))
  return sorted(res)
 rows=[]
 for n,(p,t,cam) in poses.items():
  d=(t-p)/np.linalg.norm(t-p)
  body=p+[0,0,-.14]
  _,follow=camera(p,t)
  clearance=distances(body)[0]
  third=distances(follow)[0];drone=distances(cam)[0]
  rows.append(dict(name=n,spawn_m=p.tolist(),camera_m=cam.tolist(),avatar_clearance=clearance,third_person_clearance=third,aerial_clearance=drone))
 return rows
if __name__=='__main__':
 p=proxies()
 print(len(p),Counter(d for _,d,*x in p),max(max(r[3]) for r in p),min(min(r[3]) for r in p))
 rows=check(readposes(),p)
 for r in rows:print(r['name'],r['avatar_clearance'],r['third_person_clearance'],r['aerial_clearance'])
 (REV/'clearance.json').write_text(json.dumps(rows))

