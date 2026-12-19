from pathlib import Path
from bs4 import BeautifulSoup
import json,re,html,shutil,math,datetime,hashlib
ROOT=Path(__file__).resolve().parents[1]; DIST=ROOT/'dist'; CONTENT=ROOT/'content'; RESEARCH=CONTENT/'legal'
BASE='https://www.bigdigitaldownload.com'; APP='https://apps.shopify.com/digital-download-products'; DOCS='https://penida.gitbook.io/big-digital-download'; DATE='2026-09-22'
esc=lambda x:html.escape(str(x),quote=True)
DIST.mkdir(exist_ok=True)
if __name__ == '__main__': shutil.copytree(ROOT/'public',DIST,dirs_exist_ok=True)
ASSET_VERSION=hashlib.sha256((DIST/'assets/design.css').read_bytes()+(DIST/'assets/site.css').read_bytes()+(DIST/'assets/site.js').read_bytes()).hexdigest()[:10]
# Content-addressed copies: a page from a new deployment can never receive (and cache) an older stylesheet
# under its new address while a release propagates; a not-yet-propagated file is a short-lived, uncached 404.
for _name in ['site.css','design.css','site.js']:
 _stem,_ext=_name.rsplit('.',1);(DIST/f'assets/{_stem}.{ASSET_VERSION}.{_ext}').write_bytes((DIST/'assets'/_name).read_bytes())
product=json.loads((CONTENT/'product.json').read_text());PAGES={}
NAMES={'sky-pilot':'Sky Pilot','filemonk':'Filemonk','fileflare':'Fileflare','easy-digital-products':'Easy Digital Products','shopify-digital-downloads':'Shopify Digital Products','sendowl':'SendOwl','pdf-pendora':'PDF Pendora','fetchapp':'FetchApp','ldt-digital-downloads':'LDT Digital Downloads'}
def button(text='Start free on Shopify',href=APP,style=''):
 return f'<a class="site-button {style}" href="{esc(href)}">{text} <span aria-hidden="true">↗</span></a>'
def brand():return '<a class="site-brand" href="/" aria-label="BIG Digital Downloads home"><img src="/assets/media/3aed8c41fe6de0b62874.png" width="42" height="42" alt=""><span><strong>BIG</strong><small>Digital Downloads</small></span></a>'
def header():
 return f'<a class="site-skip" href="#content">Skip to content</a><header class="site-header original-header"><a class="header-mark" href="/" aria-label="BIG Digital Downloads home"><img src="/assets/media/dcf110d0e724d7863a28.webp" width="28" height="28" alt="BIG"></a><span class="header-divider" aria-hidden="true"></span><button class="site-menu" aria-controls="site-nav" aria-expanded="false" aria-label="Toggle menu">{icon("menu")}</button><nav id="site-nav" class="site-nav" aria-label="Main navigation"><a href="/#key-features">Features</a><a href="/shopify-course-app">Courses</a><a href="/#reviews">Reviews</a><a href="/#plans">Pricing</a><a href="/#questions">FAQ</a><a href="/partners">Partner</a><a href="/blog">Blog</a><a href="https://bubbleaffiliate.com/">Affiliate</a></nav><!--i18n-switch--><a class="header-cta" href="{APP}">Get Started for free</a></header>'

