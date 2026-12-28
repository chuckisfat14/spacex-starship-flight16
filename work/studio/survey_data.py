from mission_test import *
def read(c,n):
    state=fire(c,"f('mode',8) jump(-5)")
    raw=c.exec((here/'sample_instruments.luau').read_text(encoding='utf8'))
    if not raw.startswith('{'): raise ValueError(raw[:580])
    d=json.loads(raw)
    (here/f'telemetry{n}.json').write_text(json.dumps(d,indent=1))
    print(d['extrema'],d['n'],d['zeroG'],d['motion'])
    print(d['engines'])
if __name__=='__main__':
    n=sys.argv[1]
    with Project(f'LocalRun{n}.rbxlx') as c:
        start(c)
        read(c,n)
