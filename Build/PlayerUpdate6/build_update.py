"""Build v6 over the unchanged v5 XML. Use --local only for offline Studio checks."""
import argparse, hashlib, json, os, subprocess, sys, re, wave
from pathlib import Path
from xml.etree import ElementTree as ET
here=Path(__file__).resolve().parent
base=here.parent
root=base.parent
sys.path.insert(0,str(root/'tools'))
from studio import sync, index, FIELDS
takes={'01-Flame-Trench':'d2e7eb9ea8ba531b79e8228f24d756fd72a18bb78585496c8776f2010c1eaa62',
       '03-Shock-Front':'0aa8fe0d98ca145aad6c70ef0b74653325c41ec408b798ec5fe8b8e72d3eb440',
       '07-Thirty-Three':'2f027135d0a16b300afc8823642341c0cc27382b9b7e79a3077372b875a234d9',
       '10-Ground-Shaker':'30164b841878a9f5a7382cf0083b5fadd2cba055a1a373415cfbd6bc14e038f9'}
def recordings(local):
    if not local:
        ids=json.loads((here/'assets.json').read_text(encoding='utf-8-sig'))
        assert set(ids)==set(takes) and len(set(ids.values()))==4
        assert all(re.fullmatch(r'[1-9][0-9]{5,18}',str(i)) for i in ids.values())
    bank=ET.Element("Item",{"class":"Folder","referent":"RBX"+f'{0xFF166000:032X}'})
    ET.SubElement(ET.SubElement(bank,'Properties'),'string',name='Name').text='EngineRecordings'
    for i,(key,digest) in enumerate(takes.items(),1):
        file=here/'Audio'/(key+'.wav')
        assert hashlib.sha256(file.read_bytes()).hexdigest()==digest,key
        with wave.open(str(file)) as w:
            assert (w.getnchannels(),w.getframerate(),w.getnframes(),w.getsampwidth())==(2,48000,576000,2)
        url='rbxasset://Flight16_Stack/Audio/'+file.name if local else 'rbxassetid://'+str(ids[key])
        audio=ET.SubElement(bank,'Item',{'class':'Sound','referent':'RBX'+f'{0xFF166000+i:032X}'})
        prop=ET.SubElement(audio,'Properties')
        ET.SubElement(prop,'string',name='Name').text=key
        ET.SubElement(ET.SubElement(prop,'Content',name='SoundId'),'url').text=url
    return ET.tostring(bank)
def build(local,test):
    original=(base/'Flight16_Publish_v5.rbxlx').read_bytes()
    assert hashlib.sha256(original).hexdigest()=='a53bdf1be9cb29c791a495c7b338f0704e19d4f01cd613b1138ddb1c58be2487'
    changes=recordings(local)
    if test:
        assert re.fullmatch('F16_Test[0-9]{2}',test)
        qa=(base/'PublishQA/Flight16_HD_Test.rbxlx').read_bytes()
        offset=qa.index(b'>SilentTest<')
        marker=qa[qa.rindex(b'<Item ',0,offset):qa.index(b'</Item>',offset)+7]
        assert ET.fromstring(marker).findtext('Properties/bool[@name="Value"]')=='true'
        changes+=marker
        out=here/(test+'.rbxlx')
    else:
        out=base/('Flight16_Studio_v6.rbxlx' if local else 'Flight16_Publish_v6.rbxlx')
    assert not Path(str(out)+'.lock').exists(),'Place is open'
    anchor=b'<string name="Name">EngineMix</string>'
    assert original.count(anchor)==1
    at=original.rindex(b'<Item class="ModuleScript"',0,original.index(anchor))
    files=sorted((here/'Source').glob('*.luau'))
    compiler=root/'work/booster/runtime/luau/luau-compile.exe'
    if compiler.is_file():
        subprocess.run([str(compiler),'--null',*map(str,files),*map(str,(here/'Checks').glob('*.luau'))],check=True)
    sources={f.name:f.read_text(encoding='utf-8-sig') for f in files}
    data,changed=sync(original[:at]+changes+original[at:],sources)
    assert FIELDS.sub(b'',data.replace(changes,b''))==FIELDS.sub(b'',original)
    assert len(sources)==41 and set(changed)=={k+'.luau' for k in ['Cinema','EngineMix','Flight16.client','Orbit','Payload','Portable','Rig','Soundtrack']}
    doc=ET.fromstring(data)
    refs=[x.get('referent') for x in doc.iter('Item')]
    assert len(refs)==len(set(refs))
    rs=doc.find('.//Item[@class="ReplicatedStorage"]')
    assert rs is not None and len(rs.findall('./Item[@class="Folder"]/Item[@class="Sound"]'))==4
    assert (b'>SilentTest<' in data)==bool(test)
    assert (b'rbxasset://Flight16_Stack' in data)==local
    assert data.count(b'rbxassetid://')== (0 if local else 4)
    assert b'PublishHD-6' in data and len(data)<100*1024*1024
    temp=out.with_suffix('.building')
    temp.write_bytes(data)
    assert temp.read_bytes()==data
    os.replace(temp,out)
    print(out.name,len(data),hashlib.sha256(data).hexdigest())
    print("Changed:",', '.join(sorted(changed)))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--local',action='store_true',help='Read the local Flight16_Stack sound pack for Studio testing.')
    p.add_argument('--test',help='Write a muted Studio test, e.g. F16_Test62.')
    args=p.parse_args()
    build(args.local,args.test)