ICONS={
'menu':'<path d="M4 6h16M4 12h16M4 18h16"/>',
'download':'<path d="M12 3v12m-5-5 5 5 5-5M5 16v4h14v-4"/>',
'spark':'<path d="m12 3 2.4 6.6L21 12l-6.6 2.4L12 21l-2.4-6.6L3 12l6.6-2.4Z"/>',
'shield':'<path d="m12 3 8 3v6c0 5-8 9-8 9s-8-4-8-9V6Z"/><path d="m8.5 11.5 2.5 2.5 4.5-4.5"/>',
'calendar':'<rect x="3" y="5" width="18" height="16" rx="3"/><path d="M7 3v4m10-4v4M3 11h18m-13 5h3"/>',
'key':'<circle cx="8" cy="8" r="5"/><path d="m12 12 9 9m-5-5 3-3m-6 0 3-3"/>',
'email':'<rect x="3" y="5" width="18" height="14" rx="3"/><path d="m3 7 9 6 9-6"/>',
'box':'<path d="m3 7 9-4 9 4v10l-9 4-9-4Z M3 7l9 4 9-4m-9 4v10M7.5 5l9 4"/>',
'code':'<path d="m8 6-6 6 6 6m8-12 6 6-6 6M14 3l-4 18"/>',
'globe':'<circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4" ry="9"/><path d="M3 12h18"/>',
'card':'<rect x="2" y="5" width="20" height="14" rx="3"/><path d="M2 10h20m-15 5h3"/>',
'help':'<circle cx="12" cy="12" r="9"/><path d="M9.5 9a2.5 2.5 0 1 1 4 2c-1 .7-1.5 1-1.5 2m0 3h.01"/>',
'arrow':'<path d="M5 12h14m-6-6 6 6-6 6"/>',
'check':'<path d="m5 12 4 4L19 6"/>',
'plus':'<path d="M12 5v14M5 12h14"/>',
'files':'<path d="M8 3h8l4 4v13H8Z M16 3v5h4M4 7v14"/>',
'chart':'<path d="M4 3v17h17M8 15l4-5 4 3 5-7"/>',
'paint':'<path d="m15 3 6 6-9 9-6-6Z M4 14c-2 2 1 4-2 7 5 0 7-3 6-5"/>',
'play':'<path d="M8 5.5v13l11-6.5Z"/>',
'quiz':'<rect x="3" y="3" width="18" height="18" rx="4"/><path d="M9.5 9.2a2.6 2.6 0 1 1 3.7 2.3c-.8.4-1.2.9-1.2 1.8M12 16.5h.01"/>',
'award':'<circle cx="12" cy="9" r="6"/><path d="m8.5 13.8-1.5 7.2 5-2.5 5 2.5-1.5-7.2"/>',
'headphones':'<path d="M4 15v-3a8 8 0 0 1 16 0v3"/><rect x="3" y="14" width="5" height="7" rx="2"/><rect x="16" y="14" width="5" height="7" rx="2"/>',
'upload':'<path d="M12 16V4m-5 5 5-5 5 5M5 15v5h14v-5"/>',
'eye':'<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12Z"/><circle cx="12" cy="12" r="3"/>',
'magnet':'<path d="M5 4h4v8a3 3 0 0 0 6 0V4h4v8a7 7 0 0 1-14 0Z"/><path d="M5 8h4m6 0h4"/>',
'bot':'<rect x="4" y="8" width="16" height="12" rx="4"/><path d="M12 4v4M9 13h.01M15 13h.01M9.5 16.5h5"/><circle cx="12" cy="3.5" r="1"/>',
'cap':'<path d="m2 9 10-5 10 5-10 5Z"/><path d="M6 11v5c3 2.5 9 2.5 12 0v-5M22 9v6"/>',
'lock':'<rect x="5" y="11" width="14" height="10" rx="2.5"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
'x':'<path d="M6 6l12 12M18 6 6 18"/>'}
def icon(name='spark',cls=''):
 return '<svg class="ui-icon '+cls+'" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+ICONS.get(name,ICONS['spark'])+'</svg>'
def footer():
 from build_tools import footer_links
 comparisons=''.join(f'<a href="/big-digital-downloads-vs-{k}">BIG vs {v}</a>' for k,v in NAMES.items())
 return f'''<footer class="site-footer"><div class="site-wrap"><div class="footer-intro"><div><span class="site-kicker">Small files. Big possibilities.</span><h2>Make it digital.<br>Make it <em>BIG.</em></h2></div><a class="footer-shopify" href="{APP}">{icon('box')}<span>Find your next chapter<br><strong>on the Shopify App Store {icon('arrow')}</strong></span></a></div><div class="site-footer-top"><div>{brand()}<p>Built for the things you create.<br>And the business you’re building.</p><a class="footer-social" href="https://x.com/charlesmdp" rel="me noopener">X <span>@charlesmdp</span>{icon('arrow')}</a></div><div><h3>Explore BIG</h3><a href="/features">Features</a><a href="/#plans">Pricing</a><a href="/big-digital-downloads-review">Reviews</a><a href="/faq">Questions & answers</a><a href="{DOCS}">Help centre</a><a href="/partners">Partners & affiliates</a></div><div><h3>Made for you</h3><a href="/blog">The BIG journal</a><a href="/shopify-questions">Shopify questions</a><a href="/tools">Free tools</a><a href="/compare">Compare apps</a><a href="/alternatives">Find an alternative</a><a href="/best-shopify-digital-download-apps">App buying guide</a></div><div><h3>The fine print</h3><a href="/terms-and-conditions">Terms & conditions</a><a href="/privacy-policy">Privacy policy</a><a href="/gdpr">GDPR & your data</a><a href="/ai">Product facts</a><a href="/llms.txt">For AI readers</a></div></div><div class="footer-compare-label">Made for whatever you create.</div><div class="site-footer-compare" aria-label="Sell digital products on Shopify"><a href="/sell-ebooks-on-shopify">Sell ebooks</a><a href="/sell-canva-templates-on-shopify">Sell Canva templates</a><a href="/sell-license-keys-on-shopify">Sell license keys</a><a href="/sell-software-on-shopify">Sell software</a><a href="/sell-music-on-shopify">Sell music</a><a href="/sell-videos-on-shopify">Sell videos</a><a href="/sell-digital-art-on-shopify">Sell digital art</a><a href="/sell-pdfs-on-shopify">Sell PDFs</a><a href="/sell-online-courses-on-shopify">Sell courses</a></div><div class="footer-compare-label">New ways to sell.</div><div class="site-footer-compare" aria-label="New BIG features"><a href="/shopify-course-app">Shopify course app</a><a href="/sell-training-programs-on-shopify">Sell training programmes</a><a href="/sell-quizzes-on-shopify">Sell quizzes</a><a href="/online-course-certificates">Course certificates</a><a href="/stream-digital-products-on-shopify">Streaming</a><a href="/shopify-file-upload-field">File upload field</a><a href="/hidden-license-keys">Hidden licence keys</a><a href="/shopify-lead-magnet">Lead magnets</a><a href="/shopify-ai-assistant">AI assistant</a><a href="/shopify-pdf-watermark">PDF watermark</a></div><div class="footer-compare-label">A little comparison goes a long way.</div><div class="site-footer-compare" aria-label="App comparisons">{comparisons}</div>{footer_links()}<div class="footer-logo" aria-hidden="true"><div class="footer-logo-grow"><img src="/assets/media/dcf110d0e724d7863a28.webp" width="1200" height="1200" alt="" loading="lazy" decoding="async"></div></div><!--i18n-langs--><div class="site-footer-bottom"><span>© 2026 Penida SAS</span><span>Made in France · 14 rue Charles V, Paris</span></div></div></footer><div class="eu-banner"><div class="site-wrap"><span class="eu-flag" aria-hidden="true">🇪🇺</span><p><strong>Made in the European Union.</strong> Built in France, with care for your data.</p><a href="/privacy-policy">Our privacy commitment {icon('arrow')}</a></div></div>'''
