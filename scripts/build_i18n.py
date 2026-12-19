"""Localized copies of the key pages: French, Spanish, German, Brazilian Portuguese, Italian and Japanese.

English is the source. Once the English site is built, every page listed in content/i18n/config.json
is rendered again in each language from that language's translation memory, content/i18n/<lang>/*.json
(JSON objects: English segment -> translation). A segment is a text block of the page (its inline tags
are written as numbered placeholders such as <a3>…</a3> or <x4/>), an alt text or label, the title,
the description or a JSON-LD string. A page goes live in a language only when every one of its segments
is translated, so a half-English page is never published. Links to pages that exist in the same
language point there; other links keep the English page.

When English text changes, its old translation stops matching and that page leaves the language until
the new segments are translated. After `npm run build`:
    .venv/bin/python scripts/build_i18n.py todo
writes the missing segments to content/i18n/_todo/<lang>/<page>.json. Put the translations in
content/i18n/<lang>/<page>.json and rebuild.
"""
import html
import json
import re
import sys
from pathlib import Path

from bs4 import BeautifulSoup, Comment, NavigableString, Tag
from bs4.element import CData, Declaration, Doctype, ProcessingInstruction

ROOT = Path(__file__).resolve().parents[1]
I18N = ROOT / 'content' / 'i18n'
CONFIG = json.loads((I18N / 'config.json').read_text())
LANGS = CONFIG['languages']
PAGES = CONFIG['pages']
NO_TRANSLATE = set(CONFIG.get('no_translate', []))
BASE = 'https://www.bigdigitaldownload.com'
PREFIXES = tuple('/' + code for code in LANGS)
LOCAL_DIRS = tuple(f'{code}/' for code in LANGS) + tuple(f'{code}.md' for code in LANGS)


def is_localized(path):
    return path.startswith(tuple(p + '/' for p in PREFIXES)) or path in PREFIXES

BLOCK = {'address', 'article', 'aside', 'blockquote', 'body', 'dd', 'details', 'dialog', 'div', 'dl', 'dt', 'fieldset',
         'figcaption', 'figure', 'footer', 'form', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'header', 'hr', 'li', 'main', 'nav',
         'ol', 'p', 'pre', 'section', 'summary', 'table', 'tbody', 'thead', 'tfoot', 'tr', 'td', 'th', 'ul', 'caption',
         'menu', 'output', 'html', 'legend', 'option', 'optgroup'}
SKIP = {'script', 'style', 'svg', 'noscript', 'template', 'code', 'pre', 'math', 'iframe', 'object', 'canvas', 'video',
        'audio', 'select', 'textarea', 'head', 'kbd', 'samp'}
ATOMIC = SKIP | {'img', 'br', 'wbr', 'input', 'picture', 'source', 'hr'}
PREFIX = {'a': 'a', 'strong': 'b', 'b': 'b', 'em': 'i', 'i': 'i', 'span': 's', 'small': 'm', 'sup': 'u', 'sub': 'd',
          'mark': 'k', 'label': 'l', 'time': 't', 'abbr': 'r', 'button': 'n', 'q': 'q'}
ATTRS = ('alt', 'title', 'aria-label', 'placeholder', 'data-one', 'data-many', 'data-show', 'data-hide', 'data-on-title',
         'data-on-body', 'data-off-title', 'data-off-body', 'data-on-label', 'data-off-label')
META = ('description', 'og:title', 'og:description', 'twitter:title', 'twitter:description')
LD_TEXT = {'name', 'description', 'text', 'headline', 'alternativeHeadline', 'featureList', 'abstract', 'slogan', 'caption'}
LD_URL = {'url', 'item', 'mainEntityOfPage'}
LETTER = re.compile(r'[^\W\d_]')
TOKEN = re.compile(r'<(/?)([a-z])(\d+)(/?)>')
WS = re.compile(r'[ \t\n\r\f]+')
# Lists translated item by item. The hero words get their own keys: before a verb they may need an article.
LISTS = {'data-words': 'hero word: ', 'data-lines': ''}
EMPTY = '⌀'  # a translation that deliberately leaves an element out in that language
PLACEHOLDER_SWITCH = '<!--i18n-switch-->'
PLACEHOLDER_LANGS = '<!--i18n-langs-->'


