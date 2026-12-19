"""Keep the original art/layout, deliver one static tree instead of hydrating a second site."""
from bs4 import BeautifulSoup, Comment
import re, hashlib, json, html

def optimize(s, g):
    dist=g['DIST']; root=s.select_one('[data-framer-root]')
    # These sections were replaced, not merely visually collapsed.
    for selector in ['#pricing','#faq','.framer-9DWcw']:
        for node in s.select(selector): node.decompose()
    for node in list(root.find_all(recursive=False)):
        if not node.get('id'): node.decompose()
    final=s.select_one('#faqs')
    for node in list(final.find_all(recursive=False)):
        if 'framer-1oqn4ss' not in node.get('class',[]): node.decompose()
    # Keep the desktop component tree. Responsive CSS adapts this same content.
    for node in list(s.select('.hidden-1mmbk9o')):
        if node.parent: node.decompose()
    for node in s.select('[class]'):
        node['class']=[c for c in node['class'] if not c.startswith('hidden-')]
    from home_interactions import restore
    restore(s, g)
    # The remaining shared hero title is the sole H1, at every viewport.
    for node in s.select('h1')[1:]: node.name='p'
    for node in s.select('[data-framer-appear-id]'):
        node['style']=re.sub(r'opacity\s*:\s*0\.001\s*;?', 'opacity:1;', node.get('style',''))
        node['style']=re.sub(r'transform:[^;]+;?', '', node.get('style',''))
    # Framer hydration reinstated removed FAQ, prices and breakpoint copies.
    for node in list(s.select('script')):
        if node.get('type')=='application/ld+json' or '/assets/site.js' in node.get('src',''): continue
        node.decompose()
    for node in s.select('link[rel="modulepreload"],link[rel="preload"][as="script"]'): node.decompose()
    styles=[]
    for node in list(s.select('style')):
        styles.append(node.get_text()); node.decompose()
    (dist/'assets/home-original.css').write_text('\n'.join(styles))
    css=s.new_tag('link',rel='stylesheet',href='/assets/home-original.css?v=4')
    first=s.head.find('link',rel='stylesheet')
    if first: first.insert_before(css)
    else: s.head.append(css)
    # Cache the original detailed vector artwork separately from the document.
    templates=s.select_one('#svg-templates')
    if templates:
        # HTML parsers lowercase SVG names; standalone SVG is case-sensitive XML.
        # Preserve filters/gradients (otherwise the original 3D artwork disappears).
        artwork=templates.decode_contents()
        for name in ['clipPath','feBlend','feColorMatrix','feComposite','feFlood',
                     'feGaussianBlur','feMorphology','feOffset','linearGradient',
                     'radialGradient','feMerge','feMergeNode']:
            artwork=re.sub(r'(<\/?|<)'+name.lower()+r'(?=[\s>])',lambda m:m.group(1)+name,artwork)
        for name in ['viewBox','filterUnits','gradientUnits','gradientTransform',
                     'maskUnits','maskContentUnits','stdDeviation','preserveAspectRatio']:
            artwork=re.sub(r'\b'+name.lower()+r'=', name+'=', artwork)
        artwork='<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">'+artwork+'</svg>'
        artwork_version=hashlib.sha256(artwork.encode()).hexdigest()[:10]
        (dist/'assets/home-icons.svg').write_text(artwork)
        templates.decompose()
        for node in s.select('use'):
            for attr in ['href','xlink:href']:
                val=node.get(attr,'')
                if val.startswith('#svg'): node[attr]='/assets/home-icons.svg?v='+artwork_version+val
    for comment in s.find_all(string=lambda text:isinstance(text,Comment) and not text.startswith('i18n-')): comment.extract()
    for img in s.select('img'):
        img['decoding']='async'
        if not img.find_parent(id='hero') and not img.find_parent('header'): img['loading']='lazy'
    # Drop hydration-only metadata, retain CSS hooks and semantic attributes.
    for node in s.find_all(True):
        for attr in list(node.attrs):
            if attr.startswith('data-framer-') and attr not in ['data-framer-root','data-framer-component-type','data-framer-name','data-framer-appear-id']: del node[attr]
    review=g['product']['reviews']
    for text in list(s.find_all(string=True)):
        if '800+ Reviews' in text:
            text.replace_with(text.replace('800+ Reviews',f"{review['rating']}/5 from {review['count']} Shopify reviews"))
        elif 'Read hundreds of reviews from Shopify merchants' in text:
            text.replace_with(text.replace('Read hundreds of reviews from Shopify merchants',f"Rated {review['rating']}/5 from {review['count']} Shopify reviews"))
    badge=s.find(string=lambda text:text and f"{review['count']} Shopify reviews" in text)
    if badge and not badge.find_parent('a'):
        a=s.new_tag('a',href=review['url']);a['class']='hero-review-link';badge.wrap(a)
    for node in s.select('#hero .framer-1tf2xmu-container,#hero .framer-g449wg-container,#hero .framer-1ag8jke-container,#hero .framer-1b2i6fq-container'):
        node['class']=node.get('class',[])+['hero-floating-card']
    # One responsive headline replaces the original nested tablet/mobile branches.
    hero_title(s,g)
    # Layer names left by the template this homepage was built from (another product's copy) become neutral labels.
    for el in s.find_all(attrs={'data-framer-name': True}):
        el['data-framer-name'] = TEMPLATE_NAMES.get(el['data-framer-name'], el['data-framer-name'])
    v=hashlib.sha256((dist/'assets/home-static.css').read_bytes()+(dist/'assets/home-static.js').read_bytes()).hexdigest()[:10]
    s.head.append(s.new_tag('link',rel='stylesheet',href='/assets/home-static.css?v='+v))
    s.body.append(s.new_tag('script',src='/assets/home-static.js?v='+v,defer=True))
    from original_islands import build
    build(dist)
    runtime_version=hashlib.sha256((dist/'assets/runtime-v3/original-components.mjs').read_bytes()).hexdigest()[:12]
    loader=dist/'assets/home-islands.js'
    loader.write_text(loader.read_text().replace('original-components.mjs', 'original-components.mjs?v='+runtime_version))
    island_version=hashlib.sha256((dist/'assets/home-islands.js').read_bytes()).hexdigest()[:10]
    s.body.append(s.new_tag('script',type='module',src='/assets/home-islands.js?v='+island_version))
    return s