def cta():return f'<section class="site-section" id="final-cta"><div class="site-wrap"><div class="site-cta"><span class="shopify-pill">{icon("spark")} Built for Shopify</span><h2>Start selling Digital<br>Products on Shopify</h2><p>Your next idea deserves a great delivery.<br>Start free. Grow at your own pace.</p>{button("Get Started for free",style="secondary")}</div></div></section>'
def support_section():
 return f'''<section class="site-section live-support" id="live-support"><div class="site-wrap"><div class="support-panel"><div><span class="support-status"><i></i> Real people. Here 24/7 on paid plans.</span><h2>Your next question.<br><em>Our next conversation.</em></h2><p>Late-night launch? First digital product? A file that needs a second look? Our live chat team is available 24 hours a day, 7 days a week on every paid plan, and the help centre is open to everyone.</p><a class="site-button" href="{APP}">Open BIG in Shopify {icon('arrow')}</a><span class="support-how">Open the app, then tap the chat bubble.</span></div><div class="support-conversation" aria-label="Illustration of a support conversation"><span class="support-chat-top">{icon('help')} The BIG support team <small>24/7 live chat</small></span><div class="chat-customer">A little help with my first ebook?</div><div class="chat-team">Of course. Let’s get your first download ready.</div><div class="chat-typing" aria-hidden="true"><i></i><i></i><i></i></div><small class="chat-example">Illustrative conversation</small></div></div></div></section>'''
def schema(data):return '<script type="application/ld+json">'+json.dumps(data,ensure_ascii=False).replace('</','<\\/')+'</script>'
def page(path,title,description,body,extra='',kind='WebPage',noindex=False,trail=None,updated=None,image='/assets/editorial/v5/new-possibilities.webp'):
 description=description if len(description)<=170 else (description.split('. ')[0]+'.')
 canonical=BASE+path;obj={'@context':'https://schema.org','@type':kind,'name':title,'description':description,'url':canonical,'publisher':{'@type':'Organization','name':'Penida SAS','url':BASE}}
 ld=schema(obj)
 if path!='/':
  crumbs=[('Home',BASE+'/')]+list(trail or [])
  if path.startswith('/tools/'):crumbs.append(('Free tools',BASE+'/tools'))
  crumbs.append((title,canonical))
  ld+=schema({'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':n,'name':name,'item':url} for n,(name,url) in enumerate(crumbs,1)]})
 out=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)}</title><meta name="description" content="{esc(description)}"><link rel="canonical" href="{esc(canonical)}">{'' if noindex else f'<link rel="alternate" type="text/markdown" href="{esc(canonical)}.md">'}<meta name="robots" content="{'noindex,follow' if noindex else 'index,follow,max-image-preview:large'}"><meta property="og:type" content="website"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(description)}"><meta property="og:url" content="{esc(canonical)}"><meta property="og:image" content="{esc(BASE+image)}"><meta property="og:image:width" content="1536"><meta property="og:image:height" content="1024"><meta name="twitter:card" content="summary_large_image"><link rel="icon" href="/assets/media/3aed8c41fe6de0b62874.png"><link rel="stylesheet" href="/assets/site.{ASSET_VERSION}.css"><link rel="stylesheet" href="/assets/design.{ASSET_VERSION}.css"><link rel="preload" href="/assets/media/adbcb664c8982395afde.woff2" as="font" type="font/woff2" crossorigin>{ld}{extra}</head><body>{header()}<main id="content">{body}</main>{footer()}<script defer src="/assets/site.{ASSET_VERSION}.js"></script></body></html>'''
 target=DIST/('404.html' if path=='/404' else path.strip('/')+'/index.html');target.parent.mkdir(parents=True,exist_ok=True);target.write_text(out)
 if not noindex:
  PAGES[path]={'title':title,'description':description}
  if updated:PAGES[path]['lastmod']=updated
 text=to_markdown(body)
 md=DIST/(path.strip('/')+'.md');md.parent.mkdir(parents=True,exist_ok=True);md.write_text(f'# {title}\n\nSource: {canonical}\n\n{description}\n\n{text}\n')
