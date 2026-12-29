"""Check the Studio HD place, embedded light geometry and every script."""
from pathlib import Path
from xml.etree import ElementTree as ET
import re,hashlib,sys
import argparse
root=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--test",help="Check an unsaved muted QA build, for example F16_Test05.")
args=parser.parse_args()
sys.path.insert(0,str(root.parents[1]/'tools'))
from studio import index,FIELDS
from build_update import SLOTS
base=(root.parent/'Flight16_Publish.rbxlx').read_bytes()
release=(root.parent/'Flight16_Publish_v5.rbxlx').read_bytes()
previous=(root.parent/'Flight16_Publish_v4.rbxlx').read_bytes()
assert hashlib.sha256(previous).hexdigest()=='7d24bb2b729d33de0e588f1a20ee52706d5c3a6440b5db341b8009b0e74b5d98'
plain=FIELDS.sub(b'',release)
slots=FIELDS.sub(b'',SLOTS)
previous_slots=slots[:slots.index(b'<Item ',slots.index(b'TrafficLanes'))]
assert plain.count(slots)==1 and plain.replace(slots,previous_slots)==FIELDS.sub(b'',previous)
if args.test:
    assert re.fullmatch(r"F16_Test[0-9]{2}",args.test)
    control=(root/(args.test+".rbxlx")).read_bytes()
    silent=control.find(b'>SilentTest<')
    assert silent>0
    a,b=control.rfind(b'<Item ',0,silent),control.find(b'</Item>',silent)+len(b'</Item>')
    marker=ET.fromstring(control[a:b])
    assert marker.attrib['class']=='BoolValue' and marker.findtext("Properties/bool[@name='Value']")=='true'
    assert control[:a]+control[b:]==release
    print("Removing only the muted test marker makes the two places identical.")
extra=(root/'Exterior.xml').read_bytes()
assert release.count(extra)==1
assert plain.replace(slots,b'').replace(extra,b'')==FIELDS.sub(b'',base)
sc=index(release)
assert {k:x[0] for k,x in sc.items()}=={p.name:p.read_text(encoding='utf-8-sig') for p in (root/'Source').glob('*.luau')}
old=index(previous)
assert set(sc)-set(old)=={'EngineMix.luau','ShipVents.luau'}
changed={k for k in old if sc[k][0]!=old[k][0]}
assert changed=={'Flight16.client.luau','Soundtrack.luau','Overlay.luau','FreeCam.luau','Cinema.luau','Effects.luau'},changed
print('Verified six updated scripts and the new EngineMix and ShipVents modules against HD v4.')
doc=ET.fromstring(release)
refs=[a.get('referent') for a in doc.iter("Item")]
assert len(refs)==len(set(refs))
assert not re.findall(rb'rbxasset://Flight16_Stack|>SilentTest<|file:///(?:[A-Za-z]:)',release)
assert b'PublishHD-5' in release
print(len(refs),'unique items,',len(sc),'scripts identical. Added',len(extra),'bytes of lighting.')
assert hashlib.sha256(base).hexdigest()=='cbc8d928bbfa257269a021293eb8e6014d517eb751f59039a698e3d3cda711e4'
assert len(release)<100*1024*1024
print("No test marker or local pack dependency in release.")
print('Old and new',hashlib.sha256(base).hexdigest(),hashlib.sha256(release).hexdigest())
