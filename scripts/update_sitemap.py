from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, urljoin, unquote
from xml.etree import ElementTree as ET
import sys
BASE = 'https://echappee41.fr/'
class Links(HTMLParser):
    def __init__(self):
        super().__init__(); self.links=[]; self.noindex=False
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if tag=='a' and a.get('href'): self.links.append(a['href'])
        if tag=='meta' and a.get('name','').lower()=='robots' and 'noindex' in a.get('content','').lower(): self.noindex=True
seen=set(); pages=set(); missing=set(); queue=['index.html']
while queue:
    p=queue.pop()
    if p in seen: continue
    seen.add(p)
    f=Path(p)
    if not f.is_file(): continue
    parser=Links(); parser.feed(f.read_text(encoding='utf-8'))
    if not parser.noindex: pages.add(p)
    for href in parser.links:
        u=urlsplit(urljoin(BASE+p,href))
        if u.netloc!='echappee41.fr' or u.scheme not in ('http','https'): continue
        target=unquote(u.path).lstrip('/') or 'index.html'
        if target.endswith('/'): target+='index.html'
        if not Path(target).is_file(): missing.add((p,target))
        elif target.endswith('.html'): queue.append(target)
ns='http://www.sitemaps.org/schemas/sitemap/0.9'
ET.register_namespace('',ns)
root=ET.Element('{'+ns+'}urlset')
for p in sorted(pages,key=lambda p:(p!='index.html',p)):
    ET.SubElement(ET.SubElement(root,'{'+ns+'}url'),'{'+ns+'}loc').text=BASE+('' if p=='index.html' else p)
ET.indent(root,space='  ')
ET.ElementTree(root).write('sitemap.xml',encoding='utf-8',xml_declaration=True)
for p,t in sorted(missing): print('Lien interne à vérifier:',p,'->',t)