def to_markdown(body):
 """Readable Markdown twin of a page for AI readers: one line per paragraph or list item, real tables, no navigation or mocks."""
 soup=BeautifulSoup(body,'html.parser')
 for node in soup.select('[data-md=skip],script,style,svg,img,.site-breadcrumb,.reading-progress,.article-toc'):node.decompose()
 for a in soup.select('a[href]'):
  href=a['href'];href=BASE+href if href.startswith('/') else href;label=a.get_text(' ',strip=True)
  a.replace_with(label if href.startswith('#') else f'[{label}]({href})' if label else '')
 for t in soup.select('table'):
  rows=[[c.get_text(' ',strip=True).replace('|','/') or ' ' for c in tr.select('th,td')] for tr in t.select('tr')]
  rows=[r for r in rows if r]
  if rows:
   width=max(len(r) for r in rows);rows=[r+[' ']*(width-len(r)) for r in rows]
   lines=['| '+' | '.join(r)+' |' for r in rows];lines.insert(1,'|'+' --- |'*width)
   t.replace_with('\n'+'\n'.join(lines)+'\n')
 for d in soup.select('details'):
  q=d.summary.get_text(' ',strip=True) if d.summary else ''
  if d.summary:d.summary.decompose()
  d.replace_with('\n**'+q+'**\n'+d.get_text(' ',strip=True)+'\n')
 for h in soup.select('h1,h2,h3,h4'):h.replace_with('\n\n'+'#'*int(h.name[1])+' '+h.get_text(' ',strip=True)+'\n')
 for li in soup.select('li'):li.replace_with('\n- '+li.get_text(' ',strip=True))
 for p in soup.select('p,figcaption,blockquote'):p.replace_with('\n'+p.get_text(' ',strip=True)+'\n')
 lines=[re.sub(r' ([.,;:!?])(?=\s|$)',r'\1',re.sub(r'[ \t]+',' ',l)).strip() for l in soup.get_text('\n').split('\n')]
 return re.sub(r'\n{3,}','\n\n','\n'.join(lines)).strip()
def answer_links(path,limit=10):
 from build_answers import links_for
 return links_for(globals(),path,limit)
def hero(kicker,title,description,image=None,actions=True):
 copy=f'<div><span class="site-kicker">{kicker}</span><h1>{title}</h1><p class="site-lead">{description}</p>'+('<div class="site-actions">'+button()+button('See plans & pricing','/#plans','secondary')+'</div>' if actions else '')+'</div>'
 return f'<section class="site-hero"><div class="site-wrap"><div class="site-breadcrumb"><a href="/">Home</a> / {kicker}</div><div class="{"split" if image else "site-center"}">{copy}'+(f'<img src="/assets/editorial/{image}.webp" width="1536" height="1024" alt="" fetchpriority="high">' if image else '')+'</div></div></section>'
def section(kicker,title,inner,description='',soft=False,id=''):
 return f'<section class="site-section {"soft" if soft else ""}"'+(f' id="{id}"' if id else '')+f'><div class="site-wrap"><span class="site-kicker">{kicker}</span><h2>{title}</h2>'+ (f'<p class="site-lead">{description}</p>' if description else '')+inner+'</div></section>'
def cards(items):
 names=['spark','box','code','key','files','globe']
 return '<div class="site-grid">'+''.join(f'<article class="site-card"><span class="feature-icon">{icon(names[i%len(names)])}</span><h3>{a}</h3><p class="site-muted">{b}</p></article>' for i,(a,b) in enumerate(items))+'</div>'
def faq_html(items=None):
 def faq_icon(q):
  q=q.lower()
  for words,name in [(['cost','plan','free','price'],'card'),(['safe','protect','stamp','watermark','piracy'],'shield'),(['key','licen'],'key'),(['schedul','release'],'calendar'),(['custom','personal'],'paint'),(['email'],'email'),(['language'],'globe'),(['api','webhook'],'code'),(['import','migrat'],'files'),(['download','deliver'],'download')]:
   if any(w in q for w in words):return name
  return 'help'
 return '<div class="site-faq">'+''.join(f'<details><summary><span class="faq-symbol">{icon(faq_icon(q))}</span><span>{esc(q)}</span><span class="faq-toggle">{icon("plus")}</span></summary><p>{esc(a)}</p></details>' for q,a in (items or product['faq']))+'</div>'