def page_key(path):
    return 'home' if path == '/' else path.strip('/').replace('/', '__')


def norm(text):
    return WS.sub(' ', text).strip(' ')


def is_text(node):
    return isinstance(node, NavigableString) and not isinstance(node, (Comment, Doctype, CData, ProcessingInstruction, Declaration))


def skipped(el):
    return el.name in SKIP or el.get('translate') == 'no' or 'notranslate' in (el.get('class') or []) or el.get('data-i18n') in ('keep', 'remove')


def has_block(el):
    stack = [c for c in el.children if isinstance(c, Tag)]
    while stack:
        node = stack.pop()
        if node.name in BLOCK:
            return True
        if node.name not in ATOMIC:
            stack.extend(c for c in node.children if isinstance(c, Tag))
    return False


def direct_text(el):
    return any(is_text(c) and c.strip() for c in el.children)


def translatable(key):
    plain = TOKEN.sub('', key)
    return bool(LETTER.search(plain)) and norm(html.unescape(plain)) not in NO_TRANSLATE


def collect(el, out):
    """Text blocks of an element, in document order: ('html', element) or ('text', string node)."""
    if skipped(el):
        return
    if not has_block(el):
        if direct_text(el):
            out.append(('html', el))
            return
        for c in el.children:
            if isinstance(c, Tag):
                collect(c, out)
        return
    for c in el.children:
        if is_text(c):
            if c.strip():
                out.append(('text', c))
        elif isinstance(c, Tag):
            collect(c, out)


def encode(el):
    parts, tokens, n = [], {}, [0]

    def walk(node):
        for c in node.children:
            if is_text(c):
                parts.append(html.escape(str(c), quote=False))
                continue
            if not isinstance(c, Tag):
                continue
            n[0] += 1
            if c.name in ATOMIC or skipped(c):
                token = f'x{n[0]}'
                tokens[token] = c
                parts.append(f'<{token}/>')
                continue
            token = PREFIX.get(c.name, 'g') + str(n[0])
            tokens[token] = c
            parts.append(f'<{token}>')
            walk(c)
            parts.append(f'</{token}>')
    walk(el)
    raw = ''.join(parts)
    return norm(raw), tokens, raw


def open_tag(tag):
    attrs = ''
    for k, v in tag.attrs.items():
        if v is None:
            attrs += f' {k}'
        else:
            attrs += f' {k}="{html.escape(" ".join(v) if isinstance(v, list) else str(v), quote=True)}"'
    return f'<{tag.name}{attrs}>'


def token_problem(key, value):
    """Why a translation cannot replace its segment, or None."""
    if sorted(m.group(0).replace('/', '') for m in TOKEN.finditer(key)) != sorted(m.group(0).replace('/', '') for m in TOKEN.finditer(value)):
        return 'placeholders differ'
    stack = []
    for close, letter, num, void in TOKEN.findall(value):
        name = letter + num
        if void:
            continue
        if close:
            if not stack or stack.pop() != name:
                return 'placeholders badly nested'
        else:
            stack.append(name)
    return 'placeholders not closed' if stack else None


def decode(value, tokens):
    out, pos = [], 0
    for m in TOKEN.finditer(value):
        out.append(value[pos:m.start()])
        pos = m.end()
        close, letter, num, void = m.groups()
        node = tokens[letter + num]
        out.append(str(node) if void else f'</{node.name}>' if close else open_tag(node))
    out.append(value[pos:])
    return ''.join(out)


class Memory:
    """All translations of one language. Keys are English segments; plain() finds a block by its text alone."""

    def __init__(self, lang):
        self.lang = lang
        self.map = {}
        folder = I18N / lang
        for f in sorted(folder.glob('*.json')) if folder.exists() else []:
            for k, v in json.loads(f.read_text()).items():
                if isinstance(v, str) and v.strip():
                    self.map[norm(k)] = v
        self.plain_map = {}
        for k, v in self.map.items():
            if TOKEN.search(k):
                self.plain_map.setdefault(norm(html.unescape(TOKEN.sub('', k))), norm(html.unescape(TOKEN.sub('', v))))

    def get(self, key):
        return self.map.get(key)

    def plain(self, text):
        key = html.escape(norm(text), quote=False)
        if key in self.map:
            return html.unescape(self.map[key])
        return self.plain_map.get(norm(text))


