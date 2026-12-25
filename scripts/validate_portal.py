#!/usr/bin/env python3
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
from xml.etree import ElementTree
import json,re,sys
ROOT=Path(__file__).resolve().parents[1]
site=json.loads((ROOT/'data/site.json').read_text())
cs=json.loads((ROOT/'data/courses.json').read_text())
ls=json.loads((ROOT/'data/lessons.json').read_text())
ps=json.loads((ROOT/'data/projects.json').read_text())
assert {c['id'] for c in cs}=={'python','java','sql','c','cpp','algorithms'}
assert len({l['id'] for l in ls})==len(ls)
for l in ls:
    assert l['videos'] and all(re.fullmatch(r'[\w-]{11}',v) for v in l['videos'].values()),l['id']
paths=['index.html','404.html','offline.html','sitemap.html','videos/index.html','sorting/index.html','projects/index.html']+[f"{c['id']}/index.html" for c in cs]+[f"lessons/{l['id']}/index.html" for l in ls]+[f"projects/{p['id']}/index.html" for p in ps]
class Links(HTMLParser):
    def __init__(self):super().__init__();self.targets=[];self.ids=set()
    def handle_starttag(self,tag,attrs):
        for key,v in attrs:
            if key in ('href','src') and v:self.targets.append(v)
            if key=='id' and v:self.ids.add(v)
retained=set()
if len(sys.argv)>1:
    retained=set(json.loads(Path(sys.argv[1]).read_text()))
def exists(p):return (ROOT/p).is_file() or p in retained
for file in paths:
    src=(ROOT/file).read_text();parser=Links();parser.feed(src)
    assert site['zoom'].replace('&','&amp;') in src, file+' Zoom missing'
    assert site['whatsapp'] in src,file+' WhatsApp missing'
    assert not ('classroom2' in src.lower()),file+' exposed production link'
    for val in parser.targets:
        u=urlsplit(val)
        if u.scheme or u.netloc or not u.path:continue
        p=unquote(u.path).lstrip('/') if u.path.startswith('/') else str((Path(file).parent / unquote(u.path)))
        if u.path.endswith('/'): p+=(('/' if p and not p.endswith('/') else '')+'index.html')
        assert exists(p),f'{file} missing target {p}'
    assert 'id="main-content"' in src,file
series=json.loads((ROOT/'data/sorting-series.json').read_text())
by_id={l['id']:l for l in ls}
entries=series['playlistEntries']
assert entries and len(entries)==len({item['videoId'] for item in entries})
for item in entries:
    assert by_id[item['lesson']]['videos'][item['language']]==item['videoId'],item
    assert item['videoId'] in (ROOT/'lessons'/item['lesson']/'index.html').read_text(),item
assert by_id['counting-sort']['videos']==by_id['radix-sort']['videos']
assert series['overview'] in {l['id'] for l in ls}
assert series['playlist'].startswith('https://youtube.com/playlist?list=')
for item in series['episodes']:
    assert exists(item['notes'].lstrip('/')+'index.html'),item['notes']
assert series['playlist'].replace('&','&amp;') in (ROOT/'sorting/index.html').read_text()
ElementTree.parse(ROOT/'sitemap.xml')
assert not (ROOT/'games').exists(), 'games in active generated site'
assert not (ROOT/'react').exists(), 'react in active generated site'
print(f'Validated {len(paths)} portal pages, video IDs, navigation, contact links and XML sitemap.')
