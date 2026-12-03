#!/usr/bin/env python3
"""Check navigation and timeline consistency for the standards reader pages."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
from collections import Counter
import json

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'research/florida-science-standards-review'
PAGES = [ROOT/'index.html', ROOT/'research/timeline.html', BASE/'index.html', BASE/'actions/index.html', BASE/'research/op-ed.html', BASE/'research/social-posts.html', BASE/'research/op-ed-archive-2026-11-20.html', BASE/'research/social-posts-archive-2026-11-20.html']
class Page(HTMLParser):
 def __init__(self,path):
  super().__init__(convert_charrefs=True);self.ids=[];self.links=[];self.text=[];self.feed(path.read_text(encoding='utf8'))
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if 'id' in a:self.ids.append(a['id'])
  for k in ('href','src'):
   if k in a:self.links.append(a[k])
 def handle_data(self,data):self.text.append(data)
cache={}
def parse(p):
 if p not in cache:cache[p]=Page(p)
 return cache[p]
for page in PAGES:
 doc=parse(page);dupes=[k for k,n in Counter(doc.ids).items() if n>1];assert not dupes,(page,dupes)
 for link in doc.links:
  url=urlsplit(link)
  if url.scheme or url.netloc or link.startswith('//'):continue
  target=ROOT/url.path.lstrip('/') if url.path.startswith('/') else (page.parent/url.path if url.path else page)
  if target.is_dir():target=target/'index.html'
  assert target.exists(),(str(page),link)
  if url.fragment and target.suffix.lower() in ('.html','.htm'):
   assert unquote(url.fragment) in parse(target).ids,(str(page),link)
for name in ('op-ed','social-posts'):
 archive=BASE/'research'/f'{name}-archive-2026-11-20.html';text=' '.join(parse(archive).text)
 assert 'Archived edition:' in text and 'November 20, 2026' in text
 assert f'{name}-archive-2026-11-20.html' in (BASE/'research'/f'{name}.html').read_text()
timeline=json.loads((ROOT/'research/timeline.json').read_text())
record=next(x['item'] for x in timeline['itemListElement'] if x['item']['name']=='Participation guide and version-specific drafts prepared')
assert record['name'] in ' '.join(parse(ROOT/'research/timeline.html').text)
assert record['startDate']=='2026-12-03' and record['url']=='/research/florida-science-standards-review/actions/'
print(f'PASS: {len(PAGES)} reader pages, local links, version archives and paired timeline milestone')
