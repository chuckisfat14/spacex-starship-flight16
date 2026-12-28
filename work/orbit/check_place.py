"""Verify the orbital camera in a saved .rbxlx or preflight its XML in both templates without writing a place."""
from pathlib import Path
import sys,html,hashlib,xml.etree.ElementTree as ET
import assets
from place import item,txt
base=Path(__file__).resolve().parent
studio=base.parent/'studio'
expected=(studio/'Orbit.luau').read_text(encoding='utf-8')
maps=assets.xml()
def child(node,key):
    matches=[entry for entry in node.findall('Item') if entry.findtext("Properties/string[@name='Name']")==key]
    assert len(matches)==1,(key,len(matches))
    return matches[0]
def test(file,template=False):
    s=file.read_text(encoding='utf-8')
    if template:
        index=s.index('</Properties>',s.index('<Item class="ReplicatedStorage"'))+len('</Properties>')
        code=item('ModuleScript','Orbit','<ProtectedString name="Source">'+html.escape(expected,quote=False)+'</ProtectedString>',ref='RBX04316FEE'+'F'*24)
        s=s[:index]+code+maps+s[index:]
    root=ET.fromstring(s)
    refs=[n.attrib['referent'] for n in root.iter('Item')]
    assert len(set(refs))==len(refs)
    rs=root.find("./Item[@class='ReplicatedStorage']")
    assert rs is not None
    module=child(rs,'Orbit')
    assert module.attrib['class']=='ModuleScript'
    assert module.findtext("Properties/ProtectedString[@name='Source']")==expected,'Orbit module differs from source'
    assert s.count(maps)==1,'OrbitData changed in transit'
    assert len(child(rs,'OrbitData').findall('Item'))==38
    for name in ('Nozzles','Portable'):
        assert child(rs,name).attrib['class']=='ModuleScript'
    if not template:
        for name in ('Cinema','Rider','Recovery'):
            assert child(rs,name).attrib['class']=='ModuleScript'
        assert 'require(rs.Orbit).new' in s
    print(file.name,'preflight only' if template else 'saved place',len(refs),'distinct items, all 38 maps and script verified')
if __name__=='__main__':
    if len(sys.argv)==1:
        for n in (29,30):test(studio/f'LocalRun{n}Final.rbxlx',True)
    else:
        for path in sys.argv[1:]:test(Path(path))
