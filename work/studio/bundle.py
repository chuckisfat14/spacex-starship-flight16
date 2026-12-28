"""Collect only asset URLs referenced by the full place. Retain the exact Studio directory names."""
from place import *
import zipfile,hashlib,re,collections
from studio_paths import studio_path
install=studio_path()/'content'/'Flight16_Stack'
def digest(data):
    return hashlib.sha256(data).hexdigest()
def collect(src):
    assets=set(re.findall(r'rbxasset://Flight16_Stack/([a-zA-Z0-9_./-]+)',src.read_text(encoding="utf8")))
    paths={}
    for entry in assets:
        assert not '..' in entry
        if entry.endswith('/'):
            assert entry in ['Audio/','Realtime/','FX/']
            for f in (lib / entry).glob('*'):
                if f.suffix.lower() in ('.ogg','.png'):
                    paths[entry+f.name]=f
        else:
            assert entry.endswith(('.mesh','.png','.ogg'))
            paths[entry]=lib/entry.replace('City26/','City/')
    return paths
def publish_local(src):
    paths=collect(src)
    assert len(paths)>1750
    dest=rb/'Flight16_Stack.zip'
    dest.parent.mkdir(parents=True,exist_ok=True)
    count=collections.Counter()
    files={}
    n=0
    with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for entry,f in sorted(paths.items()):
            b=f.read_bytes()
            assert len(b)>64
            assert b==(install/entry).read_bytes(),entry
            n+=len(b)
            count[entry.split('/')[0]]+=1
            files[entry]=digest(b)
            z.writestr('Flight16_Stack/'+entry,b,compress_type=(zipfile.ZIP_STORED if f.suffix in ['.ogg','.png'] else zipfile.ZIP_DEFLATED))
    with zipfile.ZipFile(dest) as z:
        assert len(z.namelist())==len(files)
        for f,sha in files.items():
            assert digest(z.read('Flight16_Stack/'+f))==sha
    meta=dict(count=len(files),directories=dict(count),bytes=n,zipBytes=dest.stat().st_size,sha256=digest(dest.read_bytes()),verifiedInLocalInstallation=len(files))
    print(json.dumps(meta,indent=1),flush=True)
    (p/'bundle_meta.json').write_text(json.dumps(meta,indent=1))
    (p/'bundle_keys.json').write_text(json.dumps(files,indent=1))
if __name__=='__main__':
    publish_local(Path(sys.argv[1]) if len(sys.argv)>1 else rb/'Flight16.rbxlx')

