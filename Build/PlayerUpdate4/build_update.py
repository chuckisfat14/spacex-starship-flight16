"""Rebuild the HD Player update locally, using the user's original published file."""
import argparse, hashlib, re, sys, subprocess, os
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from studio import sync,index,FIELDS
source=HERE/"Source"
published=HERE.parent/"Flight16_Publish.rbxlx"
SLOTS=b''.join((
    f'<Item class="ModuleScript" referent="RBX{0xFF163001+i:032X}"><Properties>'
    f'<string name="Name">{name}</string><ProtectedString name="Source"></ProtectedString>'
    '</Properties></Item>').encode('ascii') for i,name in enumerate(('Traffic','TrafficLanes')))
def build(test=None):
    place=published.read_bytes()
    assert hashlib.sha256(place).hexdigest()=="cbc8d928bbfa257269a021293eb8e6014d517eb751f59039a698e3d3cda711e4", "Original changed. Reconcile before building."
    if test:
        assert re.fullmatch(r"F16_Test[0-9]{2}",test)
        place=(HERE.parent/"PublishQA"/"Flight16_HD_Test.rbxlx").read_bytes()
        out=HERE/(test+".rbxlx")
    else:
        out=HERE.parent/"Flight16_Publish_v4.rbxlx"
    assert not Path(str(out)+".lock").exists(), "Refusing to replace an open place"
    files=sorted(source.glob("*.luau"))
    compiler=ROOT/"work"/"booster"/"runtime"/"luau"/"luau-compile.exe"
    if compiler.is_file():
        subprocess.run([str(compiler),"--null",*map(str,files)],check=True)
    sources={f.name:f.read_text(encoding="utf-8-sig") for f in files}
    assert len(sources)==39
    anchor=b'<string name="Name">Convoy</string>'
    assert place.count(anchor)==1
    pos=place.rindex(b'<Item class="ModuleScript"',0,place.index(anchor))
    place=place[:pos]+SLOTS+place[pos:]
    marker=b'<string name="Name">AfterDark</string></Properties>'
    assert place.count(marker)==1
    extra=(HERE/"Exterior.xml").read_bytes()
    assert b'RBXFEED1602' not in place and extra.startswith(b'<Item class="Folder"')
    place=place.replace(marker,marker+extra)
    data,changes=sync(place,sources)
    assert FIELDS.sub(b"",place)==FIELDS.sub(b"",data)
    assert (b'>SilentTest<' in data)==bool(test)
    assert b"rbxasset://Flight16_Stack" not in data and len(data)<100*1024*1024
    temp=out.with_suffix(".building")
    temp.write_bytes(data)
    assert temp.read_bytes()==data
    os.replace(temp,out)
    print(out.name, len(data), hashlib.sha256(data).hexdigest())
    print("Updated scripts:",", ".join(sorted(changes)))
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--test',help="Use a muted test copy such as F16_Test01.")
    build(p.parse_args().test)

