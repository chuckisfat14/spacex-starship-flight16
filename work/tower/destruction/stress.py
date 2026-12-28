from pathlib import Path
from test import *
def load(code,name):
    base=read(w/'bundle.luau').split('local function exercise(d,mode)')[0]
    q=w/(name+'_bundle.luau')
    q.write_text(base+code,encoding='utf8')
    p=subprocess.run([exe/'luau.exe',q],cwd=w,capture_output=True,text=True)
    (w/(name+'.log')).write_text(p.stdout+p.stderr)
    if p.returncode:
        print(p.stdout[-1800:],p.stderr[:1800])
        raise RuntimeError(name)
    return p.stdout
if __name__=='__main__':print(load(read(w/'stress.luau'),'stress'))
