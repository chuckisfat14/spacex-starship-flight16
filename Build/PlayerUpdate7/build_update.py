"""Build a standalone v7 from the published v6 XML and the local source mirror.

No network or Roblox credentials required. --test adds the private mute marker
and changes the destination. That copy must never be used as a release.
"""
import argparse
import base64
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys
from xml.etree import ElementTree as ET

here=Path(__file__).resolve().parent
base=here.parent
root=base.parent
sys.path.insert(0,str(root/'tools'))
from studio import sync, index, FIELDS

def item(kind,name,ref):
    x=ET.Element('Item',{'class':kind,'referent':'RBX'+f'{0xFF167000+ref:032X}'})
    prop=ET.SubElement(x,'Properties')
    ET.SubElement(prop,'string',name='Name').text=name
    return x

def weather():
    packed=(here/'Clouds.packed').read_bytes()
    assert packed[:4]==bytes.fromhex('28b52ffd')
    coded=base64.b64encode(packed).decode('ascii')
    folder=item('Folder','CloudField',100)
    for i,offset in enumerate(range(0,len(coded),160000),1):
        leaf=item('StringValue',str(i),100+i)
        ET.SubElement(leaf.find('Properties'),'string',name='Value').text=coded[offset:offset+160000]
        folder.append(leaf)
    return ET.tostring(folder)

def build(test):
    original=(base/'Flight16_Publish_v6.rbxlx').read_bytes()
    assert hashlib.sha256(original).hexdigest()=='84111d4c4ed6ffde7f9bf3858b2ebb249ea3510d1622f7ff33bb37845b5b1294'
    files=sorted((here/'Source').glob('*.luau'))
    compiler=root/'work/booster/runtime/luau/luau-compile.exe'
    if compiler.is_file():
        subprocess.run([str(compiler),'--null',*map(str,files),*map(str,(here/'Checks').glob('*.luau'))],check=True)
    sources={f.name:f.read_text(encoding='utf-8-sig') for f in files}
    old=index(original)
    assert old.keys()<=sources.keys()
    added=set(sources)-set(old)
    assert {'CloudDeck.luau','Propellant.luau'} <= added
    changes=weather()
    for i,file in enumerate(sorted(added),1):
        name=file.removesuffix('.luau')
        assert re.fullmatch('[a-zA-Z][a-zA-Z0-9_]*',name)
        obj=item('ModuleScript',name,i)
        ET.SubElement(obj.find('Properties'),'ProtectedString',name='Source').text='-- Studio module'
        changes+=ET.tostring(obj)
    if test:
        assert re.fullmatch('F16_Test[0-9]{2}',test)
        qa=(base/'PublishQA/Flight16_HD_Test.rbxlx').read_bytes()
        offset=qa.index(b'>SilentTest<')
        marker=qa[qa.rindex(b'<Item ',0,offset):qa.index(b'</Item>',offset)+7]
        assert ET.fromstring(marker).findtext('Properties/bool[@name="Value"]')=='true'
        changes+=marker
        out=here/(test+'.rbxlx')
    else:
        out=base/'Flight16_Publish_v7_1.rbxlx'
    assert not Path(str(out)+'.lock').exists(),'Place is open'
    anchor=b'<string name="Name">EngineMix</string>'
    assert original.count(anchor)==1
    at=original.rindex(b'<Item class="ModuleScript"',0,original.index(anchor))
    injected=original[:at]+changes+original[at:]
    data,changed=sync(injected,sources)
    assert FIELDS.sub(b'',data)==FIELDS.sub(b'',injected)
    doc=ET.fromstring(data)
    refs=[x.get('referent') for x in doc.iter('Item')]
    assert len(refs)==len(set(refs))
    rs=doc.find('.//Item[@class="ReplicatedStorage"]')
    assert rs is not None and len(rs.findall('./Item[@class="Folder"]/Item[@class="Sound"]'))==4
    assert (b'>SilentTest<' in data)==bool(test)
    assert b'rbxasset://Flight16_Stack' not in data and data.count(b'rbxassetid://')==4
    assert b'PublishHD-7.1' in data and len(data)<100*1024*1024
    temp=out.with_suffix('.building')
    temp.write_bytes(data)
    assert temp.read_bytes()==data
    os.replace(temp,out)
    print(out.name,len(data),hashlib.sha256(data).hexdigest())
    print("Changed:",', '.join(sorted(changed)))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--test',help='Write a muted Studio test, e.g. F16_Test71.')
    args=p.parse_args()
    build(args.test)
