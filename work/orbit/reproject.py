"""Build the wider orbital strip after collecting NASA WMTS tiles."""
from pathlib import Path
import os,concurrent.futures as cf
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['MKL_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
from terrain import *
def build(i):
    if not (cache/f'R{i:02d}.npz').exists():tile(i)
    for kind,prefix in [('low','T'),('high','C')]:
        if not (cache/f'{prefix}{i:02d}.zst').exists():quantize(i,kind)
    return i
if __name__=='__main__':
    import fx,backdrop,sheath
    if any(not (cache/f'{k}.zst').exists() for k in ('Air','Sky','Sun','Jet')):fx.save()
    if not (cache/'Boca.zst').exists():backdrop.make()
    if not (cache/'Heat.zst').exists():sheath.save()
    with cf.ProcessPoolExecutor(max_workers=4) as p:
        for i in p.map(build,[1,0,2,15,6,7,5,13,12,14,3,4,8,9,10,11]):
            print('Ready',i,flush=True)
