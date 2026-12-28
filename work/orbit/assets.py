"""Embed the camera maps in either local place. No uploaded or remote assets."""
from pathlib import Path
import sys,base64,itertools
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'studio'))
from place import item,txt
def xml():
    ids=itertools.count(1)
    def node(t,name,props='',children=''):
        return item(t,name,props,children,ref='RBX04316FEE'+f'{next(ids):024X}')
    def addmap(name):
        data=base64.b64encode((HERE/'wide'/f'{name}.zst').read_bytes()).decode('ascii')
        if len(data)<128000: return node('StringValue',name,txt('Value',data))
        return node('Folder',name,'',''.join(node('StringValue',str(j//128000+1),txt('Value',data[j:j+128000])) for j in range(0,len(data),128000)))
    sets=[f'{pref}{i:02d}' for i in range(16) for pref in 'TC']+['Air','Sky','Sun','Jet','Boca','Heat']
    return node('Folder','OrbitData','',''.join(addmap(key) for key in sets))
def add(rs):
    return rs+xml()
if __name__=='__main__':
    import xml.etree.ElementTree as ET
    x=xml()
    doc=ET.fromstring(x)
    ids=[i.get('referent') for i in doc.iter('Item')]
    assert len(ids)==len(set(ids)) and all(len(r)==35 for r in ids)
    assert len(doc.findall('Item'))==38
    print('OrbitData bytes',len(x),'XML Items',len(ids))
