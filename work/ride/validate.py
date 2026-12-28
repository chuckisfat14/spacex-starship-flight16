"""Run the real Lua control flow, then sweep R6 clearances through the scaffold.

Uses the project's existing offline vector-frame harness. No network or engine
physics are emulated. Actual dynamics are checked in Studio by the full place.
"""
import json
import pathlib
import subprocess
import xml.etree.ElementTree as ET
import numpy as np
import avatar

here=pathlib.Path(__file__).resolve().parent
work=here.parent
exe=work/'booster'/'runtime'/'luau'/'luau.exe'


def cf(tag):
    p=np.eye(4)
    p[:3,3]=[float(tag.findtext(i)) for i in "XYZ"]
    p[:3,:3]=np.array([float(tag.findtext('R'+str(i)+str(j))) for i in range(3) for j in range(3)]).reshape((3,3))
    assert np.allclose(p[:3,:3].T@p[:3,:3],np.eye(3))
    assert np.isclose(np.linalg.det(p[:3,:3]),1)
    return p


def pose(frame):
    def vec(a): return "vec("+",".join("%.10g"%v for v in a)+")"
    return "CFrame.fromMatrix("+",".join(vec(frame[:3,j]) for j in (3,0,1,2))+")"


def avatar_test():
    raw=avatar.starter()
    assert "http" not in raw
    tree=ET.fromstring(raw)
    nodes=tree.findall(".//Item")
    assert len({n.get('referent') for n in nodes})==len(nodes)
    assert tree.findtext("Properties/string")=="StarterCharacter"
    props={n.get('referent'):{p.get('name'):p for p in n.find("Properties")} for n in nodes}
    kinds={n.get('referent'):n.get('class') for n in nodes}
    assert sum(k=="Motor6D" for k in kinds.values())==6
    assert [p['RigType'].text for p in props.values() if 'RigType' in p]==['0']
    parts={i:cf(p["CFrame"]) for i,p in props.items() if kinds[i]=="Part"}
    assert len(parts)==7
    assert 'FlightSuit' not in raw and 'Helmet' not in raw
    assert not tree.findall(".//Item[@class='LocalScript']")
    assert sum(k=='Attachment' for k in kinds.values())>=16
    lines=[]
    names={i:p['Name'].text for i,p in props.items()}
    for i,frame in parts.items():
        p=props[i]
        assert p["Anchored"].text=="false"
        own='ch'
        lines+=[f'refs["{i}"]=node("Part","{names[i]}",{own})',
                f'refs["{i}"].CFrame={pose(frame)}',
                f'refs["{i}"].CanCollide={p["CanCollide"].text}',
                f'refs["{i}"].Transparency={p["Transparency"].text}']
    primary=tree.find("Properties/Ref[@name='PrimaryPart']").text
    assert names[primary]=="HumanoidRootPart"
    lines.append(f'ch.PrimaryPart=refs["{primary}"]')
    for i,p in props.items():
        typ=kinds[i]
        if typ not in ('Motor6D','Weld'): continue
        a,b=p['Part0'].text,p['Part1'].text
        c0,c1=cf(p['C0']),cf(p['C1'])
        assert np.allclose(parts[a]@c0,parts[b]@c1),names[i]
        parent=a if typ=='Motor6D' else b
        lines += [f'do local q=node("{typ}","{names[i]}",refs["{parent}"])',
                  f'q.Part0=refs["{a}"] q.Part1=refs["{b}"]',
                  f'q.C0={pose(c0)} q.C1={pose(c1)} q.Enabled=true end']
    print(f"PASS     {len(parts)} parts share aligned R6 transforms, including 6 motors")
    return '\n'.join(lines)