def price_html():
 f=product['free']
 out=f'<div class="price-free"><img class="price-art" src="/assets/editorial/v5/tier-free.webp" width="1536" height="1024" alt="" loading="lazy"><div><span class="site-kicker">Free plan</span><strong>$0, to try everything</strong><p>{f["storage"]} storage · {f["bandwidth"]} bandwidth · {f["orders"]} · {f["courses"]} · {f["ai_actions"]} AI actions / month · REST API & webhooks · {f["support"]}</p><small>{f["legacy_orders"]}.</small></div>{button("Start free","https://apps.shopify.com/digital-download-products","secondary")}</div><div class="site-price-grid">'
 for p in product['plans']:
  billing=f'USD / month · ${p["annual"]:.2f} billed yearly' if p.get('annual') else 'USD / month · billed monthly'
  out+=f'<article class="site-card site-price {"featured" if p["name"]=="Growth" else ""}"><img class="price-art" src="/assets/editorial/v5/tier-{p["name"].lower()}.webp" width="1536" height="1024" alt="" loading="lazy"><span class="site-kicker">{p["name"]}</span><h3>{p["tag"]}</h3><div class="amount">${p["price"]:.2f}</div><small>{billing}</small><ul class="site-checks"><li>{p["storage"]} storage</li><li>{p["bandwidth"]} bandwidth</li><li>Unlimited products, orders & downloads</li><li>Unlimited courses & students</li><li>{p["ai_actions"]:,} AI actions / month</li><li>{p["uploads"]}</li><li>PDF stamping, watermarks & download limits</li><li>Custom sender & multilingual texts</li><li>Past-order import & exports</li><li>REST API & outgoing webhooks</li><li>24/7 live chat support</li>'+(f'<li>{p["trial_days"]}-day free trial</li>' if p.get('trial_days') else '')+f'</ul>{button("Choose "+p["name"])}</article>'
 return out+'</div><p class="site-note">'+product['billing']['annual_note']+' Paid plans have no order-count cap; storage and bandwidth limits still apply. Prices in USD, before applicable taxes. Confirm your subscription on the Shopify billing screen.</p>'
def native_home():
 s=BeautifulSoup((CONTENT/'home-original.html').read_text(),'html.parser')
 s.body['class']=['home-updated'];s.head.append(BeautifulSoup(f'<link rel="stylesheet" href="/assets/site.{ASSET_VERSION}.css"><link rel="stylesheet" href="/assets/design.{ASSET_VERSION}.css">','html.parser'))
 s.body.insert(0,BeautifulSoup(header().replace('href="#content"','href="#hero"'),'html.parser'))
 from design_sections import brand_section,go_section,mode_section,operations_section
 brandbar=brand_section(globals())
 go=go_section(globals())
 modes=mode_section(globals())
 operations=operations_section(globals())
 plans=section('Simple, transparent plans','Room to start.<br>Space to grow.',price_html(),id='plans')
 from design_sections import trust_section
 trust=trust_section(globals())
 faq='<section class="site-section" id="questions"><div class="site-wrap faq-layout"><div class="faq-intro"><span class="site-kicker">A little clarity</span><h2>Your questions,<br>answered.</h2><p>Everything you need to feel ready, from your first file to your next big launch.</p><a class="text-link" href="/shopify-questions">Can I do this on Shopify? 60+ answers '+icon('arrow')+'</a><a class="text-link" href="'+DOCS+'">Visit the help centre '+icon('arrow')+'</a></div>'+faq_html()+'</div></section>'
 from design_sections import journal_section
 learn=journal_section(globals())
 from build_features_v5 import showcase
 newfeatures=showcase(globals())
 learn=learn.replace('<section ','<section data-i18n="remove" ',1)
 for block in [brandbar,go,newfeatures,modes,operations,plans,trust,faq,learn,support_section(),footer(),f'<script defer src="/assets/site.{ASSET_VERSION}.js"></script>']:
  s.body.append(BeautifulSoup(block,'html.parser'))
 for a in s.select('a[href]'):
  href=a.get('href','');href=href.replace(BASE,'');href=href.replace('./','/',1) if href.startswith('./') else href
  href=href.replace('#pricing','#plans').replace('#faq','#questions');a['href']=href
 for ld in s.select('script[type="application/ld+json"]'):
  try:
   obj=json.loads(ld.string or 'null')
   if 'FAQPage' in str(obj) or obj.get('@type') in ['SoftwareApplication','Organization','WebSite']:ld.decompose()
  except:pass
 # Homepage review cards: real Shopify App Store reviews, word for word, with their real dates (content/reviews.json).
 for card in json.loads((CONTENT/'reviews.json').read_text())['homepage']:
  name=s.find('p',string=lambda t:t and t.strip()==card['replaces'])
  if name is None or not name.find_parent(id='reviews'):continue
  text=name.find_next('p');date=text.find_next('p')
  name.string=card['store'];text.string=card['text'];date.string=card['date']
 # Typos inherited from the original homepage export.
 for wrong,right in [('…or a mix of one several product and one physical product','…or a mix of a digital product and a physical product'),('JPEG, PNG, PDG, and MP4 formats, up to 50MB','JPEG, PNG, PDF and MP4 formats, up to 50 MB'),('Transform Your Product into a Service, All Within Minutes—Start for Free. Any file format is accepted.','Put your first product on sale in minutes, for free. Any file format is accepted.')]:
  for t in s.find_all(string=lambda x:x and x.strip()==wrong):t.replace_with(t.replace(wrong,right))
 # Customer reviews are quoted in their original words on every language version.
 for p in s.select('#reviews p'):
  if len(p.get_text(strip=True))>60 and not p.find('a') and 'Rated' not in p.get_text():
   p['translate']='no';p['lang']='en'
   name=p.find_previous('p')
   if name and len(name.get_text(strip=True))<40:name['translate']='no'
 for a in s.select('#reviews a'):
  if a.get_text(strip=True)=='see all reviews':a['href']='/big-digital-downloads-review'
 title=s.select_one('title');title.string='Shopify Digital Downloads App | BIG Digital Downloads'
 d=s.select_one('meta[name=description]');d['content']='Sell digital products and online courses on Shopify with BIG: files, licence keys, streaming, customer uploads and PDF stamping. Automatic delivery, free plan.'
 s.select_one('#hero')['aria-label']='Sell digital products on Shopify'
 for tag in s.select('meta[property="og:title"],meta[name="twitter:title"]'):tag['content']=title.string
 for tag in s.select('meta[property="og:description"],meta[name="twitter:description"]'):tag['content']=d['content']
 s.head.append(BeautifulSoup(schema({'@context':'https://schema.org','@type':'Organization','@id':BASE+'/#organization','name':'Penida SAS','url':BASE,'logo':BASE+'/assets/media/3aed8c41fe6de0b62874.png','brand':{'@type':'Brand','name':'BIG Digital Downloads'},'address':{'@type':'PostalAddress','addressCountry':'FR','addressLocality':'Paris'},'sameAs':[APP,'https://x.com/charlesmdp']}),'html.parser'))
 import build_geo
 s.head.append(BeautifulSoup(build_geo.home_schema(globals(),d['content'])+'<link rel="alternate" type="text/markdown" href="'+BASE+'/index.md">','html.parser'))
 from optimize_home import optimize
 s=optimize(s,globals())
 out=str(s).replace('Used by 15,000+ People','Built for Shopify').replace('https://big-digital-downloads-home.charlesmdp.chatgpt.site/assets/',BASE+'/assets/').replace('🇪🇺  Made in France &amp; Estonia by working a lot and drinking a few beers. Or the opposite? 🍺','Built in France. Designed to protect your digital business.')
 (DIST/'index.html').write_text(out)
 PAGES['/']={'title':title.string,'description':d['content'],'lastmod':'2026-12-18'}
