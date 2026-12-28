"""Independent readback of all documented exports, links, atlas media and reference codes."""
from pathlib import Path
from PIL import Image
import json,csv,re,struct
from lxml import html,etree
import numpy as np
base=Path(__file__).resolve().parent
p=base.parents[1]/'outputs/Starbase'
d=p/'Inspection'
def rows(name):return list(csv.DictReader((d/name).open(encoding='utf-8-sig')))
def source(name):return (p/name).read_text(encoding='utf8')
files=list(f for f in p.rglob('*') if f.is_file())
assert not any(f.name.endswith(('.blend1','.bak')) for f in files)
refs=source('References.md')
codes={k for a in rows('Assemblies.csv') for k in a['references'].split(' / ') if k.isupper() and ' ' not in k}
assert all(re.search(r'\|\s*[^|\n]*\b'+c+r'\b[^|\n]*\|',refs) for c in codes),[c for c in codes if c not in refs]
assert len(rows('Assemblies.csv'))==2406+1947+948
assert len(rows('Districts.csv'))==16
assert len(rows('Destinations.csv'))==9
assert len(rows('Atlas.csv'))==64
assert len(rows('FBX.csv'))==148+95+51
assert len(json.loads(source('Inspection/Collision.json'))['records'])==1861
for f in files:
 if f.suffix=='.md':
  for q in re.findall(r'\]\((.+?)\)',f.read_text(encoding='utf8')):
   if q.startswith('https:'):continue
   assert (f.parent/q).exists(),q
 if f.suffix=='.png':
  with Image.open(f) as im:
   assert im.size==((2160,1350) if f.parent.name=='Views' else (4096,4096))
   im.verify()
 if f.suffix=='.fbx':
  with f.open('rb') as fh:assert fh.read(22).startswith(b'Kaydara FBX Binary')
 if f.suffix=='.json':json.loads(f.read_text(encoding='utf8'))
doc=html.fromstring(source('Explore.html'))
ids=doc.xpath('//@id');assert len(ids)==len(set(ids))
for q in doc.xpath('//@href | //@src'):
 assert q.startswith('https:') or (p/q).exists(),q
js=doc.xpath('//script')[0].text
views=json.loads(js.split('const views=')[1].splitlines()[0])
assert len(views)==len(list((p/'Views').glob('*.png')))==23
for v in views:
 assert (p/v['file']).is_file()
 assert v['id']==Path(v['file']).name[:2]
 assert all(x.strip() in codes for x in v['ref'].split('·'))
 mapview=etree.fromstring(('<svg>'+v['map']+'</svg>').encode())
 assert len(mapview.xpath('//path[@class="building"]')) and len(mapview.xpath('//text'))
counts={k:sum(v['group']==k for v in views) for k in set(v['group'] for v in views)}
print('PASS',len(files),'files',round(sum(f.stat().st_size for f in files)*1e-6,1),'MB',len(codes),'reference tags',sorted(codes))
print('VIEWS',counts)
print('APPROACH',len(rows('FBX.csv')),'FBX batches',len(rows('Assemblies.csv')),'mesh records')

