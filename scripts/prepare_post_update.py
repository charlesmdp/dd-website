"""Explicit content release: refresh existing D1 posts from the current build. Never edit an applied migration.

Usage: python scripts/prepare_post_update.py 0005_course_article_refresh <slug> [<slug>…]  (after `npm run build`)
"""
from pathlib import Path
from bs4 import BeautifulSoup
import json, sys
ROOT = Path(__file__).resolve().parents[1]
name, slugs = sys.argv[1], sys.argv[2:]
out = ROOT/'migrations'/(name+'.sql')
if out.exists(): raise SystemExit('Migration already exists. Create a new numbered migration for the next release.')
quote = lambda v: "'"+str(v).replace("'", "''")+"'"
def markdown(body):
    s = BeautifulSoup(str(body), 'html.parser')
    for n in s.select('script'): n.decompose()
    for h in s.select('h2,h3'): h.replace_with('\n'+'#'*int(h.name[1])+' '+h.get_text(' ', strip=True)+'\n')
    for a in s.select('a[href]'):
        u = a['href']; u = 'https://www.bigdigitaldownload.com'+u if u.startswith('/') else u
        a.replace_with('['+a.get_text(' ', strip=True)+']('+u+')')
    for li in s.select('li'): li.insert(0, '- ')
    return s.get_text('\n', strip=True)
manifest = {a['slug']: a for a in json.loads((ROOT/'content/blog-manifest.json').read_text())}
statements = ['-- Refresh of existing guides from the repository copy: '+', '.join(slugs)+'.']
for slug in slugs:
    a = manifest[slug]
    s = BeautifulSoup((ROOT/'dist/blog'/slug/'index.html').read_text(), 'html.parser')
    body = s.select_one('article.site-prose')
    toc = [(x['href'][1:], x.get_text(' ', strip=True)) for x in body.select('.article-toc a') if x['href'] != '#sources']
    for n in body.select('.article-plain,.article-toc'): n.decompose()
    source = body.find(id='sources')
    for n in list(source.next_siblings): n.extract()
    source.decompose()
    values = {'description': a['description'], 'body_html': body.decode_contents(), 'body_markdown': markdown(body), 'reading_minutes': a['minutes'], 'toc_json': json.dumps(toc), 'updated_at': '2026-12-18'}
    statements.append('UPDATE posts SET '+','.join(k+'='+quote(v) for k, v in values.items())+' WHERE slug='+quote(slug)+';')
out.write_text('\n'.join(statements)+'\n')
print('Prepared', out.name, 'for', len(slugs), 'post(s).')
