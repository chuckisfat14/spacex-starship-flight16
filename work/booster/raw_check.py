"""Inspect FBX numeric units and parent/child transforms before import."""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from params import *
from io_scene_fbx import parse_fbx
def child(node,name):return next(e for e in node.elems if e.id==name)
def props(node):return {e.props[0].decode():e.props[4:] for e in child(node,b'Properties70').elems if e.id==b'P'}
def getfile(path):
    root,version=parse_fbx.parse(str(path))
    settings=props(child(root,b'GlobalSettings'))
    print('Version',version,'Global unit scale:',settings.get('UnitScaleFactor'),'up axis',settings.get('UpAxis'))
    objects=child(root,b'Objects')
    for elem in objects.elems:
        if elem.id!=b'Model':continue
        name=elem.props[1].split(b'\x00')[0].decode()
        if name not in ['B23_Booster','B23_Ship_Interface','B23_Contact_R','B23_Tank_Lower_01','B23_Fin_L','B23_Exit_04']:continue
        p=props(elem)
        print(name,'T',p.get('Lcl Translation'),'Rot',p.get('Lcl Rotation'),'S',p.get('Lcl Scaling'))
    for elem in objects.elems:
        if elem.id!=b'Geometry':continue
        name=elem.props[1].split(b'\x00')[0].decode()
        if 'Tank_Lower_01' not in name:continue
        pts=child(elem,b'Vertices').props[0]
        print(name,'sizes',[(min(pts[i::3]),max(pts[i::3])) for i in range(3)])
if __name__=='__main__':
    getfile(W/'test'/'B23_preview.fbx')

