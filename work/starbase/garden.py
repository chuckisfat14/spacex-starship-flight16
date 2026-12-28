from industrial import *
GARDEN='OSM garden / GARDEN / HIST'
def ringview(b,z0,h,slot,n=28):b.hoop(0,0,z0+h*.5,4.521,.055,h,slot,n)
def testprop(s,i,n):
 g=poly(i);c=centre(g);b=Local(c,46.5)
 h=dim(ttags(i),13.58);nseg=s.choose(32,18,11)
 # Fixed display support at grade. These are skyline replicas only.
 b.disc(0,0,.228,5.19,.478,0,nseg)
 b.disc(0,0,1.029,4.51,1.41,14,nseg)
 b.disc(0,0,1.797,4.731,.183,15,nseg)
 if s.high:
  for j in range(12):
   x=4.483*cos(j*tau/12);y=4.483*sin(j*tau/12)
   b.rect(x,y,1.023,.24,.271,1.35,55,30*j)
 z=1.89
 if n=='B12':
  b.disc(0,0,z+h/2,4.5,h,20,nseg)
  if s.mid:
   for k in range(37):
    if not s.high and k%4:continue
    t=z+h*(k+.82)/38
    ringview(b,t,.061 if k%5 else .145,55,nseg)
   for t in (1.94,4.87,67.23):
    ringview(b,t,.411,14,nseg)
   for j in (0,90,180,270):
    x=axis(b.ang+j)*4.5
    p=b.p()+x
    u=Local(p,b.ang+j)
    u.rect(.166,0,18.11,.73,1.78,31.15,55)
    if s.high:
     for sign in [-1,1]:u.rect(.55,.829*sign,18.16,.077,.122,30.81,20)
     for h1 in range(4,34,4):u.rect(.557,0,h1,.091,1.773,.062,14)
     u.rect(.399,0,4.034,1.418,1.976,3.615,14)
    u.rect(.24,0,65.64,.597,1.652,4.589,14)
    if s.high:
     for side in [-1,1]:
      u.rect(2.24,side*1.291,66.482,4.272,.14,1.231,15)
      u.rect(2.24+side*2.064,0,66.482,.172,2.676,1.231,15)
     for a in np.linspace(.627,3.886,7):u.rect(a,0,66.482,.094,2.586,1.142,15)
     for a in np.linspace(-.86,.86,4):u.rect(2.241,a,66.482,4.008,.112,1.145,15)
    else:u.rect(2.24,0,66.482,4.271,2.587,1.201,15)
    b.absorb(u)
  else:
   for j in (0,90,180,270):
    u=Local(b.p()+axis(b.ang+j)*4.45,b.ang+j)
    u.rect(.166,0,18.11,.73,1.78,31.15,55)
    u.rect(2.24,0,66.482,4.271,2.587,1.201,15)
    b.absorb(u)
 else:
  h0=h-13.44
  shell=[(4.5,z),(4.5,z+h0),(4.438,z+h0+2.02),(4.147,z+h0+4.63),(3.511,z+h0+7.21),(2.638,z+h0+9.38),(1.47,z+h0+11.625),(.51,z+h-.29),(.297,z+h)]
  b.lathe(b.p(),shell,nseg,20 if n!='HLS' else 17,False)
  if n=='S20':
   # A single swept half-shell with independent outer profile to distinguish the first-generation windward tiles.
   for j in range(len(shell)-1):
    r0,z0=shell[j];r1,z1=shell[j+1]
    def halfcurve(r,height):
     return [b.p((r+.082)*sin(u),(r+.082)*-cos(u),height) for u in np.linspace(-pi*.5,pi*.5,1+nseg//2)]
    u0=halfcurve(r0,z0);u1=halfcurve(r1,z1)
    for k in range(len(u0)-1):
     v0=u0[k];v1=u0[k+1];v2=u1[k+1];v3=u1[k]
     inner=b.p(0,0,(z0+z1)*.5)-(v0+v1+v2+v3)*.25
     b.prism([v0,v1,v2,v3],inner.normalized()*.105,21)
   for sign in (-1,1):
    for flap in [[(4.43,0),(8.48,0),(8.48,6.402),(4.38,12.17)],[(4.05,39.42),(7.041,38.82),(7.041,41.63),(2.78,46.11)]]:
     p=[(x*sign,v+z) for x,v in flap]
     b.profile(p,-.23,.17,20)
     b.profile(p,-.342,-.211,21)
    if s.mid:
     b.rect(sign*4.533,0,8.16,.548,.835,12.44,14)
     b.rect(sign*1.376,4.243,20.13,.24,.282,32.7,20)
     if s.high:
      for elev in (2.67,6.23,9.83,12.73):
       b.rect(sign*4.679,0,elev,.511,.972,.216,55)
      for j in range(1,7):
       u=sign*(4.61+j*.553)
       ht=13.95-j*.88
       b.rect(u,.19,1.93+ht*.5,.078,.112,ht-1.75,55)
      for k in range(6):
       b.rect(sign*1.377,4.264,5.62+k*5.445,.323,.326,.21,14)
   if s.high:
    for k in range(20):b.arc(b.p(),46.5+92,46.5+268,4.51,z+k*1.82,z+k*1.82+.068,.052,14,16)
  elif s.mid:
   b.hoop(0,0,z+6.12,3.9,.355,.725,15,nseg)
   b.hoop(0,0,z+6.96,3.761,.365,.195,14,nseg)
   b.hoop(0,0,z+2.05,4.532,.088,.195,14,nseg)
 s.boxhit(n,b,(9,9,h+z),(0,0,(h+z)/2),dist='Sanchez')
 s.out(b,'Garden_'+n,GARDEN,dist='Sanchez',role='Display')
def inventory(s):
 for i,n in [(1487066435,'B12'),(1270592420,'S20'),(1249367958,'HLS')]:testprop(s,i,n)
 g=poly(1174316205);c,w,d,a=basis(g)
 b=Local(c,a)
 b.rect(0,0,4.61,w,d,9.2,42)
 b.roof(w+.153,d+.052,9.137,0,0,4.808,w,42)
 if s.mid:
  for side in [-1,1]:
   b.rect(w*.5*side,0,4.643,.22,d*.621,9.19,28)
   b.rect(0,d*.502*side,8.82,w,.199,.377,9)
   for x in np.linspace(-w*.5,w*.5,24):
    b.rect(x,d*.502*side,4.39,.239,.227,8.83,14)
    b.shaft((x,d*.5*side,9.17),(x,0,13.994),.13,.14,8)
 s.boxhit('Inventory',b,(w,d,10.53),(0,0,5.264),dist='Sanchez')
 s.out(b,'Inventory_Tent','OSM 1174316205 / RGV26',dist='Sanchez')
def stands(s):
 g=poly(1549520049);c,w,d,a=basis(g)
 if not s.mid:return
 safe=g.buffer(-5.7)
 if safe.is_empty:return
 for j in range(-3,4):
  for k in range(-2,3):
   v=Local(c,a)
   p=v.p(j*13.75,k*13.75)
   if not safe.contains(Point(p[:2])) or s.rng.random()<.38:continue
   b=Local(p,a)
   b.hoop(0,0,1.18,4.91,.591,1.553,14,22)
   b.hoop(0,0,2.14,4.71,.32,.57,16,22)
   if s.high:
    for u in range(8):
     x,y=4.632*cos(tau*u/8),4.632*sin(tau*u/8)
     b.rect(x,y,.31,.773,.577,.704,15)
     b.rect(x,y,1.506,.89,.33,1.364,15,45*u)
   s.boxhit('Stands',b,(9.25,9.25,2.31),(0,0,1.142),dist='Sanchez')
   s.batch(b,'Staged_Rings','OSM 1549520049 / RGV26',dist='Sanchez',step=80)