TEMPLATE_NAMES = {'Cowlendar is a Free Booking App on Shopify': 'Headline', 'Transform any product into a bookable service on our appointment app.': 'Subtitle', 'Ready to Upgrade Your Booking Experience?': 'Call to action'}

DIAMOND = ('<svg viewBox="0 0 16 14" width="22" height="19" fill="none" aria-hidden="true" focusable="false"><path d="m13 0-1 5-4 9 8-9.5L13 0ZM3 0l1 5 4 9-8-9.5L3 0Z" fill="#1495CC"/>'
           '<path d="m3 0 1 5 4 9 4-9 1-5H3Z" fill="#58B7DF"/><path d="M8 14 4 5l-4-.5L8 14ZM8 14l4-9 4-.5L8 14Z" fill="#035F86"/><path d="M8 5.5 4 5l4 9 4-9-4 .5Z" fill="#1495CC"/>'
           '<path d="m4 5 4-5 4 5-4.001.5L4 5Z" fill="#A9DEF4"/><path d="M4 5 3 0h5L4 5ZM12 5l1-5H8l4 5Z" fill="#58B7DF"/><path d="M4 5 3 0 0 4.5 4 5ZM12 5l1-5 3 4.5-4 .5Z" fill="#1495CC"/></svg>')
REVENUE = 'More than $15,000,000 in digital product sales every month'
DELIVERED = 'More than 1,000,000 digital products delivered every month'
SUBTITLE = 'Sell ebooks, PDFs, online courses, license keys, templates, music and videos on Shopify, delivered automatically and securely after every order.'
TRUST = 'Used by more than 89,000 businesses worldwide'


def hero_title(s, g):
    """The rotating phrase is the page's only headline, with an icon for each word; a floating Built for Shopify badge."""
    import hero_icons
    hero = s.select_one('#hero')
    old = hero.select_one('.framer-19aczei')
    if old: old.decompose()
    title = hero.select_one('.framer-r8lekp')
    title.name = 'h1'
    title['class'] = title.get('class', []) + ['hero-title']
    line = title.select_one('.framer-vf1kqr')
    if line: line.insert_before(' ')  # the headline reads as one sentence: "Digital Products on Shopify…"
    box = hero.select_one('.framer-1mk0pm2-container')
    folder = box.find(True, recursive=False)
    folder['class'] = folder.get('class', []) + ['hero-icon', 'is-active']
    box['class'] = box.get('class', []) + ['hero-icons']
    for n, svg in enumerate(hero_icons.ICONS, 1):
        box.append(BeautifulSoup(f'<span class="hero-icon" data-icon="{n}">{svg}</span>', 'html.parser'))
    for old_text, new_text in [('Upload your digital products and start selling in 5 minutes.', SUBTITLE), ('Used by 15,000+ People', TRUST)]:
        node = hero.find('p', string=lambda t, o=old_text: t and t.strip() == o)
        assert node is not None, old_text
        node.string = new_text
    # The proof line cycles through three figures (home-static.js turns each one to dust).
    node['data-lines'] = json.dumps([TRUST, REVENUE, DELIVERED], ensure_ascii=False)
    node['class'] = node.get('class', []) + ['hero-proof']
    # A verb before the rotating word: "Sell Ebooks on Shopify in 3 easy steps."
    label = hero.select_one('.framer-2vgzwx')
    word = label.find('p')
    style = re.sub(r'--framer-text-color:[^;]+', '--framer-text-color:rgb(255, 255, 255)', word.get('style', ''))
    label.insert_before(BeautifulSoup(f'<div class="hero-sell"><p class="framer-text" style="{html.escape(style, quote=True)}">Sell</p></div>', 'html.parser'))
    label.insert_before(' ')
    # The word and its icon move together when the headline wraps.
    group = BeautifulSoup('<div class="hero-word-group"></div>', 'html.parser').div
    label.wrap(group)
    group.append(hero.select_one('.framer-1mk0pm2-container').extract())
    panel = hero.select_one('.framer-1r56raj')
    panel.append(BeautifulSoup(f'<a class="bfs-badge" href="{g["APP"]}" rel="noopener">{DIAMOND}<span>Built for Shopify</span></a>', 'html.parser'))
