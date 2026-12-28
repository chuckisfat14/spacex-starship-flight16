"""Inspect physical meshes, nozzle vectors and satellite separations on a live scratch flight."""
from mission_test import *
def inspect(n,calls):
    assert n.isdigit() and int(n)>=63
    root=here/f'flight{n}'
    root.mkdir(exist_ok=True)
    src=(here/'orbit_test.luau').read_text('utf-8')
    with Project(f'LocalRun{n}.rbxlx') as c:
        start(c)
        fire(c,"f('mode',8) f('angle',6) jump(85)",1.32)
        try:
            for call in calls:
                print('Start',call,flush=True)
                code=src.replace('TEST_CALL',call)
                raw=c.exec(code)
                try:data=json.loads(raw)
                except ValueError:
                    print(ascii(raw[:850]),flush=True)
                    print(ascii(c.log()[-630:]),flush=True)
                    raise
                print(call,ascii(data)[:179],flush=True)
                name=call.replace('(','_').replace(')','').replace(',','-').rstrip('_')
                (root/(name+'.json')).write_text(json.dumps(data,indent=2))
        finally:
            fire(c,"f('mode',8) jump(-9.82)",.42)
if __name__=='__main__':
    args=sys.argv[2:] or ['turns()','cargo()','clearance(1,12)','clearance(13,24)','propulsion()']
    inspect(sys.argv[1],args)