def ld_strings(obj, parent_key=None):
    """Translatable strings of a JSON-LD value, as (container, key) handles."""
    found = []
    if isinstance(obj, dict):
        kind = obj.get('@type')
        for k, v in obj.items():
            if isinstance(v, str) and k in LD_TEXT and not (k == 'name' and kind in ('Organization', 'Brand', 'Person', 'Offer', 'SoftwareApplication', 'WebSite')):
                found.append((obj, k))
            elif isinstance(v, list) and k in LD_TEXT:
                found.extend((v, i) for i, x in enumerate(v) if isinstance(x, str))
            else:
                found.extend(ld_strings(v, k))
    elif isinstance(obj, list):
        for x in obj:
            found.extend(ld_strings(x, parent_key))
    return found


def segments_of(soup):
    """Every translatable segment of a full page: (kind, key, handle)."""
    out = []
    body = soup.body
    for node in body.select('[data-i18n="remove"]'):
        node.decompose()
    blocks = []
    collect(body, blocks)
    for kind, node in blocks:
        if kind == 'html' and (node.get('data-words') or node.get('data-lines')):
            continue  # shows the first item of its translated list
        if kind == 'html':
            key, tokens, raw = encode(node)
            if translatable(key):
                out.append(('html', key, (node, tokens, raw)))
        else:
            key = html.escape(norm(str(node)), quote=False)
            if translatable(key):
                out.append(('text', key, node))
    for el in body.find_all(True):
        if any(skipped(p) for p in [el, *el.parents] if isinstance(p, Tag) and p.name != '[document]'):
            continue
        for attr in ATTRS:
            v = el.get(attr)
            if isinstance(v, str) and LETTER.search(v):
                key = html.escape(norm(v), quote=False)
                if translatable(key):
                    out.append(('attr', key, (el, attr)))
        for list_attr, prefix in LISTS.items():
            items = el.get(list_attr)
            if items:
                for i, w in enumerate(json.loads(items)):
                    out.append(('word', prefix + html.escape(norm(w), quote=False), (el, list_attr, i)))
    title = soup.title
    if title and title.string:
        out.append(('seo-title', html.escape(norm(title.string), quote=False), title))
    for meta in soup.head.find_all('meta'):
        name = meta.get('name') or meta.get('property')
        if name in META and meta.get('content'):
            out.append(('seo-description' if 'description' in name else 'seo-title', html.escape(norm(meta['content']), quote=False), meta))
    for script in soup.find_all('script', type='application/ld+json'):
        data = json.loads(script.string or 'null')
        for container, k in ld_strings(data):
            v = container[k]
            if LETTER.search(v) and v not in NO_TRANSLATE and not v.startswith('http'):
                out.append(('json', html.escape(norm(v), quote=False), (script, data, container, k)))
    return out


def localize_links(soup, lang, live):
    for a in soup.find_all('a', href=True):
        href = a['href']
        if href.startswith(BASE + '/'):
            href = href[len(BASE):]
        if not href.startswith('/') or href.startswith('//'):
            continue
        path, hsep, frag = href.partition('#')
        path, qsep, query = path.partition('?')
        clean = path.rstrip('/') or '/'
        target = live.get(clean, {}).get(lang)
        if target:
            a['href'] = target + (qsep + query if qsep else '') + (hsep + frag if hsep else '')
        elif not clean.startswith(PREFIXES) and not clean.startswith(('/assets/', '/llms')):
            a['hreflang'] = 'en'


def localize_url(url, lang, live):
    if not isinstance(url, str) or not url.startswith(BASE + '/'):
        return url
    path, hsep, frag = url[len(BASE):].partition('#')
    clean = path.rstrip('/') or '/'
    target = live.get(clean, {}).get(lang)
    return BASE + target + (hsep + frag if hsep else '') if target else url


