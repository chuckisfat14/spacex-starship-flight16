"""Generated from procedural material layers. No source imagery is embedded."""
from pathlib import Path
import math,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont
import json
base=Path(__file__).resolve().parent
dst=base.parents[1]/'outputs'/'Starbase'/'Textures'
dst.mkdir(parents=True,exist_ok=True)
tiles=[
('Cast slab','b9b2a5',.76,0),('Chalk concrete','d0cbbc',.80,0),('Boca Chica asphalt','54575a',.86,0),('Stabilized base','989586',.86,0),
('Construction fill','b99872',.92,0),('St Augustine','79844f',.88,0),('Pond','516963',.28,0),('Expansion seal','434340',.85,0),
('Galvalume','d9d9d0',.46,.26),('Grey panels','959b9f',.48,.46),('Charcoal panels','343d47',.5,.53),('Standing seam','c4c6c0',.43,.51),
('Hazard yellow','e7aa35',.53,.18),('Blue black','27343e',.39,.29),('Zinc','828a8e',.42,.57),('Graphite','33393b',.42,.47),
('Trailers','c7c9c7',.30,.74),('Insulation','e8e5db',.48,.07),('Deep marine','466579',.39,.29),('Oxide','97493b',.76,.31),
('Stainless','b5bbbd',.33,.79),('Thermal black','252831',.79,.03),('Ochre','cca96d',.79,.04),('Road white','e6e0d3',.73,0),
('Bay glazing','354d5a',.22,.36),('Clearstory','5c6971',.26,.39),('Office curtain wall','406072',.18,.52),('Sash','344451',.24,.31),
('Loading shutter','828588',.42,.46),('Accordion door','b7b5b0',.65,.07),('Service louver','606b70',.48,.42),('Grip grating','616464',.52,.44),
('Salt white','dedbcf',.76,0),('Limestone','c5b394',.81,0),('Silicate paint','dedfd7',.71,.02),('Carbon siding','484b4c',.66,.04),
('Grey green siding','89918b',.81,0),('Timber','926e50',.76,0),('Tint','587485',.24,.31),('Clay roof','956853',.86,0),
('Composite shingle','515559',.85,0),('Solar roof','303949',.36,.23),('Architectural canvas','d8d6cb',.70,.02),('Crushed stone','a39681',.86,.01),
('Cypress','446856',.79,0),('Salt grass','9e985d',.92,0),('Lime gravel','bcb39f',.88,0),('Sabal','657e45',.84,0),
('Dull slate','53626a',.72,.04),('Pool water','55acb7',.24,0),('Lawn','8a985e',.9,0),('Reflector','fee6be',.34,.03),
('Copper','bf7350',.52,.36),('Sand brick','c1ab92',.81,.02),('Speedway','19242c',.34,.11),('Raw aluminum','969899',.45,.74),
('Fluorescent orange','d87038',.44,.1),('Safety rail','dfb94e',.48,.10),('Lapis paint','33699c',.46,.3),('Jade paint','3e7a70',.38,.36),
('Corroded steel','8f8375',.66,.55),('Brake red','a3362b',.31,.07),('Plated steel','a49f94',.45,.50),('Shadow','151a20',.53,.04)]
N=512
rng=np.random.default_rng(261226)
y,x=np.mgrid[:N,:N]/float(N)
def wave(n):
 a=rng.normal(0,1,(n,n)).astype('f')
 t=np.asarray(Image.fromarray(a).resize((N,N),Image.Resampling.BICUBIC)).astype('f')
 return t
