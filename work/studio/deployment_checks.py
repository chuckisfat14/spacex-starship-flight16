from mission_test import *
from pathlib import Path
times=[80.28,83.58,85.28,85.9,86.15,86.75,87.62,88.2,89.82,91.24,93.77,94.66,96.19,98.11,99.06,100.94,104.55,106.97,111.3,114.5,116.91,119.46,121.78,123.83,124.39,125.52,126.04,126.97,127.93,129.21,131.88]
def label(t):return f'{round(t*100):05}'
def shots(c,n,times,mode=6):
    base=here/f'flight{n}';base.mkdir(exist_ok=True)
    prefix=f'flight{n}/D{mode}_'
    fire(c,"f('mode',8) f('lighting',0) f('angle',"+str(mode)+") f('sensors',false) f('map',false) jump("+str(times[0])+")",.88)
    for t in times:
        a=take(c,prefix+label(t),f"jump({t})",.27)
    print(c.log()[-730:])
if __name__=='__main__':
    n=sys.argv[1]
    with Project(f'LocalRun{n}.rbxlx') as c:
        start(c)
        shots(c,n,([float(v) for v in sys.argv[3:]] if len(sys.argv)>3 else times),int(sys.argv[2]))

