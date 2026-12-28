import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geom import *
from collections import Counter,defaultdict
for k in [1,2]:
    counts=Counter();owners=Counter();grp=Counter()
    for d in descriptors():
        batch=Batch()
        for p in d['primitives']:batch.add(p,k)
        counts[d['name']]=batch.tri
        owners[d['owner']]+=batch.tri
        grp[d['coll']]+=batch.tri
    print(k,sum(counts.values()),owners,grp,counts.most_common(45))
