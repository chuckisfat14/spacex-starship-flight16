"""Stud-scale collision and ground dressing for the local scene. Source coordinates metres."""
from place import *
import random
def ground():
    objs=defaultdict(list);rnd=random.Random(1616)
    concrete=(161,154,143);asphalt=(71,69,66);cream=(216,212,200);dark=(66,70,71);iron=(107,106,100);ochre=(197,159,91)
    def block(n,pt,size,c=concrete,mat=816,group='Apron',hit=True,trans=0,shape=1,r=I,shadow=True,prop=''):
        pos=np.array(pt)*3.5+[0,0,117.25]
        props=partbase(pos,np.array(size)*3.5,r,hit,trans,c,mat)+token('shape',shape)+flag('CastShadow',shadow)+prop
        objs[group].append(item('Part',n,props))
    def line(n,a,b,d,c=iron,mat=1088,g='Pipe bridge',shape=2,hit=False):
        v=np.array(b)-a
        x=unit(v)
        y=unit(np.cross([0,0,1] if abs(x[2])<.95 else [1,0,0],x))
        block(n,(np.array(a)+b)*.5,(np.linalg.norm(v),d,d),c,mat,g,hit,shape=shape,r=np.stack([x,y,np.cross(x,y)],axis=1))
    for sign in [-1,1]:
        # trench cut through the middle of a raised concrete plinth
        block('Main slab',(0,-6.64,sign*34.36),(90,13.25,48.02))
        block('Approach',(sign*59.25,-6.64,0),(28.49,13.25,116.76))
        for j in range(16):
            x=-68.7+9.13*j
            for k in range(5):
                y=sign*(15.21+9.57*k)
                lum=rnd.randrange(-6,8)
                block('Panel',(x,-.059,y),(9.104,.119,9.534),tuple(a+lum for a in concrete),816,hit=False,shadow=False)
        for j in range(6):
            block('Setback',(sign*(76+5.6*j),-7.2-j,.0),(5.58,12.7-2*j,116.76),(154-j*3,148-j*3,138-j*3))
            block('Berm',(0,-7.2-j,sign*(61.17+5.6*j)),(152+j*11.2,12.7-j*2,5.58),(152,145,132))
        for j in range(2):
            x=sign*(13.8+j*.4)
            block('Service stripe',(x,.006,sign*27.8),(.137,.013,30.1),cream if j==0 else ochre,256,hit=False)
        # Credible protected path across the table, with simple walkable step and trench edge colliders.
        block('Side lining',(0,-5.85,sign*9.27),(89.98,11.75,2.02),group='Collision',trans=1)
        block('Bearing bridge',(0,1.37,sign*8.012),(20.68,2.84,4.64),group='Collision',trans=1)
        block('Mount cheeks',(sign*8.012,1.37,0),(4.64,2.84,11.37),group='Collision',trans=1)
        for j in range(14): block('Steps',(7.65,.102*(j+1),sign*(14.8-.331*j)),(2.06,.204*(j+1),.339),iron,1088,group='Inspection stairs')
        for x in (6.606,8.692):
            line("Handrail",(x,1.13,sign*14.8),(x,3.861,sign*10.47),.056,ochre,g='Inspection stairs')
            for j in (0,4,9,13):
                line('Post',(x,.201*(j+1),sign*(14.8-.331*j)),(x,1.13+.21*j,sign*(14.8-.331*j)),.046,iron,g='Inspection stairs')
        for y in (-15,15):
            block('Service lane',(sign*59.09,.011,y),(27.25,.018,6.1),(110,107,101),816,hit=False)
            for i in range(5):
                block('Marking',(sign*(49.14+i*5),.024,y),(2.5,.016,.142),cream,256,hit=False)
    block('Bunker',(0,3.08,-15.52),(18,6.15,10.21),group='Collision',trans=1)
    block('Trench',(0,-12.34,0),(90,1,16.52),group='Collision',trans=1)
    block('Pedestal',(0,2.31,-33.5),(15.2,4.63,15.2),group='Collision',trans=1)
    block('Open mount',(0,3.385,0),(7,12.5,12.5),group='Collision',trans=1,shape=2,r=np.array([[0,-1,0],[1,0,0],[0,0,1]]))
    # Tank shapes from the supplied aerial and side references, representative spacing only.
    for sign in (-1,1):
        baseZ=-156 if sign==-1 else -245
        centerX=74 if sign==-1 else -46
        block('Storage slab',(centerX,-12.5,baseZ),(93,1.36,65),concrete,816,'Tank farm')
        for i in range(11):
            x=centerX+(i-5)*7.05
            c=tuple(a+rnd.randint(-4,4) for a in cream)
            line('Insulated vessel',(x,-8,baseZ-19),(x,-8,baseZ+19),5.83,c,256,'Tank farm',hit=True)
            for s in (-1,1):
                block('Elliptical head',(x,-8,baseZ+s*19),(5.805,5.805,4.19),c,256,'Tank farm',False,shape=0)
                block('Saddle',(x,-10.621,baseZ+s*13.4),(5.01,2.22,1.248),concrete,816,'Tank farm')
                line('Inlet',(x,-8,baseZ+s*20),(x,-8,baseZ+s*23.36),.486,iron,g='Tank farm')
                line('Band',(x,-8,baseZ+s*13.27),(x,-8,baseZ+s*13.53),5.91,(181,180,174),g='Tank farm')
        for s in (-1,1):
            line('Manifold',(centerX-40,-8,baseZ+23.36*s),(centerX+40,-8,baseZ+23.36*s),.81,cream,g='Tank farm')
    for k in range(5):
        x=-38.5+1.4*k
        for height in (-8.94,-7.61):
            line('Feed',(x,height,-214),(x,height,-85),.91-.103*k,cream if k%2==0 else iron)
            line('Elbow',(x,height,-86),(x,.89,-54),.91-.103*k,cream if k%2==0 else iron)
    for k in range(16):
        z=-89-k*8
        for x in (-39.37,-31.829):block('Trestle',(x,-9.88,z),(.386,6.19,.388),dark,1088,'Pipe bridge')
        for height in (-9.67,-8.31):block('Rack',(-35.63,height,z),(8.26,.29,.484),iron,1088,'Pipe bridge')
    # Existing horizon context only. No other launch installations are represented.
    for j in range(8):
        x=-138-8.31*j
        line('Deluge vessel',(x,-12.14,-107),(x,5.91,-107),7.24,(186,186,177),g='Tank farm')
        block('Cap',(x,5.91,-107),(7.19,3.41,7.19),(183,182,173),1088,'Tank farm',False,shape=0)
        for z in (-9.4,2.4,5.95):line('Seam',(x,z,-107),(x,z+.115,-107),7.295,iron,g='Tank farm')
    # Access road and coastal flats. Ground extends past both fictional impact points.
    for j in range(-3,6):
        x=j*500
        block('Access',(x,-12.86,-306),(500,.19,15.78),asphalt,1376,'Coast',False)
        for dz in (-7.13,7.13):
            block('Verge',(x,-12.754,-306+dz),(499.96,.02,.159),cream,256,'Coast',False)
        for k in range(-3,3):
            z=k*500
            if k>0:
                block('Gulf',(x,-14.51,z),(500,2.01,500),(46,114,132),272,'Gulf',False,shadow=False,prop=f('Reflectance',.18))
            else:
                block('Coastal sand',(x,-13.858,z),(500,1.62,500),(166,145,111),1296,'Coast',True,shadow=False)
        block('Foreshore',(x,-13.36,219),(500,.71,60),(195,178,143),1296,'Coast',False,shadow=False)
        for k in range(7):
            z=252+2.45*k*k
            c=(113-8*k,165-6*k,164-4*k)
            block('Shallows',(x,-13.62,z),(500,.321,3.32+3.62*k),c,272,'Gulf',False,shadow=False)
    for k in range(305):
        x=rnd.uniform(-780,1600);z=rnd.uniform(-794,218)
        if abs(z+306)<42 or (abs(x)<245 and -280<z<100) or (x>200 and abs(z)<98):continue
        size=rnd.uniform(29,110)
        tone=rnd.randrange(-22,16)
        block('Low scrub',(x,-16.92,z),(size*2,rnd.uniform(8.6,16.1),size*.55),(109+tone,106+tone,66+tone//2),1280,'Coast',False,shape=0)
    for k in range(42):
        x=rnd.uniform(-675,1800)
        block('Shorebreak',(x,-13.412,rnd.uniform(247,310)),(rnd.uniform(9,94),.11,rnd.uniform(.4,2.5)),(192,222,209),272,'Gulf',False,shadow=False)
    # Central access and long hardstand. Circumferential mast lights are simplified background dressing.
    for s in (-1,1):
        for k in (-1,1):
            q=(s*65,k*45)
            line('Mast',(q[0],0,q[1]),(q[0],20,q[1]),.224,dark,g='Apron')
            block('Luminaire',(q[0],20,q[1]),(2.21,.96,.61),iron,1088)
            for i in range(-1,2):
                block('Lens',(q[0]+.66*i,19.938,q[1]-k*.32),(.55,.61,.083),(248,222,178),288,hit=False)
    return model("Starbase",''.join(folder(n,''.join(group)) for n,group in objs.items() if n not in ('Gulf','Coast','Tank farm','Pipe bridge')))

