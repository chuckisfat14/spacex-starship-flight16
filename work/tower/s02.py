"""Pad 2 open chevron frame. No legacy launch stool or booster hardware."""
from geom import *
L=math.sqrt(2)*D
def found(b):
    pad=b.part('Foundations','base',role='Ground plinth, apron and two-level fixed housing', source='Dec 19 launch-pad silhouette and Pad 2 base views. Openings approximated.')
    pad.box((0,0,.25),(14.6,14.6,.5),'concrete',2,.13,pi/4)
    pad.box((0,0,.68),(13.96,13.96,.36),'steel',2,.10,pi/4)
    for z in (4.96,9.87):
        pad.box((0,0,z),(13.8,13.8,.30),'alloy',2,.07,pi/4)
        pad.box((0,0,z-.28),(13.45,13.45,.26),'dark',1,.07,pi/4)
    for j,(x,y) in enumerate(FACEPTS):
        pad.box((x,y,5.03),(1.63,1.63,9.94),'shield',2,.07,pi/4)
        for z in (1.05,4.82,9.42):
            pad.box((x,y,z),(1.83,1.83,.32),'beam',1,.02,pi/4)
    lower=b.part('Skirt_Panels','base',role='Fixed silver armor and tapered blast apron')
    for i in (0,3):
        c,u,n,h=wall(i)
        wp=lambda a,o,z:c+u*a+n*o+Z*z
        wallpart(lower,wp(0,0,5.25),u,(L-.9,1.35,9.43),'shield',2,.08)
        for j in range(6):
            for k in range(5):
                wallpart(lower,wp((j-2.5)*1.755,.702,1.62+k*1.79),u,(1.739,.11,1.775),'shield',1,.015)
        # Apron plates follow a trapezoidal profile, no hidden vehicle mount.
        lower.profile(c+n*.55+Z*.24,u,-n,[(-1.74,0),(-.02,0),(-.06,5.00),(-1.74,.76)],L-.74,'concrete',2)
        for j in (-1,1):
            for y in [1.1,4.55,5.45,9.23]:
                wallpart(lower,wp(4.51*j,.796,y),u,(.19,.034,.36),'dark',1,.008)
    service=b.part('Access_Portals','base',role='Fixed steel rear enclosure, real access recesses')
    trim=b.part('Portal_Trim','base',detail=1)
    for i in (1,2):
        c,u,n,h=wall(i)
        loc=lambda x,y,z:c+u*x+n*y+Z*z
        wallpart(service,loc(0,1.7,.58),u,(L,3.46,1.16),'concrete',2,.055)
        for x in (-5.82,5.82):
            wallpart(service,loc(x,1.68,5.46),u,(.53,3.98,8.84),'steel',2,.04)
        for z in (4.97,9.87):
            wallpart(service,loc(0,1.78,z),u,(L+.26,4.,.42),'steel',2,.04)
            wallpart(service,loc(0,3.79,z+.18),u,(L+.26,.19,.18),'alloy',1,.018)
        for k in (0,1):
            z=2.98+4.39*k
            for x,w in ((-4.97,1.23),(.03,1.15),(5.,1.18)):
                wallpart(service,loc(x,3.39,z),u,(w,.46,4.25),'corr',2,.03)
            for x in (-2.42,2.43):
                wallpart(service,loc(x,3.44,z+1.49),u,(3.81,.47,.94),'steel',2,.05)
                wallpart(trim,loc(x,3.69,z+1.42),u,(3.62,.04,.18),'dark',1)
                for dx in (-1,1):
                    wallpart(service,loc(x+dx*1.84,2.55,z-.34),u,(.17,2.04,3.28),'dark',1)
                    wallpart(trim,loc(x+dx*1.845,3.655,z-.39),u,(.12,.17,3.28),'beam',1)
                wallpart(service,loc(x,1.59,z-.43),u,(3.83,.28,3.30),'dark',2)
                if x<0 and k==0:
                    wallpart(trim,loc(x,1.91,z-.38),u,(3.56,.17,3.16),'vent',0)
                elif x>0:
                    for off in range(3):
                        wallpart(trim,loc(x-1.1+off*1.13,2.05,z-.67),u,(1.10,.70,2.43),'steel',0,.035)
                        wallpart(trim,loc(x-1.1+off*1.13,2.417,z-.38),u,(.88,.04,1.82),'hatch',0)
                if k==1: stanchions(trim,loc(x-1.89,3.63,5.2),loc(x+1.89,3.63,5.2),space=1.3)
                else:
                    for dx in (-1.7,1.7):
                        trim.rod(loc(x+dx,3.87,.13),loc(x+dx,3.87,1.17),.095,'safety',0,10)
                        trim.rod(loc(x+dx,3.87,1.18),loc(x+dx,3.87,1.33),.095,'seal',0,10)
        wallpart(trim,loc(0,3.71,7.05),u,(.86,.15,2.67),'vent',0)
    # A shallow stepped back joint under the paired service houses.
    service.box((0,D+1.1,5.),(2.,2.25,9.95),'beam',2,.07)
    service.box((0,D+1.1,9.95),(2.22,2.4,.25),'steel',1,.04)