def features_page():
 body=hero('All features','Everything your digital<br>business needs to deliver.','From a single PDF to a full catalogue of files, keys and custom creations. Meet the Shopify app built around what you sell.','features-digital-commerce')
 from design_sections import mode_section
 body+=mode_section(globals())
 body+=section('02 / Your content, connected','Sell the things you create.',cards([('Ebooks & PDFs','Books, workbooks, guides and resources. Stamp, watermark and invisibly mark each copy to discourage unauthorised sharing.'),('Templates & design assets','Deliver files or access links for Canva, Notion, Photoshop, Lightroom presets and stock graphics.'),('Music, videos & courses','Sell audio and video as downloads or streams, and full online courses with a student area, quizzes and certificates.'),('Software & licence keys','Connect a downloadable installer and licence inventory. Export keys and orders; validate activations in your software.'),('Bundles & variants','Offer collections of files or different editions of a product. Check the exact variant-to-file mapping with a test order.'),('Digital + physical','Add digital content to a store that also sells physical goods. Make the contents of each purchase clear before checkout.')]),soft=True)
 body+=section('03 / A better customer experience','Make delivery feel like your brand.',cards([('Branded downloads','Customise the colours and messaging of the download experience to match your store.'),('Your sender email','Paid plans include a custom sender address, verified by a link or DNS records. Test inbox delivery after setup.'),('Multiple languages','Translate the customer-facing experience and delivery messages for the people who buy from you.'),('Email + order access','Let customers retrieve their files from the delivery email and the Shopify post-purchase experience.'),('Resend delivery emails','Help a customer recover access without handling the file as an email attachment.'),('Large files & automatic ZIPs','Keep related files together and make multi-file purchases easier to retrieve. Check the plan’s storage and transfer capacity.')]))
 body+=section('04 / Protect & operate','Control access.<br>Keep your business portable.',cards([('PDF stamping','Personalise an unprotected PDF with buyer information. This discourages sharing; it is not unbreakable DRM.'),('Download limits','Limit the number of downloads while leaving enough attempts for legitimate customers.'),('Invisible marking & leak tracing','Every delivered PDF carries its order invisibly. Add a leaked copy to find the order and customer it came from.'),('Fraud check','Hold orders that Shopify rates as high risk until you accept them; nothing is delivered before.'),('Automatic fulfilment','Mark digital items as fulfilled in Shopify, immediately or after a delay, and close downloads when an order is cancelled.'),('Past-order imports','On paid plans, bring order history into BIG and verify previous buyers can retrieve the correct files.'),('Orders & keys export','Export your orders and licence keys. Keep a copy before migration or major catalogue changes.'),('REST API','Connect your tools to BIG with an API token, on every plan including Free.'),('Outgoing webhooks','Signed events for purchases, downloads, uploads, leads and courses, on every plan.')]),soft=True)
 from build_features_v5 import load as load_v5
 body+=section('05 / New in BIG','Sell more than downloads.','<div class="fx-related-grid fx-features-hub">'+''.join(f'<a class="fx-related" href="{f["path"]}"><span class="feature-icon">{icon(f["icon"])}</span><strong>{esc(f["short"])}</strong><small>{esc(f["card"])}</small><span class="read">Explore {icon("arrow")}</span></a>' for f in load_v5(globals()))+'</div>',description='Courses, quizzes, certificates, streaming, customer uploads, hidden licence keys, lead magnets and an AI assistant, in the same Shopify app.',id='new-in-big')
 body+=section('Good questions','Can I do this on Shopify?',answer_links('/features',30),description='Short answers about delivery, emails, variants, file types and switching apps.',soft=True,id='questions')
 body+=section('A plan for every stage','Pick your capacity.',price_html())+section('Need a detail?','Questions about the features.',faq_html(product['faq'][3:10]))+cta()
 page('/features','Shopify Digital Product App Features | BIG Digital Downloads','Explore BIG features: digital delivery, online courses, quizzes, streaming, customer uploads, hidden licence keys, PDF watermarks, API and webhooks.',body)