def run_tests():
    bundle='\n'.join([p.read_text(encoding='utf-8') for p in [
        work/'tower'/'mock_api.luau',work/'tower'/'destruction'/'frame_api.luau',
        here/'mock.luau']])
    # Exercise the actual orbital frame and its flight-time functions.
    orbit=(work/'studio'/'Orbit.luau').read_text(encoding='utf-8')
    trajectory=(work/'studio'/'Recovery.luau').read_text(encoding='utf-8')
    bundle+='\nlocal Orbit={}\nlocal TAU,pi,angle,rad,sin,cos,deg=2*math.pi,math.pi,CFrame.Angles,math.rad,math.sin,math.cos,math.deg\n'
    bundle+=orbit[orbit.index("local function ease(p,a,b)"):orbit.index("local function raw(src)")]
    bundle+='\nlocal function setLens(self,altitudeKm)\n'
    bundle+=next(s for s in orbit.splitlines() if s.startswith('local radius='))+'\n'
    bundle+=next(s for s in orbit.splitlines() if 'self.altitude=math.clamp' in s)+'\n'
    bundle+=orbit[orbit.index('self.visualAltitude='):orbit.index('self.dip=dip')+len('self.dip=dip')]+'\nend\n'
    bundle+='\nscript.Parent.Orbit=Orbit\nscript.Parent.Road=(function()\n'
    bundle+=(work/'studio'/'Road.luau').read_text(encoding='utf-8')
    bundle+='\nend)()\nlocal R=(function()\n'+trajectory+'\nend)()\nscript.Parent.Recovery=R\n'
    bundle+='local Tower=(function()\n'+(work/'studio'/'Tower.luau').read_text(encoding='utf-8')+'\nend)()\n'
    bundle+='\n'+avatar_test()+'\nlocal Rider=(function()\n'
    bundle+=(work/'studio'/'Rider.luau').read_text(encoding='utf-8')+'\nend)()\n'
    bundle+=(here/'checks.luau').read_text(encoding='utf-8')
    src=here/'checks_generated.luau'
    src.write_text(bundle,encoding='utf-8')
    r=subprocess.run([str(exe),str(src)],capture_output=True,text=True,encoding='utf-8')
    obb=[]
    centers={}
    for l in r.stdout.splitlines():
        if l.startswith("CENTER"):
            _,name,x,y,z=l.split('\t')
            centers[name]=np.array([x,y,z],dtype=float)
            continue
        if not l.startswith("OBB"):
            print(l)
            continue
        fields=l.split('\t')
        name=fields[1]
        d=np.array([float(x) for x in fields[2:]])
        obb.append((name,d[:3],d[3:6],d[6:].reshape((3,3))))
    if r.returncode!=0:
        print(r.stderr)
        r.check_returncode()
    return obb,centers


def sweep(obb,centers):
    body=[item for item in obb if item[0] in ('Catwalk','Landing')]
    assert len(body)>=43
    blockers=[item for item in obb if item[0]=='Fall arrest']
    nearest={'B':1e9,'S':1e9}
    mat=np.array([[1,0,0],[0,0,1],[0,-1,0]])
    for p in (work/'starbase'/'revchecks').glob('S*_collision.json'):
        for name,dist,xyz,size,rot,kind in json.loads(p.read_text()):
            if not (-25<xyz[0]<26 and -75<xyz[1]<20): continue
            xyz=mat@np.array(xyz)*3.5
            size=np.array(size)*3.5
            rot=np.array(rot)@mat.T
            for tag,p0 in centers.items():
                dist=np.linalg.norm(np.maximum(abs(rot@(p0-xyz))-size/2,0))
                nearest[tag]=min(nearest[tag],dist)
            if name=='PadSlab':
                body.append((name,xyz,size,rot))
            elif xyz[1]+sum(abs(rot[:,1])*size*.5)>0.5:
                blockers.append((name,xyz,size,rot))
    assert len(centers)==2
    for k,dist in nearest.items():
        assert dist>15, (k,dist)
        print(f"PASS     {k} local solver centre at least {dist:.2f} studs from static pad collision geometry")
    def route(a,b,out):
        n=max(1,int(np.ceil(np.linalg.norm(np.array(a)-np.array(b))*4)))
        out.extend(np.linspace(a,b,n+1))
    def test(name,way):
        points=[]
        for a,b in zip(way,way[1:]):
            route(a,b,points)
        pts=np.array(points)
        supported=np.zeros(len(pts),dtype=bool)
        for n,center,size,axes in body:
            local=(pts-center)@axes.T
            supported|=(np.abs(local)<=size*.5+.138).all(axis=1)
        gaps=pts[~supported]
        assert not len(gaps),('path gaps',len(gaps),gaps[:6])
        # Three height slices cover the leg, torso and head. The bounding
        # swept radius exceeds the R6 root width, including diagonal turns.
        for h,r in [(1,.728),(3,1.43),(4.7,.771)]:
            for n,center,size,axes in blockers:
                local=(pts+np.array([0,h,0])-center)@axes.T
                dist=np.linalg.norm(np.maximum(np.abs(local)-size*.5,0),axis=1)
                if min(dist)<r:
                    i=dist.argmin()
                    raise AssertionError((name,n,h,dist[i],pts[i],center,size))
        length=sum(np.linalg.norm(np.array(a)-np.array(b)) for a,b in zip(way,way[1:]))
        print(f"PASS     {name} sweep of {length:.1f} studs on {len(points)} supported samples")
    start=[(0,0,199),(0,.081,192.5),(0,35,154.5),(0,35,149.5)]
    test("B23",start+[(0,35,138.5)])
    stairs=start+[(38.5,35,149.5),(38.5,35,144.5),(38.5,35,24),(38.5,35,19)]
    test('Lift entry',stairs+[(58,35,19)])
    rise=(282.8-35)/24
    for i in range(12):
        y=35+2*i*rise
        stairs.extend([(38.5,y,19),(38.5,y,14),(38.5,y+rise,-5),
                       (38.5,y+rise,-10),(47.5,y+rise,-10),(47.5,y+rise,-5),
                       (47.5,y+2*rise,14),(47.5,y+2*rise,19)])
    stairs.extend([(47.5,282.8,24),(47.5,282.8,134.25),(12.75,282.8,134.25)])
    test("S43",stairs)


if __name__=='__main__':
    sweep(*run_tests())