def legs(b):
    for j,(x,y) in enumerate(FACEPTS):
        tag=('Front','East','Rear','West')[j]
        leg=b.part(tag+'_Column','masts',role='Primary column, four exposed steel box members')
        seam=b.part(tag+'_Collars','masts',detail=1)
        bolts=b.part(tag+'_SpliceFixings','mech',detail=0)
        ux=normal((1,1,0)); uy=perp(ux)
        p=V((x,y,0))
        for k in range(8):
            z0=BASE+(ROOF-BASE)*k/8
            z1=BASE+(ROOF-BASE)*(k+1)/8
            leg.member(p+Z*z0,p+Z*z1,1.32,1.32,'steel',2,.05,ux)
            seam.box(p+Z*(z0+.18),(1.38,1.38,.38),'beam',1,.05,pi/4)
            seam.box(p+Z*(z0+.36),(1.415,1.415,.087),'alloy',1,.03,pi/4)
            if k==0:continue
            for u in (ux,uy,-ux,-uy):
                n=perp(u)
                wallpart(seam,p+Z*z0+u*.719,n,(.975,.065,.87),'steel',1,.02)
                for h in (-.29,.29):
                    for t in (-.37,-.145,.145,.37):
                        bolts.bolt(p+Z*(z0+h)+u*.753+n*t,u,.040)
        if j==2:continue
        rails=b.part(tag+'_Guideways','masts',role='Carriage skate track')
        locks=b.part(tag+'_Guide_Clips','mech',detail=0)
        radial=normal(p);tng=perp(radial)
        for d in (-1,1):
            base=p+tng*(d*.375)
            for advance,width,depth,m,lod in ((.825,.37,.54,'dark',2),(1.047,.31,.22,'alloy',1),(1.18,.197,.085,'polish',1)):
                wallpart(rails,base+radial*advance+Z*(CROWN+BASE)*.5,tng,(width,depth,CROWN-BASE),m,lod,.015)
            for k in range(N_BAYS*2):
                z=BASE+PITCH*.5*(k+.45)
                for s in (-1,1):
                    anchor=base+tng*(s*.176)+radial*.967+Z*z
                    wallpart(locks,anchor,tng,(.122,.22,.36),'beam',0,.012)
                    for r in (-.089,.089):locks.bolt(anchor+radial*.11+Z*r,radial,.034)
def frame(b):
    for face in range(4):
        c,u,n,h=wall(face)
        tag=('SE','NE','NW','SW')[face]
        loc=lambda x,y,z:c+u*x+n*y+Z*z
        cross=b.part(tag+'_Transoms','base',role='Girders at each gallery level')
        braces=b.part(tag+'_Chevrons','base',role='Main chevrons with reversed crown braces',source='SpaceX 19 December and 21 December catches • V-braces with topmost inverted')
        cuffs=b.part(tag+'_Gussets','masts',detail=1)
        bolts=b.part(tag+'_Node_Bolts','mech',detail=0)
        for i in range(N_BAYS+1):
            z=BASE+PITCH*i
            heavy=i%3==0
            t=h-.60
            cross.member(loc(-t,0,z),loc(t,0,z),.68 if heavy else .48,.55 if heavy else .42,'beam',2,.026)
            for sgn in (-1,1):
                cross.member(loc(-t,0,z+sgn*.233),loc(t,0,z+sgn*.233),.62,.062,'steel',1)
            if i==N_BAYS:continue
            inv=(i==N_BAYS-1)
            zbot=z if not inv else z+PITCH
            ztop=z+PITCH if not inv else z
            r=1 if not inv else -1
            for d in (-1,1):
                # Primary rectangular hollow members with bolted gussets.
                a=loc(d*.09,0,zbot+r*.095);v=loc(d*(h-.48),0,ztop-r*.22)
                braces.member(a,v,.455,.401,'beam',2,.044)
                for anchor in (.092,.92):
                    p=line(a,v,anchor)
                    cuffs.member(p-(v-a)*.048,p+(v-a)*.048,.498,.443,'steel',1,.03)
                for sign in (-1,1):
                    anchor=loc(d*(h-.69),sign*.284,ztop)
                    p=[(d*.086,r*.05),(d*.086,-r*1.01),(-d*.319,-r*1.01),(-d*1.075,-r*.28),(-d*1.075,r*.05)]
                    shape(cuffs,anchor,u,n,p,.060,'steel',1)
                    for j in (0,1,2,3):
                        q=anchor-u*d*(.108+.155*j)-Z*r*(.81-.155*j)+n*sign*.03
                        bolts.bolt(q,n*sign,.043)
            for sign in (-1,1):
                p=loc(0,sign*.317,zbot)
                shape(cuffs,p,u,n,[(-1.02,-r*.19),(1.02,-r*.19),(1.02,r*.60),(.71,r*.90),(-.71,r*.90),(-1.02,r*.60)],.073,'steel',1)
                for d in (-1,1):
                    for i2 in (0,1,2,3):
                        bolts.bolt(p+n*sign*.037+u*d*(.31+.19*i2)+Z*r*(.142+.182*i2),n*sign,.046)
            # Thin lateral ties leave headroom through the center service shaft.
            if i%3==1:
                cross.member(loc(-h+.7,-.69,z-.25),loc(-h+3.4,-3.15,z-.25),.17,.21,'dark',1,.015)
                cross.member(loc(h-.7,-.69,z-.25),loc(h-3.4,-3.15,z-.25),.17,.21,'dark',1,.015)
