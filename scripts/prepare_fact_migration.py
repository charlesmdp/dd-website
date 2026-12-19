"""Explicit content release (run once after `npm run build`): correct plan facts inside existing D1 posts.

Exact sentences are replaced in place (body_html and body_markdown), so any other edit made in D1 Studio is kept.
The December 2026 guides, new enough not to carry editorial changes, are refreshed in full from the build.
Usage: python scripts/prepare_fact_migration.py 0006_plan_facts_refresh
"""
from pathlib import Path
from bs4 import BeautifulSoup
import json, sys
ROOT = Path(__file__).resolve().parents[1]
out = ROOT/'migrations'/(sys.argv[1]+'.sql')
if out.exists(): raise SystemExit('Migration already exists. Create a new numbered migration for the next release.')
quote = lambda v: "'"+str(v).replace("'", "''")+"'"
statements = ['-- December 2026 release: plan facts in existing posts (REST API and webhooks on every plan, new Free plan).']
for old, new in json.loads((ROOT/'content/journal-fact-fixes-2026-12.json').read_text()):
    statements.append(f"UPDATE posts SET body_html=replace(body_html,{quote(old)},{quote(new)}),body_markdown=replace(body_markdown,{quote(old)},{quote(new)}) WHERE instr(body_html,{quote(old)})>0 OR instr(body_markdown,{quote(old)})>0;")
def markdown(body):
    s = BeautifulSoup(str(body), 'html.parser')
    for n in s.select('script'): n.decompose()
    for h in s.select('h2,h3'): h.replace_with('\n'+'#'*int(h.name[1])+' '+h.get_text(' ', strip=True)+'\n')
    for a in s.select('a[href]'):
        u = a['href']; u = 'https://www.bigdigitaldownload.com'+u if u.startswith('/') else u
        a.replace_with('['+a.get_text(' ', strip=True)+']('+u+')')
    for li in s.select('li'): li.insert(0, '- ')
    return s.get_text('\n', strip=True)
for f in sorted((ROOT/'content/blog-v5').glob('*.json')):
    d = json.loads(f.read_text())
    s = BeautifulSoup((ROOT/'dist/blog'/d['slug']/'index.html').read_text(), 'html.parser')
    body = s.select_one('article.site-prose')
    toc = [(x['href'][1:], x.get_text(' ', strip=True)) for x in body.select('.article-toc a') if x['href'] != '#sources']
    for n in body.select('.article-plain,.article-toc'): n.decompose()
    source = body.find(id='sources')
    for n in list(source.next_siblings): n.extract()
    source.decompose()
    html = body.decode_contents()
    minutes = max(3, -(-len(BeautifulSoup(html, 'html.parser').get_text(' ', strip=True).split())//220))
    values = {'title': d['title'], 'description': d['description'], 'body_html': html, 'body_markdown': markdown(body), 'reading_minutes': minutes, 'toc_json': json.dumps(toc), 'updated_at': d['updated_at']}
    statements.append('UPDATE posts SET '+','.join(k+'='+quote(v) for k, v in values.items())+' WHERE slug='+quote(d['slug'])+';')
    statements.append('DELETE FROM post_sources WHERE post_slug='+quote(d['slug'])+';')
    statements += ['INSERT INTO post_sources(post_slug,position,label,url) SELECT '+','.join(quote(v) for v in [d['slug'], n, label, url])+' WHERE EXISTS (SELECT 1 FROM posts WHERE slug='+quote(d['slug'])+');' for n, (label, url) in enumerate(d['sources'])]
out.write_text('\n'.join(statements)+'\n')
print('Prepared', out.name)
