"""Explicit content release for the December 2026 guides. Run once after `npm run build`; never edit applied SQL."""
from pathlib import Path
from bs4 import BeautifulSoup
import json, re
ROOT = Path(__file__).resolve().parents[1]
import sys
# Usage: prepare_guides_migration.py [migration_name] [first_sort_order]  (defaults: 0004_new_guides, every guide)
out = ROOT/'migrations'/((sys.argv[1] if len(sys.argv) > 1 else '0004_new_guides')+'.sql')
first = int(sys.argv[2]) if len(sys.argv) > 2 else 0
if out.exists(): raise SystemExit('Migration already exists. Create a new numbered migration for the next release.')
quote = lambda v: "'"+str(v).replace("'", "''")+"'"
category_slug = lambda name: re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')
def markdown(body):
    s = BeautifulSoup(str(body), 'html.parser')
    for n in s.select('script'): n.decompose()
    for h in s.select('h2,h3'): h.replace_with('\n'+'#'*int(h.name[1])+' '+h.get_text(' ', strip=True)+'\n')
    for a in s.select('a[href]'):
        u = a['href']; u = 'https://www.bigdigitaldownload.com'+u if u.startswith('/') else u
        a.replace_with('['+a.get_text(' ', strip=True)+']('+u+')')
    for li in s.select('li'): li.insert(0, '- ')
    return s.get_text('\n', strip=True)
# INSERT OR IGNORE: applying twice, or after an editor created the slug in D1 Studio, never overwrites content.
statements = ['-- New guides only (sort_order >= '+str(first)+'). Existing rows and editorial changes are left untouched.']
guides = sorted((d for d in (json.loads(f.read_text()) for f in (ROOT/'content/blog-v5').glob('*.json')) if d['sort_order'] >= first), key=lambda d: d['sort_order'])
for d in guides:
    statements.append('INSERT OR IGNORE INTO categories(slug,name) VALUES('+quote(category_slug(d['category']))+','+quote(d['category'])+');')
for d in guides:
    s = BeautifulSoup((ROOT/'dist/blog'/d['slug']/'index.html').read_text(), 'html.parser')
    body = s.select_one('article.site-prose')
    toc = [(x['href'][1:], x.get_text(' ', strip=True)) for x in body.select('.article-toc a') if x['href'] != '#sources']
    for n in body.select('.article-plain,.article-toc'): n.decompose()
    source = body.find(id='sources')
    for n in list(source.next_siblings): n.extract()
    source.decompose()
    html = body.decode_contents()
    minutes = max(3, -(-len(BeautifulSoup(html, 'html.parser').get_text(' ', strip=True).split())//220))
    values = [d['slug'], d['title'], d['description'], category_slug(d['category']), html, markdown(body), d['cover'], 'The BIG team', d['updated_at'], minutes, json.dumps(toc), 'published', d['sort_order']]
    statements.append('INSERT OR IGNORE INTO posts(slug,title,description,category_slug,body_html,body_markdown,cover_path,author,updated_at,reading_minutes,toc_json,status,sort_order) VALUES('+','.join(quote(v) for v in values)+');')
    for n, (label, url) in enumerate(d['sources']):
        statements.append('INSERT OR IGNORE INTO post_sources(post_slug,position,label,url) VALUES('+','.join(quote(v) for v in [d['slug'], n, label, url])+');')
out.write_text('\n'.join(statements)+'\n')
print('Prepared', out.name, 'for', len(guides), 'new guides.')