def shield(b):
    for i in (0,3):
        c,u,n,h=wall(i)
        loc=lambda a,y,z:c+u*a+n*y+Z*z
        g=b.part(f'Front_{i}_Protection','base',role='Silver lower tower heat and debris shields')
        edge=b.part(f'Front_{i}_Seams','masts',detail=1)
        joints=b.part(f'Front_{i}_Welds','mech',detail=0)
        top=BASE+PITCH*12
        wallpart(g,loc(0,.34,(BASE+top)*.5),u,(L-1.33,.18,top-BASE),'beam',2,.021)
        for j in range(12):
            for k in range(4):
                width=(L-1.43)/4.
                x=(k-1.5)*width
                z=BASE+(j+.5)*PITCH
                # Two courses per bay. Keep the outer shield intact at distance.
                wallpart(g,loc(x,.438,z),u,(width-.028,.17,PITCH-.04),'shield',2,.018)
                wallpart(edge,loc(x,.527,z),u,(width-.018,.024,.036),'steel',1,.007)
                for side in (-1,1):
                    seam=loc(x+side*(width*.5-.05),.54,z)
                    wallpart(joints,seam,u,(.025,.032,PITCH-.06),'weld',0,.004)
                    for k2 in range(6):joints.bolt(seam+n*.011+Z*(k2-2.5)*.95,n,.018)
        for a in (-1,1):
            wallpart(edge,loc(a*(h-.72),.57,(BASE+top)*.5),u,(.18,.13,top-BASE+.15),'steel',1,.015)
        wallpart(g,loc(0,.54,top),u,(L-1.28,.32,.34),'steel',1,.03)
def crown(b):
    p=b.part('Sheave_House','base',role='Flat panel enclosure around the crown block')
    grille=b.part('Crown_Louvers','masts',detail=1)
    metal=b.part('Crown_Joinery','mech',detail=1)
    cap=ROOF-CROWN
    for i in range(4):
        c,u,n,h=wall(i)
        loc=lambda a,y,z:c+u*a+n*y+Z*z
        p.member(loc(-h,.42,CROWN+.31),loc(h,.42,CROWN+.31),.52,.57,'dark',2,.035)
        p.member(loc(-h,.45,ROOF-.25),loc(h,.45,ROOF-.25),.48,.50,'steel',2,.035)
        front=i in (0,3)
        for m in range(10):
            x=(m-4.5)*(L-.82)/10.
            wallpart(p,loc(x,.36,CROWN+cap*.5),u,((L-.87)/10.,.26,cap-.73),'dark' if front else 'beam',2,.015)
            if not front:
                wallpart(grille,loc(x,.547,CROWN+cap*.5),u,((L-.93)/10.,.16,cap-.81),'vent',1,.01)
            for q in range(4):
                wallpart(metal,loc(x+(q-1.5)*.275,.65,CROWN+cap*.5),u,(.053,.063,cap-.56),'beam' if front else 'steel',0,.01)
            for z in (CROWN+.73,ROOF-.72):
                metal.bolt(loc(x,.692,z),n,.049)
        for d in (-1,1):
            wallpart(grille,loc(d*(h-.39),.65,CROWN+cap*.5),u,(.92,.17,cap-.32),'steel',1,.015)
    p.box((0,0,ROOF-.1),(13.49,13.49,.20),'plate',2,.02,pi/4)
    # Faceted, rounded corners of the roof rail ring.
    edge=[]
    for i in range(4):
        a=normal(V((*FACEPTS[i],0)))
        for j in (-1,1):edge.append(a*8.63+perp(a)*j*.829+Z*ROOF)
    for k,a in enumerate(edge):
        b0=edge[(k+1)%len(edge)]
        stanchions(metal,a,b0,h=1.0775,space=1.33,mat='alloy',d=1)
        p.member(a+Z*1.015,b0+Z*1.015,.060,.082,'beam',2)
    for k in range(-3,4):
        p.member(V((0,-5.9,ROOF-.15))+X*k*1.2,V((0,5.9,ROOF-.15))+X*k*1.2,.22,.31,'beam',1)
def build():
    for o in list(bpy.data.collections[GROUPS['guide']].objects):
        bpy.data.objects.remove(o,do_unlink=True)
    material(False)
    b=Book(2)
    found(b);legs(b);frame(b);shield(b);crown(b)
    b.commit()
