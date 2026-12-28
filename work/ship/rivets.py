from exterior import *
def dotted_band(a0,a1,z1,z2,k,n,rows=1,rad=.01):
    m=Mesh()
    for j in range(n):
        a=lerp(a0,a1,(j+.5)/n)
        for v in range(rows):
            z=lerp(z1,z2,(v+.5)/rows)
            p=Vec(skin(a,z,.002))
            m.rod(p-az(a)*.005,p+az(a)*.0045,rad,k,6,smooth=False)
    return m
def witness(owner,key,m,deps='F2'):return detail(m,owner+'_'+key,FX,owner,deps)
def fasten():
    # Narrow longitudinal witness trains around the leeward opening.
    for i,z,h,n in [(19,33.85,1.758,5),(20,36.21,.65,3),(21,37.51,1.64,5)]:
        m=Mesh()
        for j in range(-20,21):
            if i==20 and abs(j)>15:continue
            a=pi+radians(j*3.4)
            for v in range(n):
                zc=z+h*((v+.5)/n-.5)
                p=Vec(pos(a,zc,R+.0015))
                m.box(p,(.011,.131,.008),PANEL,axes(a))
                for d in [-.083,.083]:
                    q=p+Z*d
                    m.rod(q-az(a)*.004,q+az(a)*.007,.012,GRAPHITE,6,smooth=False)
        witness(hull_id(i),'Witness',m)
    for j,(z0,z1,n) in enumerate([(34.556,34.648,2),(36.475,36.562,2),(36.665,36.748,2),(38.222,38.32,2)]):
        i=ceil(z0/PITCH)
        m=dotted_band(radians(108),radians(252),z0,z1,GRAPHITE,111,n,.0125)
        witness(hull_id(i),'Spots%d'%j,m)
    # Visible inset finger pattern above the ship mark. Follow the ogive,
    # so all ridges remain seated on the sheet in the flare.
    m=Mesh()
    for j in range(49):
        a=lerp(radians(105),radians(255),j/48)
        p0=Vec(skin(a,43.015,.003))
        p1=Vec(skin(a,43.506,.003))
        m.beam(p0,p1,.019,.012,PANEL)
        for p in [p0,p1]:m.rod(p-az(a)*.009,p+az(a)*.008,.012,GRAPHITE,6)
    witness(nose_id(2),'Stitches',m)
    # Short flat angled return plates below the external ducts.
    for s in [-1,1]:
        a=pi-asin(s*1.46/R);u,w=tang(a),az(a)
        m=Mesh()
        rows=[]
        for z,wd,h in [(3.305,.455,.354),(3.481,.454,.428),(3.823,.142,.438),(3.903,.062,.426)]:
            p=w*(R-.035+h)+Z*z
            rows.append([p+u*x+w*y for x,y in [(-wd,-.345),(wd,-.345),(wd,.012),(-wd,.012)]])
        m.loft(rows,PANEL)
        for x in [-.355,-.18,0,.18,.355]:
            q=u*x+w*(R+.421-.035)+Z*3.462
            m.rod(q-w*.022,q+w*.02,.021,BRIGHT,6,smooth=False)
        witness(race_id(s),'Apron',m)

