"""Local review page comparing original unmodified screenshots of the same shot."""
from pathlib import Path
import json,base64,shutil
root=Path(__file__).resolve().parent
studio=root.parent/'studio'
qa=root/'QA'
prior=qa/'Before'
current=qa/'After'
current.mkdir(exist_ok=True)
rows=[]
def uri(p):
    data=p.read_bytes()
    kind='jpeg' if data[:3]==bytes([255,216,255]) else 'png'
    return f'data:image/{kind};base64,'+base64.b64encode(data).decode('ascii')
for name,time in [('Insertion','07400'),('Deorbit','16352'),('Coast','06400'),('Entry','18500')]:
    sets=[]
    for mode,lens in [('4','Exterior'),('2','Onboard')]:
        file=f'cv{mode}_{time}.png'
        left=prior/file
        right=studio/file
        if not right.exists() or left.read_bytes()==right.read_bytes(): continue
        if right.stat().st_mtime< (root/'wide'/'C00.zst').stat().st_mtime: continue
        a=json.loads(right.with_suffix('.json').read_text(encoding='utf8'))
        if a.get('OrbitView')!=True:continue
        if abs(a['Time']-float(time)/100)>.02:continue
        shutil.copyfile(right,current/file)
        rows.append(dict(lens=lens,event=name,t=a['Time'],before=uri(left),after=uri(right)))
        print(name,lens,file,a['Time'])
if not rows: raise SystemExit('No matching changed frames')
html="""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Flight 16 · Orbit camera comparison</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#080e18;color:#f9fbff;font:16px/1.5 "Segoe UI",system-ui,sans-serif}main{max-width:1820px;margin:0 auto;padding:4.5vh 3.4vw}
header{display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #354456;padding-bottom:16px}
.meta,.time,small{font:600 13px/1.2 Consolas,monospace;letter-spacing:.09em;color:#90cffa}.time{color:#f0f4fc}
h1{font-size:clamp(26px,3.6vw,48px);font-weight:600;letter-spacing:-.04em;margin:24px 0 6px}p{margin:0;color:#acc0d7;max-width:76ch}
nav{display:flex;gap:9px;flex-wrap:wrap;margin-top:24px}button{font:inherit;cursor:pointer;color:#cedbea;background:#121d2d;border-radius:6px;border:1px solid #36495f;padding:9px 16px}
button:hover{border-color:#6dacdf}button[aria-pressed=true]{background:#cdf0ff;color:#112134;border-color:transparent}
section{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin:25px 0}figure{margin:0;min-width:0}img{display:block;width:100%;border-radius:5px;background:#000}
figcaption{font-size:17px;font-weight:500;letter-spacing:.01em;margin-bottom:11px}figure:first-child figcaption{color:#a2b6cd}figure:last-child figcaption{color:#8be8ff}footer{margin-top:24px;border-top:1px solid #34455a;padding-top:16px;font-size:14px;color:#829bb4}
@media(max-width:760px){section{grid-template-columns:1fr}body{font-size:15px}button{font-size:14px;padding:7px 10px}header{gap:16px}}
</style></head><body><main>
<header><span class="meta">FLIGHT 16 &nbsp; / &nbsp; SHIP 43</span><span class="time" id="time"></span></header>
<h1>Earth from Starship</h1>
<p>The revised camera shows a wider curve and more of the sky. Flight telemetry and timing stay the same. Select a view to compare matching frames from Roblox Studio.</p>
<nav id="views" aria-label="Camera and time"></nav>
<section>
<figure><figcaption>Previous view</figcaption><img id="left" alt="Previous orbital camera perspective"></figure>
<figure><figcaption>Revised view</figcaption><img id="right" alt="Revised orbital camera perspective"></figure>
</section>
<footer>During coast the camera uses the perspective of a 908 km orbit. The simulated vehicle remains at 275 km. Earth imagery comes from NASA Global Imagery Browse Services.</footer>
</main>
<script>
const shots=__DATA__;
const views=document.getElementById('views');
function show(i){
 const shot=shots[i],s=shot.t,zero=n=>String(n).padStart(2,'0');
 document.getElementById('time').textContent='T+'+zero(Math.floor(s/60))+':'+(s%60).toFixed(2).padStart(5,'0');
 document.getElementById('left').src=shot.before;document.getElementById('right').src=shot.after;
 for(let j=0;j<shots.length;j++)views.children[j].setAttribute('aria-pressed',String(j===i));
}
shots.forEach((s,i)=>{const b=document.createElement('button');b.textContent=s.lens+' · '+s.event;b.onclick=()=>show(i);views.append(b)});
show(0);
</script></body></html>"""
(qa/'OrbitCompare.html').write_text(html.replace('__DATA__',json.dumps(rows,separators=(',',':'))),encoding='utf-8')
