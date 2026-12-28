from codec import *
import time,hashlib
from collections import Counter
import place
from concurrent.futures import ThreadPoolExecutor
def packed(n,buf):
    b=base64.b64encode(buf).decode('ascii')
    if len(b)<128000:return item('StringValue',n,txt('Value',b))
    return folder(n,''.join(item('StringValue',str(i//128000+1),txt('Value',b[i:i+128000])) for i in range(0,len(b),128000)))

def repack(pair):
    key,raw=pair
    orig,encoded=raw,encode(raw)
    compare(raw,encoded)
    comp=zstd.ZstdCompressor(level=13)
    a=comp.compress(encoded)
    b=comp.compress(raw)
    return key,a if len(a)<len(b) else b

def city0():
    meta=[];values={}
    for row in json.loads((p.parent/'starbase/checks/City/L0.json').read_text()):
        n=row['name'];d=n.split('_')[1]
        if d not in ['PadTwo','PadOne','Farm','Approach','Dunes','Bays']:continue
        meta.append([n,'CityBase',d,*rnd(row['ctr']),*rnd(row['size']),*rnd(np.array(row['pivot'])-row['ctr'])])
        values[n]=compactmesh('City/L0',n)
    return item('StringValue','Manifest',txt('Value',json.dumps(meta,separators=(',',':')))),values

def refresh():
    src=ET.parse(rb/'Flight16_Portable.rbxlx').getroot()
    r=kids(kids(src)['ReplicatedStorage'])
    groups={**kids(r['Packed']),**kids(r['CityReserve'])}
    groups['Terrain']=kids(r['MissionDetails'])['GroundPackets']
    records={}
    with ThreadPoolExecutor(max_workers=4) as pool:
        for idx,k in enumerate(('S0','B0','T0','P0','City1','City2','Scrub','Banks','SF','BF','EF','RF','Terrain','City0')):
            place.ids=itertools.count((0x1B00+idx)<<112)
            if k=='City0':
                manifest,raws=city0()
            else:
                source=ET.parse(here/(k+'.xml')).getroot() if k in ('S0','B0','T0') else groups[k]
                group=kids(source)
                leader='Manifest' if k!='Terrain' else 'Lots'
                meta=group[leader]
                manifest=ET.tostring(meta,encoding='unicode')
                manifest=re.sub('referent="[^"]+"',f'referent="RBX{next(place.ids):032X}"',manifest)
                raws={s[0]:record(group[s[0]]) for s in json.loads(meta.findtext('Properties/string[@name="Value"]'))}
            stream=[]
            for n,v in pool.map(repack,raws.items()):
                d=zstd.ZstdDecompressor().decompress(v)
                if d[:4]==b'\x00\x00V3': compare(raws[n],d)
                else:assert d==raws[n]
                stream.append(packed(n,v))
            xml=folder(k,manifest+''.join(stream))
            (here/(k+'.packed')).write_bytes(xml.encode())
            records[k]=[len(xml),len(raws),sum(struct.unpack_from('<H',raw,6)[0] for raw in raws.values())]
            print(k,*records[k],flush=True)
    (here/'records.json').write_text(json.dumps(records,indent=2))
if __name__=='__main__':refresh()