def edge(q,k,w):return np.clip(1-(np.abs((q*k+.5)%1-.5)/w),0,1)
def surface(j):
 name,hx,r,m=tiles[j];base=np.array(list(bytes.fromhex(hx)),np.float32)
 hi=wave(N);mid=wave(86);broad=wave(12);soft=wave(4)
 lum=1.55*hi+mid+2*broad+1.6*soft
 h=.034*hi+.06*mid+.1*broad+.16*soft
 if j in (0,1,2,3,4,43,46,53):
  grain={0:1.5,1:1.2,2:2.3,3:2,4:2.7,43:2.7,46:2.6,53:1}.get(j,1.5)
  lum=lum*grain+wave(20)*2.1
  h=h*grain+wave(64)*.085
  pore=np.clip(hi-2.03,0,1)
  h-=pore*.35;lum-=pore*29
  if j in (0,1):
   seam=np.maximum(edge(x,4,.014),edge(y,4,.014))
   h-=.25*seam;lum-=27*seam
  if j==53:
   seam=np.maximum(edge(x+np.floor(y*16)%2/16,8,.048),edge(y,16,.079))
   h-=.21*seam;lum+=18*seam
 elif j in (5,44,45,47,50):
  lum=lum*2.8+5*mid+wave(26)*3;h=h*2.5
 elif j in (6,49):
  rip=wave(32)*.08+np.sin(y*230+x*9+mid*.6+broad*2)*.085
  h=rip;lum=rip*27
 elif j in (8,9,10,11,33,34,35,36,37):
  q=(x if j in (8,9,10,11,35,37) else y)
  seam=edge(q,(22 if j in (8,9,10) else 13),.14 if j in (8,9,10) else .086)
  rib=edge(q+.0035,22 if j in (8,9,10) else 13,.069)
  h=h*.34-seam*.42+rib*.15
  lum=lum*.68-seam*27+rib*12
  if j==37:lum+=rng.normal(0,3,(1,N))+np.sin(52*q+.28*broad)*5
 elif j in (14,15,16,17,18,19,20,21,55,60,62):
  brush=rng.normal(0,.65,(N,1));h=h*.38+brush*.018;lum=lum*.67+brush*1.35
  if j==60:lum+=wave(24)*5+broad*4
  if j in (17,16,20):
   weld=np.maximum(edge(y,4,.015),edge(x,2,.009))
   lum-=weld*11;h+=weld*.14
  if j==21:
   u=(x*13);v=(y*15)
   dx=abs((u+np.floor(v)%2/2+.5)%1-.5);dy=abs((v+.5)%1-.5)
   seam=np.clip(1-np.abs(np.maximum(dx,dy*.84+.53*dx)-.48)*30,0,1)
   lum+=seam*11;h-=seam*.22
 elif j in (24,25,26,27,36,38):
  cols,rows={24:(9,2),25:(6,1),26:(10,3),27:(2,1)}.get(j,(1,1))
  div=np.maximum(edge(x,cols,.048),edge(y,rows,.047))
  hs=rng.normal(0,4,(rows,cols))[np.floor(y*rows).astype(int),np.floor(x*cols).astype(int)]
  lum=lum*.26+hs+np.cos(x*3.3+y*3.1)*6+(1-y)*16-div*35
  h=h*.04+div*.31
 elif j in (28,29,30,31):
  q=y
  n={28:18,29:25,30:30,31:39}[j]
  weld=edge(q,n,.21)
  lum=lum*.42-weld*33;h=h*.2-weld*.44
  if j in (29,30):lum+=np.sin((q*n+.85)*2*math.pi)*11
  if j==31:
   rod=edge(x,34,.29)
   h+=rod*.35;lum+=rod*18
 elif j in (39,40,41):
  seam=np.maximum(edge(x+np.floor(y*17)%2/26,13,.042),edge(y,17,.072))
  lum+=wave(57)*1.65+seam*(15 if j==41 else -18);h-=seam*.24
 elif j in (42,):
  cast=edge(x,7,.085);h+=cast*.18;lum+=cast*9
 elif j in (12,22,23,57):
  lum+=wave(59)*1.6;h=h*.85
 elif j in (54,63):lum*=.28;h*=.18
 gy,gx=np.gradient(h)
 n=np.stack([-gx,gy,np.ones_like(gx)],axis=2)
 n/=np.linalg.norm(n,axis=2,keepdims=True)
 dif=base[None,None,:]+lum[:,:,None]
 a=[dif,127.5+127.5*n,r*255+4.5*hi+4*broad+2*mid,m*255+0*x]
 return [np.clip(q,0,255).round().astype('uint8') for q in a]
def make():
 sheets=[Image.new(m,(N*8,N*8)) for m in ('RGB','RGB','L','L')]
 for j in range(len(tiles)):
  for sheet,src in zip(sheets,surface(j)):
   sheet.paste(Image.fromarray(src),(j%8*N,j//8*N))
 for t,name in zip(sheets,['BaseColor','Normal','Roughness','Metallic']):
  f=dst/f'Starbase_{name}.png'
  t.save(f,compress_level=6)
  assert Image.open(f).size==(4096,4096)
  print(f.name,f.stat().st_size,flush=True)
 sheets[0].resize((1024,1024),Image.Resampling.LANCZOS).save(base/'portable_albedo.png')
 (base/'checks'/'atlas.json').write_text(json.dumps(tiles))
if __name__=='__main__':make()

