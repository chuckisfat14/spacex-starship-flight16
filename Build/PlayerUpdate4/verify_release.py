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
release=(root.parent/'Flight16_Publish_v4.rbxlx').read_bytes()
previous=(root.parent/'Flight16_Publish_v3.rbxlx').read_bytes()
assert hashlib.sha256(previous).hexdigest()=='3009d4762465c3e377a6d08d716f72bf3362efa7e6ff4e8ce1d855c5a8be293e'
plain=FIELDS.sub(b'',release)
slots=FIELDS.sub(b'',SLOTS)
assert plain.count(slots)==1 and plain==FIELDS.sub(b'',previous)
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
changed={k for k in sc if sc[k][0]!=old[k][0]}
assert changed=={'Flight16.client.luau','Rider.luau','Soundtrack.luau','Overlay.luau','Instruments.luau','Road.luau','Traffic.luau'},changed
assert sc['Flight16.client.luau'][0]==old['Flight16.client.luau'][0].replace('PublishHD-3','PublishHD-4')
print('Only boarding, sound, menu layout, road elevations, traffic and the version label changed from v3.')
doc=ET.fromstring(release)
refs=[a.get('referent') for a in doc.iter("Item")]
assert len(refs)==len(set(refs))
assert not re.findall(rb'rbxasset://Flight16_Stack|>SilentTest<|file:///(?:[A-Za-z]:)',release)
assert b'PublishHD-4' in release
print(len(refs),'unique items,',len(sc),'scripts identical. Added',len(extra),'bytes of lighting.')
assert hashlib.sha256(base).hexdigest()=='cbc8d928bbfa257269a021293eb8e6014d517eb751f59039a698e3d3cda711e4'
assert len(release)<100*1024*1024
print("No test marker or local pack dependency in release.")
print('Old and new',hashlib.sha256(base).hexdigest(),hashlib.sha256(release).hexdigest())