def localize_ld(obj, lang, live):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in LD_URL and isinstance(v, str):
                obj[k] = localize_url(v, lang, live)
            else:
                localize_ld(v, lang, live)
    elif isinstance(obj, list):
        for x in obj:
            localize_ld(x, lang, live)


def translate_page(source_html, lang, memory):
    """(translated soup, missing keys, broken keys) for one page and one language."""
    soup = BeautifulSoup(source_html, 'html.parser')
    segs = segments_of(soup)
    missing, broken = [], []
    for kind, key, handle in segs:
        value = memory.get(key)
        if value is None and kind == 'json':
            plain = memory.plain(html.unescape(key))
            value = html.escape(plain, quote=False) if plain else None
        if value is None:
            missing.append((kind, key))
            continue
        if kind == 'html':
            problem = token_problem(key, value)
            if problem:
                broken.append((key, problem))
    if missing or broken:
        return None, missing, broken
    # Attributes first: a block's inline tags are rebuilt from the original elements, so they carry their translated attributes.
    order = {'attr': 0, 'word': 0, 'html': 1, 'text': 1}
    for kind, key, handle in sorted(segs, key=lambda x: order.get(x[0], 2)):
        value = memory.get(key)
        if kind == 'html' and value == EMPTY:
            handle[0].clear()
            handle[0]['hidden'] = ''
        elif kind == 'html':
            node, tokens, raw = handle
            lead = ' ' if raw[:1].isspace() else ''
            trail = ' ' if raw[-1:].isspace() else ''
            frag = BeautifulSoup(lead + decode(value, tokens) + trail, 'html.parser')
            node.clear()
            for child in list(frag.contents):
                node.append(child.extract())
        elif kind == 'text':
            raw = str(handle)
            lead = ' ' if raw[:1].isspace() else ''
            trail = ' ' if raw[-1:].isspace() else ''
            handle.replace_with(NavigableString(lead + html.unescape(value) + trail))
        elif kind == 'attr':
            el, attr = handle
            el[attr] = html.unescape(value)
        elif kind == 'word':
            el, list_attr, i = handle
            items = json.loads(el[list_attr])
            items[i] = html.unescape(value)
            el[list_attr] = json.dumps(items, ensure_ascii=False)
            if i == 0:
                el.string = items[0]
        elif kind == 'seo-title' and handle.name == 'title':
            handle.string = html.unescape(value)
        elif kind in ('seo-title', 'seo-description'):
            handle['content'] = html.unescape(value)
        elif kind == 'json':
            script, data, container, k = handle
            container[k] = memory.plain(html.unescape(key)) if value is None else html.unescape(value)
    for script, data in {id(h[0]): (h[0], h[1]) for kind, key, h in segs if kind == 'json'}.values():
        script.string = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
    return soup, [], []


WORD = {'en': ('Language', 'Languages'), 'fr': ('Langue', 'Langues'), 'es': ('Idioma', 'Idiomas'), 'de': ('Sprache', 'Sprachen'),
        'pt': ('Idioma', 'Idiomas'), 'it': ('Lingua', 'Lingue'), 'ja': ('言語', '言語')}


def switcher(current, alternates):
    """Header language menu. alternates: lang code (or 'en') -> path."""
    names = {'en': ('English', 'EN', 'en')} | {c: (d['name'], d['label'], d['html']) for c, d in LANGS.items()}
    label = names[current][1]
    links = ''.join(f'<a href="{html.escape(path)}" hreflang="{"en" if code == "en" else LANGS[code]["hreflang"]}" lang="{names[code][2]}"'
                    + (' aria-current="true"' if code == current else '') + f'>{html.escape(names[code][0])}</a>'
                    for code, path in alternates.items())
    globe = '<svg class="ui-icon" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4" ry="9"/><path d="M3 12h18"/></svg>'
    word, words = WORD[current]
    return (f'<details class="lang-switch" translate="no"><summary aria-label="{word}: {html.escape(names[current][0])}">{globe}<span>{label}</span></summary>'
            f'<nav class="lang-menu" aria-label="{words}">{links}</nav></details>')


