from forge import *
from shell import addbarrel
from ceramics import heat_section
BAY='06_Skirt'
CLOSURE='S43_ThrustDeck'
CEIL=3.555
REF='P3 E2 F2'
# Local reference axis for each visible exhaust exit. Angles are clocking estimates.
def sockets():
    for i in range(6):
        vac=i<3
        a=radians(120*(i%3)+(0 if vac else 60))
        r=3.035 if vac else .985
        z=.122 if vac else .365
        yield i+1,vac,a,az(a)*r+Z*z
def sill(level=0):
    m=Mesh();n=[192,96,48,32][level]
    if level<2:
        m.lathe([(4.521,.008),(4.522,.047),(4.504,.061),(4.325,.061),(4.325,.024),(4.36,.008),(4.39,0),(4.511,0)], [SATIN,BRIGHT,GRAPHITE,BLACK,GRAPHITE,BRIGHT,SATIN,BRIGHT],n,smooth=[True,True,False,True,True,True,False,True])
        m.bandring((0,0,.082),4.448,.091,.055,GRAPHITE,n)
    else:m.bandring((0,0,.03),4.526,.17,.06,SATIN,n)
    if not level:
        for j in range(3):
            m.bolt_ring((0,0,.002),4.428+.036*(j-1),.011 if j!=1 else .018,.004,GRAPHITE if j!=1 else BRONZE,144,phase=(j%2)*pi/144)
    return m
def liner(i,level=0):
    m=Mesh()
    b=0 if i==1 else PITCH
    n=[144,88,48,32][level]
    lo=.06 if i==1 else b-.005
    hi=b+PITCH if i==1 else CEIL+.032
    m.bandring((0,0,(lo+hi)/2),4.487,.045,hi-lo,BLACK,n)
    if level<2:
        for z,hdep,w in ([(.3,.057,.086), (1.696,.1,.125),(1.82,.069,.092)] if i==1 else [(2.753,.066,.081),(3.46,.133,.137)]):
            m.bandring((0,0,z),4.458,w,hdep,GRAPHITE,n)
            if not level:m.bandring((0,0,z-hdep*.4),4.446-w+.006,.015,.024,BLACK,n)
    return m
def stringers(i,level=0):
    m=Mesh();n=180 if not level else 90
    z0,z1=(.096,1.813) if i==1 else (1.847,3.52)
    for j in range(n):
        a=j*tau/n;U,V,N=axes(a)
        p=N*4.405+Z*((z0+z1)*.5)
        m.box(p,(.043 if j%5 else .061,z1-z0,.084),GRAPHITE if j%5 else BLACK,(U,V,N))
        if level:continue
        m.box(p-N*.044,(.06 if j%5 else .077,z1-z0,.017),BLACK if j%5 else GRAPHITE,(U,V,N))
        if i==1:
            m.box(N*4.392+Z*.134,(.079,.072,.082),GRAPHITE,(U,V,N))
            m.rod(N*4.343+Z*.135,N*4.369+Z*.135,.015,SATIN,6,smooth=False)
    return m
def plate(level=0):
    m=Mesh()
    n=[144,88,48,24][level]
    m.rod((0,0,CEIL),(0,0,CEIL+.106),4.462,GRAPHITE,n)
    if level>=2:return m
    for r,d,z,k in [(4.38,.116,.104,BLACK),(4.21,.076,.040,PANEL),(2.01,.09,.054,BLACK)]:
        m.bandring(Z*(CEIL-z*.4),r,d,z,k,n)
    m.rod(Z*(CEIL-.022),Z*CEIL,1.934,SATIN,n)
    for _,vac,a,p in sockets():
        p.z=CEIL
        m.rod(p-Z*.075,p+Z*.005,.672 if vac else .60,BLACK,48 if not level else 28)
        m.bandring(p-Z*.082,.50,.18,.045,PANEL,36 if not level else 16)
        if not level:m.bolt_ring(p-Z*.108,.431,.025,.024,BRIGHT,16,phase=a)
    return m
def join_skins():
    totals={}
    for i in (1,2):
        ob=addbarrel(i)
        totals[ob.name]=heat_section(-i)
        newpart(ob,'Lining',liner(i),REF)
        newpart(ob,'Stringers',stringers(i),REF)
    newpart(hull_id(1),'Heel',sill(),REF)
    c=Mesh(COL)
    c.rod(Z*(CEIL-.070),Z*(CEIL+.105),4.425,n=24)
    ob=primary(plate(),CLOSURE,BAY,(0,0,CEIL+.028),REF,c)
    ob['breakout']='axial'
    ob['approximation']='Outer appearance and mounting plane only. Hidden load paths omitted.'
    return totals