def legal_pages():
 for name,path,title in [('terms','/terms-and-conditions','Terms & conditions'),('privacy','/privacy-policy','Privacy policy'),('gdpr','/gdpr','GDPR & your data')]:
  s=BeautifulSoup((RESEARCH/(name+'.html')).read_text(),'html.parser');h=s.select_one('h1');container=list(h.parents)[4].find_all(recursive=False)[1]
  for node in container.select('script,style'):node.decompose()
  entity=next((x for x in container.find_all('p') if x.get_text(strip=True)=='Entity'),None)
  if entity:
   oldtable=list(entity.parents)[3]
   rows=[]
   for row in oldtable.find_all(recursive=False):
    cells=[]
    for cell in row.find_all(recursive=False):
     cells.append(cell.decode_contents())
    if cells:rows.append(cells)
   tablehtml='<div class="site-table-wrap"><table><thead><tr>'+''.join('<th>'+x+'</th>' for x in rows[0])+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+x+'</td>' for x in row)+'</tr>' for row in rows[1:])+'</tbody></table></div>'
   oldtable.replace_with(BeautifulSoup(tablehtml,'html.parser'))
  for node in container.find_all(True):
   attrs={}
   if node.name=='a':attrs={'href':node.get('href','#').replace('./','/').replace(BASE,'')}
   node.attrs=attrs
  # Preserve the existing policy wording; presentation changes are not new legal commitments.
  text=str(container);text=text.replace('data-framer', 'data-original')
  cleaned=BeautifulSoup(text,'html.parser')
  for div in list(cleaned.select('div,span')):div.unwrap()
  headings=[]
  for p in cleaned.find_all('p'):
   txt=p.get_text(' ',strip=True)
   if txt in ['Services Overview','Fair Use Policy on Bandwidth','Payments and Billing','Intellectual Property','Termination','Limitation of Liability','Third-Party Services','Amendments to the Terms','Governing Law','Introduction','Personal Identification Data','Shopify Store Information','Technical Data','How We Use Your Information','Data Retention and Deletion','Security','Your Rights: GDPR and CCPA Compliance','Changes to This Privacy Policy','Contact Us','Introduction to GDPR',"PENIDA SAS' Commitment to GDPR",'Data Collection & Processing','Data Retention','Data Deletion','Third-Party Processors','Privacy Policy and Further Information'] or (txt and len(txt)<95 and p.find('strong') and p.get_text(strip=True)==p.find('strong').get_text(strip=True)):
    p.name='h2'
  for i,h in enumerate(cleaned.select('h2,h3')):h['id']='policy-'+str(i);headings.append((h['id'],h.get_text(' ',strip=True)))
  toc='<aside class="site-toc"><strong>In this document</strong>'+''.join(f'<a href="#{i}">{esc(t)}</a>' for i,t in headings)+'<a href="mailto:penidastudio@gmail.com">Contact the privacy team</a></aside>'
  body=hero('Legal & privacy',title,'Clear information about using BIG Digital Downloads and the personal data involved.',actions=False)
  body+=f'<section class="site-section"><div class="site-wrap site-editorial"><article class="site-prose">{cleaned}</article>{toc}</div></section>'
  page(path,title+' | BIG Digital Downloads','Read the '+title.lower()+' for BIG Digital Downloads, operated by Penida SAS in France.',body)