def footer_langs(current, alternates):
    names = {'en': ('English', 'en')} | {c: (d['name'], d['html']) for c, d in LANGS.items()}
    return f'<nav class="footer-langs" translate="no" aria-label="{WORD[current][1]}">' + ''.join(
        f'<a href="{html.escape(path)}" hreflang="{"en" if code == "en" else LANGS[code]["hreflang"]}" lang="{names[code][1]}"' + (' aria-current="true"' if code == current else '') + f'>{html.escape(names[code][0])}</a>'
        for code, path in alternates.items()) + '</nav>'


def live_from_manifest(manifest):
    """Which localized pages were published, from the page manifest of the last build."""
    return {path: {lang: target for lang, target in local.items() if target in manifest} for path, local in PAGES.items()}


def llms_section(live):
    """Where AI readers find the other language versions."""
    homes = [(LANGS[c]['name'], live['/'][c]) for c in LANGS if c in live.get('/', {})]
    if not homes:
        return ''
    return ('\n## Other languages\n\nThe main pages (home, features, plans, FAQ, feature pages and selling guides) also exist in French, Spanish, German, Brazilian Portuguese, Italian and Japanese. The English pages are the reference.\n\n'
            + ''.join(f'- [{name}]({BASE}{path})\n' for name, path in homes))


def home_alternates(live):
    return {'en': '/'} | {c: live['/'][c] for c in LANGS if c in live.get('/', {})}


def fill(text, current='en', alternates=None, live=None):
    """Replace the language placeholders of header() and footer() markup."""
    alternates = alternates or home_alternates(live or {})
    return text.replace(PLACEHOLDER_SWITCH, switcher(current, alternates)).replace(PLACEHOLDER_LANGS, footer_langs(current, alternates))


def head_links(soup, lang, path, alternates):
    head = soup.head
    for link in head.find_all('link', rel='alternate'):
        if link.get('hreflang'):
            link.decompose()
    for code, target in alternates.items():
        tag = soup.new_tag('link', rel='alternate', hreflang='en' if code == 'en' else LANGS[code]['hreflang'], href=BASE + target)
        head.append(tag)
    head.append(soup.new_tag('link', rel='alternate', hreflang='x-default', href=BASE + alternates['en']))
    if lang != 'en':
        canonical = head.find('link', rel='canonical')
        if canonical:
            canonical['href'] = BASE + path
        og = head.find('meta', property='og:url')
        if og:
            og['content'] = BASE + path
        md = head.find('link', type='text/markdown')
        if md:
            md['href'] = BASE + path + '.md'
        locale = head.find('meta', property='og:locale') or soup.new_tag('meta', property='og:locale')
        locale['content'] = LANGS[lang]['og']
        head.append(locale)
        soup.html['lang'] = LANGS[lang]['html']


def markdown_of(soup, g, title, url, description):
    main = soup.select_one('main#content')
    if main is None:
        body = BeautifulSoup(str(soup.body), 'html.parser')
        for node in body.select('header, footer, script, .site-skip, nav, [data-original-island]'):
            node.decompose()
        content = body.body.decode_contents() if body.body else str(body)
    else:
        content = main.decode_contents()
    return f'# {title}\n\nSource: {url}\n\n{description}\n\n{g["to_markdown"](content)}\n'


def dist_file(dist, path):
    return dist / ('index.html' if path == '/' else path.strip('/') + '/index.html')


