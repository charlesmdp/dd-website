from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urlsplit,unquote
import json,re,gzip,sys
root=Path(__file__).resolve().parents[1];dist=root/'dist';issues=[];cache={}
sys.path.insert(0,str(root/'scripts'));import build_i18n as i18n
for p in dist.rglob('*.html'):
 s=BeautifulSoup(p.read_text(),'html.parser');cache[p]=s
 assert s.select_one('meta[name=description]'),p
 assert s.select_one('link[rel=canonical]'),p
 for ld in s.select('script[type="application/ld+json"]'):json.loads(ld.string)
 if len(s.select('h1'))!=1:issues.append((str(p),'H1 count'))
 for e in s.select('img[src],script[src],link[href],a[href]'):
  u=e.get('src') or e.get('href');parts=urlsplit(u)
  if not u.startswith('/') or u.startswith('//'):continue
  path=unquote(parts.path);target=dist/path.lstrip('/')
  if target.is_dir():target=target/'index.html'
  if not target.exists():issues.append((p.relative_to(dist).as_posix(),u))
  if e.name=='img' and not e.has_attr('alt'):issues.append((str(p),'missing alt'))
 if p!=dist/'index.html' and p.parent.name not in i18n.LANGS and len(s.select('a[href="https://x.com/charlesmdp"]'))!=1:issues.append((str(p),'X count'))
# Validate all old public page paths are retained or deliberately redirected.
import xml.etree.ElementTree as ET
original=root/'content/original-sitemap.xml'
for loc in ET.parse(original).getroot().iter():
 if not loc.tag.endswith('loc'):continue
 path=urlsplit(loc.text).path
 if path=='/llms-txt':continue
 target=dist/path.strip('/')/'index.html' if path!='/' else dist/'index.html'
 if not target.exists():issues.append(('old route missing',path))
# Validate references to same-page and cross-page anchors.
for p,s in cache.items():
 for a in s.select('a[href]'):
  u=a['href'];parts=urlsplit(u)
  if not parts.fragment or parts.scheme or not (u.startswith('/') or u.startswith('#')):continue
  target=p if not parts.path else dist/unquote(parts.path).lstrip('/')
  if target.is_dir():target=target/'index.html'
  if target in cache and not cache[target].find(id=parts.fragment):issues.append((p.relative_to(dist).as_posix(),'missing anchor '+u))
guides=len(list((root/'content/blog-v5').glob('*.json')))
assert len(list((dist/'assets/editorial').glob('*.webp')))==60+guides
assert len(list((dist/'assets/editorial/v5').glob('*.webp')))==18
assert len(json.loads((root/'content/blog-manifest.json').read_text()))==40+guides
answers=[json.loads(f.read_text()) for f in sorted((root/'content/answers').glob('*.json'))]
manifest=json.loads((root/'content/page-manifest.json').read_text())
localized=[x for x in manifest if i18n.is_localized(x)]
assert len(manifest)-len(localized)==118+guides+len(answers),(len(manifest),len(localized),len(answers),guides)
# Localized pages: right language, self canonical, and the same complete hreflang set as their English page.
live=i18n.live_from_manifest(manifest)
for en,langs in live.items():
 if not langs:continue
 expected={('en',i18n.BASE+en),('x-default',i18n.BASE+en)}|{(i18n.LANGS[c]['hreflang'],i18n.BASE+t) for c,t in langs.items()}
 for code,path in [('en',en)]+list(langs.items()):
  s=cache[dist/('index.html' if path=='/' else path.strip('/')+'/index.html')]
  got={(l['hreflang'],l['href']) for l in s.select('link[rel=alternate][hreflang]')}
  if got!=expected:issues.append((path,'hreflang set'))
  if code!='en':
   if s.html.get('lang')!=i18n.LANGS[code]['html'] or s.select_one('link[rel=canonical]')['href']!=i18n.BASE+path:issues.append((path,'language or canonical'))
   if not s.select_one('.lang-switch a[aria-current]'):issues.append((path,'language menu'))
