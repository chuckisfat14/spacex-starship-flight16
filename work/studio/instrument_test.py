from mission_test import *
def run(n):
    with Project(f'LocalRun{n}.rbxlx') as c:
        start(c)
        try:
            key='inst'+str(n)+'_'
            for name,action in [
                ('open',"f('mode',8) jump(-5)"),
                ('menu',"f('scenes')"),
                ('sensors',"f('sensors')"),
                ('map',"f('map') f('sensors')"),
                ('both',"f('sensors')"),
                ('turn','jump(21.7)'),
                ('split','jump(42.5)'),
                ('lap',"jump(87) f('angle',4)"),
                ('transfer',"jump(119) f('angle',0)"),
                ('both2',"jump(134)"),
                ('lap2',"jump(159.6) f('angle',2)"),
                ('land',"jump(232) f('angle',0)"),
                ('occlude',"f('hide')"),('restore',"f('hide')"),
                ('choice',"f('choice',12)"),
                ('lift',"f('choice',9)"),
                ('damage',"f('choice',2)"),
                ('scenes',"f('scenes')"),
                ('strike',"f('choice',4)"),
                ('done',"f('mode',8) f('map',false) f('sensors',false) jump(120.5)")]:
                a=take(c,key+name,action,.52)
                print('UI',a.get('Instruments'),a.get('Map'),a.get('Scenario'),flush=True)
        finally:
            print(c.log()[-1454:],flush=True)
if __name__=='__main__':run(int(sys.argv[1]))