def build(g):
    """Render the localized pages, then add hreflang links and language menus to every built page."""
    dist = g['DIST']
    memories = {lang: Memory(lang) for lang in LANGS}
    sources = {path: dist_file(dist, path).read_text() for path in PAGES if dist_file(dist, path).exists()}
    # A page is live in a language when all its segments are translated.
    live, results, report = {}, {}, {}
    for lang, memory in memories.items():
        for path, source in sources.items():
            soup, missing, broken = translate_page(source, lang, memory)
            report[(lang, path)] = (len(missing), broken)
            if soup is not None:
                live.setdefault(path, {})[lang] = PAGES[path][lang]
                results[(lang, path)] = soup
    for (lang, path), soup in results.items():
        target = live[path][lang]
        alternates = {'en': path} | {c: live[path][c] for c in LANGS if c in live[path]}
        localize_links(soup, lang, live)
        for script in soup.find_all('script', type='application/ld+json'):
            data = json.loads(script.string)
            localize_ld(data, lang, live)
            for obj in (data if isinstance(data, list) else [data]):
                if isinstance(obj, dict) and obj.get('@type') in ('WebPage', 'FAQPage', 'AboutPage', 'CollectionPage', 'WebSite', 'ItemList'):
                    obj['inLanguage'] = LANGS[lang]['html']
            script.string = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
        for el in soup.select('[data-qa]'):
            el['data-qa'] = el.get_text(' ', strip=True).lower()
        head_links(soup, lang, target, alternates)
        title = soup.title.string if soup.title else ''
        meta = soup.head.find('meta', attrs={'name': 'description'})
        description = meta['content'] if meta else ''
        out = fill(str(soup), lang, alternates)
        file = dist_file(dist, target)
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(out if out.startswith('<!') else '<!doctype html>' + out)
        (dist / (target.strip('/') + '.md')).write_text(markdown_of(soup, g, title, BASE + target, description))
        english = g['PAGES'].get(path, {})
        g['PAGES'][target] = {'title': title, 'description': description} | ({'lastmod': english['lastmod']} if english.get('lastmod') else {})
    # English pages: hreflang links when translated, and the language menus everywhere.
    home = home_alternates(live)
    for file in dist.rglob('*.html'):
        text = file.read_text()
        if PLACEHOLDER_SWITCH not in text and PLACEHOLDER_LANGS not in text:
            continue
        rel = '/' + str(file.relative_to(dist)).removesuffix('index.html').rstrip('/')
        rel = '/' if rel in ('', '/') else rel
        if rel in live:
            soup = BeautifulSoup(text, 'html.parser')
            alternates = {'en': rel} | {c: live[rel][c] for c in LANGS if c in live[rel]}
            head_links(soup, 'en', rel, alternates)
            text = str(soup)
            text = text if text.startswith('<!') else '<!doctype html>' + text
        else:
            alternates = home
        file.write_text(fill(text, 'en', alternates))
    g['I18N_LIVE'] = live
    published = sum(len(v) for v in live.values())
    print(f'Localized {published} pages in {len(LANGS)} languages')
    for lang in LANGS:
        waiting = [(path, n, b) for (code, path), (n, b) in report.items() if code == lang and (n or b)]
        if waiting and len(waiting) < len(sources):
            print(f'  {lang}: {len(sources) - len(waiting)} live; waiting: ' + ', '.join(f'{p} ({n} missing' + (f', {len(b)} broken' if b else '') + ')' for p, n, b in waiting[:8]))
        for path, n, broken in waiting:
            for key, problem in broken[:3]:
                print(f'    {lang} {path}: {problem}: {key[:80]}')
    return live, report


def todo(dist=ROOT / 'dist'):
    """Write each language's untranslated segments, grouped by page (shared segments in _common)."""
    pages = {}
    for path in PAGES:
        source = dist_file(dist, path)
        if not source.exists():
            continue
        soup = BeautifulSoup(source.read_text(), 'html.parser')
        seen, items = set(), []
        for kind, key, handle in segments_of(soup):
            if key in seen:
                continue
            seen.add(key)
            tag = handle[0].name if kind == 'html' else (handle[0].name + '@' + handle[1]) if kind == 'attr' else kind
            items.append({'kind': kind, 'tag': tag, 'en': key})
        visible = {norm(html.unescape(TOKEN.sub('', i['en']))) for i in items if i['kind'] != 'json'}
        pages[path] = [i for i in items if i['kind'] != 'json' or norm(html.unescape(i['en'])) not in visible]
    counts = {}
    for items in pages.values():
        for item in {i['en'] for i in items}:
            counts[item] = counts.get(item, 0) + 1
    out = I18N / '_todo'
    for lang in LANGS:
        memory = Memory(lang)
        folder = out / lang
        if folder.exists():
            for f in folder.glob('*.json'):
                f.unlink()
        folder.mkdir(parents=True, exist_ok=True)
        common, total = {}, 0
        for path, items in pages.items():
            rest = []
            for item in items:
                if memory.get(item['en']) is not None or (item['kind'] == 'json' and memory.plain(html.unescape(item['en']))):
                    continue
                if counts[item['en']] > 1:
                    common.setdefault(item['en'], item)
                else:
                    rest.append(item)
            if rest:
                (folder / f'{page_key(path)}.json').write_text(json.dumps({'page': path, 'url': BASE + PAGES[path][lang], 'segments': rest}, ensure_ascii=False, indent=1))
                total += len(rest)
        if common:
            (folder / '_common.json').write_text(json.dumps({'page': 'shared by several pages', 'segments': list(common.values())}, ensure_ascii=False, indent=1))
            total += len(common)
        print(lang, total, 'segments to translate')


