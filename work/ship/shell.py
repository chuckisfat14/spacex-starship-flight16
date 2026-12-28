from forge import *
def cylinder_section(i,level=0):
    lo=PITCH*(i-1);hi=lo+PITCH
    m=Mesh(STEEL)
    n=[192,96,48,32][level]
    if not level:
        tube=[(R-.009,lo+.002),(R-.002,lo+.007),(R+.0022,lo+.015),(R,lo+.025),(R,hi-.027),(R+.0012,hi-.015),(R-.003,hi-.006),(R-.009,hi-.002),(R-.033,hi-.002),(R-.033,lo+.002)]
    elif level==1:
        tube=[(R-.002,lo+.001),(R,lo+.028),(R,hi-.027),(R-.002,hi-.001),(R-.045,hi-.001),(R-.045,lo+.001)]
    else:tube=[(R,lo+.002),(R,hi-.002),(R-.055,hi-.002),(R-.055,lo+.002)]
    def mapper(k,j):
        u=k/(n//4)%1
        phase=(i*7+k//(n//4))%4
        def uv(t):return (phase+.001+.998*(tube[t%len(tube)][1]-lo)/PITCH)/4
        u1=u+4/n
        v=uv(j);vv=uv(j+1)
        if abs(v-vv)<.000012:vv=v+(.0025 if v<.8 else -.0025)
        return [(u,v),(u1,v),(u1,vv),(u,vv)]
    m.lathe(tube,0,n,mapper=mapper,smooth=[abs(tube[j][1]-tube[(j+1)%len(tube)][1])>1e-6 for j in range(len(tube))])
    return m
def addbarrel(i):
    name=hull_id(i);z=(i-.5)*PITCH
    m=cylinder_section(i)
    proxy=Mesh(COL)
    if i>2:proxy.rod((0,0,z-PITCH/2),(0,0,z+PITCH/2),R+.026,n=24)
    else:proxy.bandring((0,0,z),R+.023,.145,PITCH,n=24)
    ob=primary(m,name,zone(i),(0,0,z),'P1 P4 M R1 E3',proxy)
    ob['datum_m']=z;ob['pitch_m']=PITCH;ob['breakout']='radial'
    return ob
def nose_section(i,level=0):
    m=Mesh(STEEL)
    lo=NOSE[i];hi=NOSE[i+1]
    n=[176,80,48,24][level];apex=i==7
    if apex:
        hi=H-.00040
        n=[120,68,40,24][level]
    zz=arc(lo+.0011,hi-.0011 if not apex else hi,[6 if not apex else 24,4 if not apex else 13,3 if not apex else 8,2 if not apex else 5][level])
    if apex and level<2:
        zz=sorted(set(zz+[JOIN,H-.175,H-.06,H-.016,H-.006,H-.0016]))
    rz=[skinrz(z,0) for z in zz]
    nest=[skinrz(z,-.034) for z in reversed(zz)]
    if apex:
        nest[0]=(.013,rz[-1][1]-.035)
    profile=rz+nest
    # avoid metric discontinuities at changes in curvature
    def mapper(k,j):
        rep=4 if i<=4 else 2 if i<=6 else 1
        u=k/(n//rep)%1;a=(i+k//(n//rep))%4
        def vv(t):return (a+.002+.996*(zz[t if t<len(zz) else len(profile)-1-t]-lo)/(hi-lo))*.25
        v=vv(j);w=vv((j+1)%len(profile));u1=u+rep/n
        if abs(v-w)<.00001:w=v+(.002 if v<.95 else -.002)
        return [(u,v),(u1,v),(u1,w),(u,w)]
    if apex:
        # Span the pole with a pair of closing faces so an exposed cap is also solid.
        rows=[m.vert([(r*x,r*y,z) for x,y in circle(n)]) for r,z in profile]
        for j in range(len(rows)):
            if j==len(zz)-1:
                m.face(rows[j]);m.face(rows[j+1][::-1])
            else:m.band(rows[j],rows[(j+1)%len(rows)],0,j!=len(rows)-1,uvfn=lambda k:mapper(k,j))
    else:m.lathe(profile,0,n,smooth=[j not in (len(zz)-1,len(profile)-1) for j in range(len(profile))],mapper=mapper)
    return m
def addnose(i):
    name=nose_id(i);lo=NOSE[i];hi=NOSE[i+1]
    pivot=(0,0,(lo+hi)*.5)
    proxy=Mesh(COL);proxy.rod((0,0,lo),(0,0,hi),radius(lo)+.018,n=24,r1=max(.108,radius(hi)+.018))
    ob=primary(nose_section(i),name,'03_Nose',pivot,'P2 P4 P5 F1 F2 E1',proxy)
    ob['datum_m']=pivot[-1];ob['breakout']='radial'
    return ob