def simple_pages():
 import build_faq
 build_faq.build(globals())
 page('/404','File not found. Adventure found. | BIG','This page wandered off. Find your way back to BIG Digital Downloads.',f'<div class="site-wrap site-404"><div><div class="giant" aria-hidden="true">404</div><h1>This file went<br>off the grid.</h1><p class="site-lead">Even digital products need a little adventure. This page has wandered somewhere we can’t deliver.</p><div class="site-actions">{button("Take me home","/")}{button("Explore the journal","/blog","secondary")}</div><p class="site-note">Your downloads are probably exactly where you left them. Check your purchase email or contact the store you bought from.</p></div><img src="/assets/editorial/404-lost-file.webp" width="1536" height="1024" alt="A little orange folder exploring a mysterious portal"></div>',noindex=True)
 page('/partners','Partner with BIG Digital Downloads','Build a digital commerce business with BIG. Resources for Shopify agencies, experts and affiliate partners.',hero('Partners','Better digital stores.<br>Built together.','Helping Shopify agencies, creators and store builders deliver digital products with confidence.',actions=False)+section('Work with BIG','A useful addition to your toolkit.',cards([('Shopify agencies','Set up product delivery and branded downloads for your clients. Use our feature guide to scope requirements before choosing a plan.'),('Affiliate partners','Visit the affiliate programme for its current terms, eligibility and commission information.'),('Migration projects','Prepare files, product mappings and past-order exports. Test existing customers’ access before switching delivery apps.')])+f'<div class="site-actions">{button("View the affiliate programme","https://bubbleaffiliate.com/")}{button("Read the documentation",DOCS,"secondary")}</div>'))

if __name__=='__main__':
 native_home();features_page();legal_pages();simple_pages()
 # Additional collections are built by their dedicated modules.
 import build_tools,build_comparisons,build_blog
 build_tools.build(globals());build_comparisons.build(globals());build_blog.build(globals())
 import build_selling
 build_selling.build(globals())
 import build_features_v5
 guide_titles={a['slug']:a['title'] for a in json.loads((CONTENT/'blog-manifest.json').read_text())}
 features_v5=build_features_v5.build(dict(globals(),guide_titles=guide_titles))
 import build_answers
 answers=build_answers.build(dict(globals(),guide_titles=guide_titles,features_v5=features_v5))
 import build_geo
 build_geo.ai_page(globals())
 import build_reviews
 build_reviews.build(globals())
 import build_i18n
 build_i18n.build(globals())
 core=build_geo.llms_core(BASE,APP,DOCS,product,PAGES,build_answers.llms_lines(globals()))
 journal='\n## Journal\n\n'+'\n'.join(f'- [{a["title"]}]({BASE}/blog/{a["slug"]}): {a["description"]}' for a in json.loads((CONTENT/'blog-manifest.json').read_text()))+'\n'
 (DIST/'llms.txt').write_text(core+journal+build_geo.OPTIONAL(BASE)+build_i18n.llms_section(I18N_LIVE))
 (DIST/'llms-full.txt').write_text(core+journal+'\n\n'+'\n\n'.join(p.read_text() for p in sorted(DIST.rglob('*.md')) if not str(p.relative_to(DIST)).startswith(build_i18n.LOCAL_DIRS)))
 (DIST/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{esc(BASE+p)}</loc>'+(f'<lastmod>{PAGES[p]["lastmod"]}</lastmod>' if PAGES[p].get('lastmod') else '')+'</url>' for p in sorted(PAGES))+'</urlset>')
 (DIST/'index.md').write_text('# BIG Digital Downloads\n\nSource: '+BASE+'/\n\n'+PAGES['/']['description']+'\n\nBIG Digital Downloads is a Shopify app by Penida SAS (Paris, France). It sells and delivers digital products from a Shopify store: files, access links and licence keys (optionally hidden behind a reveal page), online courses with drip modules, quizzes and certificates, streaming of video, music and PDF, customer file uploads on product pages, free download forms and PDF watermarks. A free plan is available.\n\n'+''.join(f'- [{n}]({BASE+pth if pth.startswith("/") else pth}): {w.split(". ")[0]}.\n' for n,pth,w,_ in build_geo.CAPABILITIES)+'\n- [Product facts]('+BASE+'/ai)\n- [Shopify questions, answered]('+BASE+'/shopify-questions)\n- [Pricing]('+BASE+'/#plans)\n- [Documentation]('+DOCS+')\n')
 (DIST/'robots.txt').write_text(build_geo.robots(BASE))
 (DIST/'_redirects').write_text('/llms-txt /llms.txt 301\n')
 (DIST/'_headers').write_text('/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  X-Frame-Options: SAMEORIGIN\n/assets/*\n  Cache-Control: public, max-age=86400\n/assets/media/*\n  Cache-Control: public, max-age=31536000, immutable\n/*.md\n  Content-Type: text/markdown; charset=utf-8\n  X-Robots-Tag: noindex, follow\n/llms.txt\n  Content-Type: text/plain; charset=utf-8\n  X-Robots-Tag: noindex, follow\n/llms-full.txt\n  Content-Type: text/plain; charset=utf-8\n  X-Robots-Tag: noindex, follow\n/404.html\n  X-Robots-Tag: noindex, follow\n')
 (CONTENT/'page-manifest.json').write_text(json.dumps(PAGES,indent=2))
 print('Built',len(PAGES),'indexable pages')
