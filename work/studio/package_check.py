"""One final pass over the handoff files and relative links. Skip the Studio lock file."""
from place import *
import csv,hashlib,re,zipfile,zstandard
from urllib.parse import unquote,urlparse
from html.parser import HTMLParser
from PIL import Image
from collections import Counter
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
class Links(HTMLParser):
    def __init__(self):
        HTMLParser.__init__(self)
        self.links=[]
        self.ids=set()
    def handle_starttag(self,t,a):
        attrs=dict(a)
        if 'id' in attrs:self.ids.add(attrs['id'])
        for k in ('href','src','poster'):
            if k in attrs:self.links.append(attrs[k])
def read(p):return p.read_text(encoding='utf-8-sig')
def documents(files):
    internal=0
    unresolved=[]
    d={}
    for f in files:
        if f.suffix=='.html':
            x=Links()
            x.feed(read(f))
            d[f]=x
    for f in files:
        if f.suffix not in ('.html','.md'): continue
        links=d[f].links if f in d else re.findall(r'\]\(([^\n)]+)\)',read(f))
        for link in links:
            u=urlparse(link.strip('<>'))
            if u.scheme in ('https','http','mailto','data'): continue
            dest=(f.parent/unquote(u.path)).resolve() if u.path else f
            if dest!=out and (not dest.is_relative_to(out) or not dest.exists()):
                unresolved.append((str(f.relative_to(out)),link))
            if u.fragment and dest in d and u.fragment not in d[dest].ids and not (dest.name=='Paths.html' and u.fragment in ('1B','1S','4S','5B','2S','3B')):
                unresolved.append((str(f.relative_to(out)),link+' [anchor]'))
            internal+=1
    print('Relative document links',internal,'missing',unresolved[:12])
    assert not unresolved
def run():
    target=out/'File_index.csv'
    files=sorted(f for f in out.rglob('*') if f.is_file() and f!=target and f.suffix!='.lock')
    counts=Counter(f.suffix for f in files)
    print('Deliverables',len(files),'Total bytes',sum(f.stat().st_size for f in files))
    print(counts)
    assert counts['.blend']==11 and counts['.rbxlx']==2 and counts['.fbx']==29
    assert not any(f.suffix in ('.tmp','.blend1','.log') or f.stat().st_size==0 for f in files)
    captures={}
    for f in files:
        if f.suffix=='.json':
            json.loads(read(f))
        if f.suffix in ('.png','.jpg'):
            with Image.open(f) as im:
                assert min(im.size)>3
                captures[f]=im.size
                im.verify()
        if f.suffix=='.fbx':
            with f.open('rb') as b:assert b.read(18).startswith(b'Kaydara FBX Binary')
        if f.suffix=='.blend':
            with f.open('rb') as b:
                with zstandard.ZstdDecompressor().stream_reader(b) as z:assert z.read(7)==b'BLENDER'
        if f.suffix=='.ogg':
            with f.open('rb') as b:assert b.read(4)==b'OggS'
    atlases=[]
    for f in captures:
        if f.parent.name=='Textures' and f.name.endswith('_BaseColor.png'):
            for end in ('Metallic','Normal','Roughness'):
                q=f.with_name(f.name.replace('BaseColor',end))
                assert q in captures and captures[q]==captures[f]
            atlases.append(f.stem)
    assert len(atlases)==20
    check=json.loads(read(out/'StarlinkV3'/'Validation.json'))
    assert all(m['nonManifoldEdges']==0 for m in check['objects'].values())
    assert all(m['roundTrip'] for m in check['variants'].values())
    print('Complete PBR sets',len(atlases))
    for nm,n in [('Ship43/Studio/S43_Pivots.csv',50),('Booster23/Studio/Components.csv',60)]:
        with (out/nm).open(encoding='utf-8-sig') as stream:
            keys=list(csv.DictReader(stream))
            assert sum(q.get('Role','primary')=='primary' for q in keys)==n
            if nm.startswith('Ship'):assert sum(q.get('Role')=='fragment' for q in keys)==36
            assert len({q.get('Primary',q.get('Name')) for q in keys})==len(keys)
            assert len({q.get('Collision',q.get('Collision reference')) for q in keys})==len(keys)
            assert all(q['Reference'] for q in keys)
    if 'links' in sys.argv:
        documents(files)
        return
    val=json.loads(read(rb/'Validation.json'))
    meta=val['release']
    for sub in ['local','portable']:
        assert meta[sub]['sameSourceAsPlaytest'] and meta[sub]['localOnly'] and not meta[sub]['silentFlag']
        assert sha(rb/meta[sub]['filename'])==meta[sub]['sha256']
    assert val['editMode']['stationary'] and val['editMode']['missingModels']==0
    for edition,d in val['originalImpactTests']['tests'].items():
        assert d['fullPlayback']['finalSample']['launched']==965 and len(d['locations']['positions'])==9
        assert len(d['liveMotion'])==6 and d['injectedImpulse']['terminated']==0
    with zipfile.ZipFile(rb/'Flight16_Stack.zip') as z:
        assert len([i for i in z.namelist() if not i.endswith('/')])==meta['content']['count']
        assert all(q.startswith("Flight16_Stack/") and '..' not in q for q in z.namelist())
    hashes={f:sha(f) for f in files}
    diagnostics=[]
    for name,k in [('Booster23','file_sha256_excluding_report'),('Mechazilla','files_excluding_this_report'),('Mechazilla/Destruction','files')]:
        x=out/name
        body=json.loads(read(x/'Validation.json'))[k]
        if isinstance(body,list):body={r['file']:r for r in body}
        for file,v in body.items():
            compare=v['sha256'] if isinstance(v,dict) else v
            if hashes.get(x/file)!=compare:diagnostics.append((name,file))
    print("Differences from component registers",diagnostics[:16])
    assert not diagnostics
    for name,value in meta['source'].items(): assert hashes[rb/'Source'/name]==value
    with target.open('w',encoding='utf-8-sig',newline='') as fp:
        w=csv.writer(fp)
        w.writerow(['Relative file','Bytes','SHA-256','Pixel width','Pixel height'])
        for f in files:w.writerow([str(f.relative_to(out).as_posix()),f.stat().st_size,hashes[f],*captures.get(f,('',''))])
    documents(files)
    print('Package checks passed. Wrote',target.name)
if __name__=='__main__':run()