DIGITS = re.compile(r'\d+')


def check(lang):
    """Problems in one language's translations: placeholders, numbers, {n}, empty values, SEO lengths."""
    problems = []
    folder = I18N / lang
    todo_items = {}
    for f in (I18N / '_todo' / lang).glob('*.json') if (I18N / '_todo' / lang).exists() else []:
        for item in json.loads(f.read_text())['segments']:
            todo_items[item['en']] = item
    for f in sorted(folder.glob('*.json')):
        try:
            data = json.loads(f.read_text())
        except json.JSONDecodeError as error:
            problems.append(f'{f.name}: invalid JSON ({error})')
            continue
        for k, v in data.items():
            key = norm(k)
            if not isinstance(v, str) or not v.strip():
                problems.append(f'{f.name}: empty translation for {k[:70]!r}')
                continue
            problem = token_problem(key, v) if TOKEN.search(key) or TOKEN.search(v) else None
            if problem:
                problems.append(f'{f.name}: {problem} in {k[:70]!r}')
            src = ''.join(DIGITS.findall(TOKEN.sub('', html.unescape(key))))
            target = TOKEN.sub('', html.unescape(v))
            if lang == 'ja':
                target = re.sub(r'(?<!\d)(?:[1-9]|1[0-2])月', '月', target)  # Japanese writes the month as a number
            dst = ''.join(DIGITS.findall(target))
            if sorted(src) != sorted(dst):
                problems.append(f'{f.name}: numbers differ ({src} vs {dst}) in {k[:70]!r}')
            if sorted(re.findall(r'\{[^{}]*\}', html.unescape(key))) != sorted(re.findall(r'\{[^{}]*\}', html.unescape(v))):
                problems.append(f'{f.name}: {{variables}} differ in {k[:70]!r}')
            if '{n}' in key and '{n}' not in v:
                problems.append(f'{f.name}: missing {{n}} in {k[:70]!r}')
            item = todo_items.get(key)
            title_max, desc_range = (45, (50, 130)) if lang == 'ja' else (70, (110, 170))
            if item and item['kind'] == 'seo-title' and len(html.unescape(v)) > title_max:
                problems.append(f'{f.name}: title longer than {title_max} characters: {v!r}')
            if item and item['kind'] == 'seo-description' and not desc_range[0] <= len(html.unescape(v)) <= desc_range[1]:
                problems.append(f'{f.name}: description of {len(html.unescape(v))} characters (aim for {desc_range[0]}-{desc_range[1]}): {v[:60]!r}')
    missing = 0
    memory = Memory(lang)
    for key, item in todo_items.items():
        if memory.get(key) is None and not (item['kind'] == 'json' and memory.plain(html.unescape(key))):
            missing += 1
    for p in problems:
        print(p)
    print(f'{lang}: {len(problems)} problems, {missing} of {len(todo_items)} listed segments still untranslated')
    return problems, missing


if __name__ == '__main__':
    if sys.argv[1:] == ['todo']:
        todo()
    elif sys.argv[1:2] == ['check']:
        for code in sys.argv[2:] or LANGS:
            check(code)
    else:
        print(__doc__)