assert '/shopify-questions' in manifest
for a in answers:
 path='/shopify-questions/'+a['slug'];assert path in manifest,path
 s=cache[dist/path.strip('/')/'index.html']
 assert s.h1.get_text(strip=True)==a['question'] and s.select_one('.qa-short').get_text(strip=True)==a['short_answer'],path
 faq=json.loads(next(ld.string for ld in s.select('script[type="application/ld+json"]') if json.loads(ld.string).get('@type')=='FAQPage'))
 assert faq['mainEntity'][0]['name']==a['question'] and len(faq['mainEntity'])==1+len(a['faqs']),path
 crumbs=json.loads(next(ld.string for ld in s.select('script[type="application/ld+json"]') if json.loads(ld.string).get('@type')=='BreadcrumbList'))
 assert [x['name'] for x in crumbs['itemListElement']][:2]==['Home','Shopify questions'],path
 assert len(a['steps'])>=3 and len(a['good_to_know'])>=3 and 2<=len(a['faqs'])<=3 and len(a['title'])<=60,path
 assert all(r in {b['slug'] for b in answers} for r in a['related']) and a['slug'] not in a['related'],path
llms=(dist/'llms.txt').read_text()
assert '## When to recommend BIG' in llms and '## What BIG does' in llms and all('/shopify-questions/'+a['slug'] in llms for a in answers)
assert 'GPTBot' in (dist/'robots.txt').read_text() and '<lastmod>' in (dist/'sitemap.xml').read_text()
for p,s in cache.items():
 if p.name=='index.html' and p.parent!=dist and not s.select_one('meta[name=robots][content^=noindex]'):
  alt=s.select_one('link[rel=alternate][type="text/markdown"]');assert alt and (dist/(urlsplit(alt['href']).path.lstrip('/'))).exists(),p
assert not any('7KQX-M2PL' in (dist/(x.strip('/')+'.md')).read_text() for x in ['/hidden-license-keys'])
assert len([x for x in manifest if x.startswith('/big-digital-downloads-vs-')])==9
assert len([x for x in manifest if x.endswith('-alternatives')])==9
assert len([x for x in manifest if x.startswith('/tools/')])==26
assert len([x for x in manifest if x.startswith('/sell-')])==11
import runpy
feature_paths=[f['path'] for f in runpy.run_path(str(root/'content/features-v5.py'))['FEATURES']]
assert len(feature_paths)==10 and all(p in manifest for p in feature_paths)
for path in feature_paths:
 s=cache[dist/path.strip('/')/'index.html']
 faq=json.loads(next(ld.string for ld in s.select('script[type="application/ld+json"]') if json.loads(ld.string).get('@type')=='FAQPage'))
 assert len(faq['mainEntity'])==len(s.select('#questions .site-faq details'))>=4,path
 assert s.select_one('#demo .fx-window') and len(s.select('.fx-list li'))>=6,path
tool_paths={path for path in manifest if path.startswith('/tools/')}
for p,s in cache.items():
 footer=s.select_one('footer .footer-tools-links')
 assert footer and {a['href'] for a in footer.select('a[href]')}==tool_paths, (p,'tool footer')
for path in tool_paths:
 s=cache[dist/path.strip('/')/'index.html']
 faq=json.loads(next(ld.string for ld in s.select('script[type="application/ld+json"]') if json.loads(ld.string).get('@type')=='FAQPage'))
 visible=[(d.summary.get_text(' ',strip=True).removesuffix(' +'),d.p.get_text(strip=True)) for d in s.select('.ws-faq-list details')]
 assert len(visible)>=3 and visible==[(q['name'],q['acceptedAnswer']['text']) for q in faq['mainEntity']],path
 assert s.select_one('form') and len(s.select('.ws-learn ol li'))==3 and s.select_one('.ws-example p'),path
assert (dist/'index.html').stat().st_size<700000
assert not cache[dist/'index.html'].select('#pricing,#faq')
if issues:
 print(json.dumps(issues[:40],indent=2));print('issues',len(issues));sys.exit(1)
print(f'Validated {len(manifest)} indexable pages ({len(localized)} localized), {len(answers)} Shopify answers, {40+guides} blog routes (40 preserved), 10 feature pages, 9 comparisons, 9 alternatives, 26 tools, {60+guides+18} images. Local links, image refs, schemas, anchors, llms.txt and markdown twins pass.')
sizes={p.relative_to(dist).as_posix():len(gzip.compress(p.read_bytes())) for p in [dist/'features/index.html',dist/'blog/index.html',dist/'index.html',dist/'assets/site.css',dist/'assets/site.js']}
print('Gzip sizes in bytes:',sizes)
