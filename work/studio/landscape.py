"""Coastal terrain tiles, navigation proxies, and portable assembly."""
from place import *
def land(portable=False):
    tiles=[]
    floors=[]
    for row in rows('Coast'):
        n=row['name']
        pos=row['ctr']
        if not portable:
            props=partbase(pos,row['size'])+content('MeshId',prefix+'Coast/'+n+'.mesh')+content('TextureID',prefix+'Coast/'+row['mat']+'.png')+vec('InitialSize',row['size'])+token('CollisionFidelity',1)+token('RenderFidelity',1)+flag('CastShadow',False)
            tiles.append(item('MeshPart',n,props))
        x,y,z=pos
        if -11000<=x/3.5<=1499 and -1450<=z/3.5<=5900:
            floors.append(item('Part',n,partbase([x,-13.048*3.5-1,z],[1750,2,1750],collide=True,trans=1)+flag("CastShadow",False)))
    shelf=item("Part","Offshore horizon",partbase([0,-2660,0],[1,1,1],col=(36,81,118))+flag('CastShadow',False),item('SpecialMesh','Curvature',token('MeshType',3)+vec('Scale',[133000,5180,133000])))
    if not portable:
        for row in rows("Scrub"):
            n=row["name"]
            props=partbase(row['ctr'],row['size'])+content('MeshId',prefix+'Scrub/'+n+'.mesh')+content('TextureID',prefix+'Coast/Scrub.png')+vec("InitialSize",row["size"])+token("CollisionFidelity",1)+token("RenderFidelity",1)+flag("CastShadow",True)
            tiles.append(item('MeshPart',n,props))
    return shelf+model("Foreshore",''.join(tiles))+folder("Ground collision",''.join(floors))

