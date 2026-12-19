"""'Can I do this on Shopify?' — a hub of short, quotable answers (one page per question).

Each answer opens with a self-contained short answer (the sentence search engines and AI assistants quote),
then how to do it with BIG, what Shopify does on its own, the limits worth knowing and follow-up questions.
Content lives in content/answers/*.json; see the field list in validate_v2.py.
"""
import json, html, re

e = lambda x: html.escape(str(x), quote=True)
HUB = '/shopify-questions'
UPDATED = '2026-12-18'
CATEGORIES = [
    ('Digital product basics', 'basics', 'box'),
    ('What you can sell', 'what-you-can-sell', 'files'),
    ('Courses & memberships', 'courses', 'cap'),
    ('Video, audio & streaming', 'streaming', 'headphones'),
    ('Custom & personalised products', 'custom', 'upload'),
    ('Licence keys & software', 'licence-keys', 'key'),
    ('Protection & access', 'protection', 'shield'),
    ('Delivery & emails', 'delivery', 'email'),
    ('Marketing & growth', 'marketing', 'chart'),
    ('Automation, AI & migration', 'automation', 'code'),
]
VERDICTS = {'yes': ('Yes', 'check'), 'yes-with-app': ('Yes, with an app', 'check'), 'partly': ('Partly', 'help'), 'no': ('No', 'x'), 'how': ('Here’s how', 'spark')}
# Editorial order inside each topic: the broadest, most searched question first.
ORDER = ['can-you-sell-digital-products-on-shopify', 'does-shopify-deliver-digital-downloads-automatically', 'can-you-sell-digital-products-on-shopify-for-free', 'can-you-sell-digital-and-physical-products-together-on-shopify', 'how-to-sell-digital-products-on-shopify-without-shipping', 'can-you-sell-digital-product-variants-on-shopify', 'can-you-sell-digital-products-in-multiple-languages-on-shopify', 'can-you-sell-large-files-on-shopify', 'can-you-sell-pdfs-on-shopify', 'can-you-sell-ebooks-on-shopify', 'can-you-sell-printables-on-shopify', 'can-you-sell-canva-templates-on-shopify', 'can-you-sell-notion-templates-on-shopify', 'can-you-sell-lightroom-presets-on-shopify', 'can-you-sell-procreate-brushes-on-shopify', 'can-you-sell-fonts-on-shopify', 'can-you-sell-stock-photos-on-shopify', 'can-you-sell-3d-printing-files-on-shopify', 'can-you-sell-sewing-patterns-on-shopify', 'can-you-sell-sheet-music-on-shopify', 'can-you-sell-music-on-shopify', 'can-you-sell-audiobooks-on-shopify', 'can-you-sell-online-courses-on-shopify', 'does-shopify-have-an-lms', 'can-you-drip-course-content-on-shopify', 'can-you-sell-memberships-on-shopify', 'can-you-offer-a-free-course-on-shopify', 'can-you-add-quizzes-to-a-shopify-course', 'can-you-give-course-certificates-on-shopify', 'can-you-sell-webinar-replays-on-shopify', 'can-you-sell-videos-on-shopify', 'can-you-stream-videos-on-shopify-without-downloads', 'can-customers-read-pdfs-online-on-shopify', 'can-customers-upload-files-on-shopify', 'can-customers-send-a-file-after-checkout-on-shopify', 'can-you-sell-made-to-order-digital-products-on-shopify', 'can-you-sell-personalised-pdfs-on-shopify', 'can-you-take-preorders-for-digital-products-on-shopify', 'can-you-sell-software-on-shopify', 'can-you-sell-game-keys-on-shopify', 'can-shopify-deliver-license-keys-automatically', 'can-you-hide-license-keys-from-shopify-emails', 'can-you-generate-license-keys-on-shopify', 'can-you-watermark-pdfs-on-shopify', 'can-you-limit-downloads-on-shopify', 'can-you-stop-people-sharing-digital-downloads-on-shopify', 'can-you-block-ip-addresses-on-shopify-downloads', 'can-download-links-expire-on-shopify', 'how-do-customers-get-digital-downloads-on-shopify', 'can-you-add-a-download-button-to-the-shopify-thank-you-page', 'can-you-customise-the-digital-download-email-on-shopify', 'can-you-send-download-emails-from-your-own-domain-on-shopify', 'can-customers-re-download-purchases-on-shopify', 'can-you-update-a-digital-file-after-purchase-on-shopify', 'can-you-give-a-free-download-for-an-email-on-shopify', 'can-you-bundle-digital-products-on-shopify', 'can-you-use-discount-codes-on-digital-products-on-shopify', 'is-there-a-shopify-digital-downloads-api', 'can-you-connect-shopify-digital-downloads-to-zapier', 'can-you-import-past-digital-orders-on-shopify', 'can-you-switch-digital-download-apps-on-shopify', 'is-there-an-ai-assistant-for-shopify-digital-products']
KEYS = {'slug', 'category', 'question', 'title', 'description', 'verdict', 'short_answer', 'steps', 'native', 'good_to_know', 'example', 'faqs', 'feature', 'guide', 'related'}


def load(g):
    folder = g['CONTENT'] / 'answers'
    answers = [json.loads(f.read_text()) for f in sorted(folder.glob('*.json'))] if folder.exists() else []
    order = {name: n for n, (name, _, _) in enumerate(CATEGORIES)}
    for a in answers:
        assert set(a) == KEYS, (a.get('slug'), set(a) ^ KEYS)
        assert a['category'] in order and a['verdict'] in VERDICTS, a['slug']
    rank = {slug: n for n, slug in enumerate(ORDER)}
    return sorted(answers, key=lambda a: (order[a['category']], rank.get(a['slug'], len(ORDER)), a['question']))


def path_of(a):
    return f"{HUB}/{a['slug']}"


def verdict(a, icon):
    label, ico = VERDICTS[a['verdict']]
    return f'<span class="qa-verdict v-{a["verdict"]}">{icon(ico)}{label}</span>'


def links_for(g, path, limit=10):
    """Answers that point to a given page, most relevant first (shared words between the question and the page)."""
    words = lambda text: set(re.findall(r'[a-z0-9]+', text.lower())) - {'can', 'you', 'on', 'shopify', 'the', 'a', 'to', 'of', 'for', 'sell', 'do', 'does', 'your', 'how', 'is', 'there', 'an', 'in', 'from'}
    page = words(path)
    found = [a for a in load(g) if a['feature'] == path]
    found = sorted(found, key=lambda a: -len(words(a['slug']) & page))[:limit]
    if not found:
        return ''
    items = ''.join(f'<li><a href="{path_of(a)}">{e(a["question"])}</a><span>{VERDICTS[a["verdict"]][0]}</span></li>' for a in found)
    return f'<div class="qa-links"><span class="site-kicker">Questions merchants ask</span><ul>{items}</ul><a class="text-link" href="{HUB}">All Shopify questions {g["icon"]("arrow")}</a></div>'


def build(g):
    answers = load(g)
    if not answers:
        return []
    icon = g['icon']; by = {a['slug']: a for a in answers}
    features = {f['path']: f for f in g['features_v5']}
    pages = g['PAGES']
    titles = g['guide_titles']

    def target_card(p):
        if p in features:
            f = features[p]
            return icon(f['icon']), f['short'], f['card']
        if p == '/#plans':
            return icon('card'), 'Plans & pricing', 'A free plan, then storage and bandwidth that grow with your catalogue.'
        meta = pages.get(p, {})
        return icon('spark'), meta.get('title', 'BIG Digital Downloads').split(' | ')[0], meta.get('description', '')

    for a in answers:
        p = path_of(a); cat_slug = next(s for n, s, _ in CATEGORIES if n == a['category'])
        hero = (f'<section class="qa-hero"><div class="site-wrap qa-narrow"><div class="site-breadcrumb"><a href="/">Home</a> / <a href="{HUB}">Shopify questions</a> / <a href="{HUB}#{cat_slug}">{e(a["category"])}</a></div>'
                f'<span class="site-kicker">{e(a["category"])}</span><h1>{e(a["question"])}</h1>'
                f'<div class="qa-answer" id="short-answer">{verdict(a, icon)}<p class="qa-short">{e(a["short_answer"])}</p>'
                f'<div class="qa-meta"><img src="/assets/media/3aed8c41fe6de0b62874.png" width="28" height="28" alt=""><span>Answered by the BIG team · Updated 18 Dec 2026</span></div></div></div></section>')
        steps = ''.join(f'<li>{e(s)}</li>' for s in a['steps'])
        good = ''.join(f'<li>{e(x)}</li>' for x in a['good_to_know'])
        faqs = ''.join(f'<details><summary>{e(q)}</summary><p>{e(x)}</p></details>' for q, x in a['faqs'])
        main = (f'<article class="qa-main site-prose"><h2 id="how-to">How to do it with BIG</h2><ol class="qa-steps">{steps}</ol>'
                f'<h2 id="shopify-on-its-own">What Shopify does on its own</h2><p>{e(a["native"])}</p>'
                f'<h2 id="good-to-know">Good to know</h2><ul class="article-checklist">{good}</ul>'
                f'<aside class="article-tip"><strong>Example</strong><p>{e(a["example"])}</p></aside>'
                f'<h2 id="related-questions">People also ask</h2><div class="article-faq">{faqs}</div></article>')
        ico, name, text = target_card(a['feature'])
        aside = (f'<aside class="qa-aside" data-md="skip"><div class="qa-card qa-do"><span class="feature-icon">{ico}</span><small>Do it with BIG</small><strong>{e(name)}</strong><p>{e(text)}</p>'
                 f'<a class="text-link" href="{a["feature"]}">See how it works {icon("arrow")}</a>{g["button"]("Start free on Shopify", style="orange")}</div>')
        if a['guide'] and a['guide'].startswith('/blog/') and a['guide'][6:] in titles:
            aside += f'<a class="qa-card qa-guide" href="{a["guide"]}">{icon("files")}<span><small>In-depth guide</small><strong>{e(titles[a["guide"][6:]])}</strong></span></a>'
        rel = [by[s] for s in a['related'] if s in by and s != a['slug']]
        if rel:
            aside += '<div class="qa-card"><small>Related questions</small><ul class="qa-mini">' + ''.join(f'<li><a href="{path_of(r)}">{e(r["question"])}</a></li>' for r in rel) + '</ul></div>'
        aside += '</aside>'
        body = hero + f'<section class="site-section qa-body"><div class="site-wrap qa-layout">{main}{aside}</div></section>'
        same = [x for x in answers if x['category'] == a['category'] and x is not a and x['slug'] not in a['related']][:6]
        if same:
            cards = ''.join(f'<a class="qa-tile" href="{path_of(x)}">{verdict(x, icon)}<strong>{e(x["question"])}</strong><span class="read">Read the answer {icon("arrow")}</span></a>' for x in same)
            body += g['section']('More ' + a['category'].lower(), 'Other questions merchants ask.', f'<div data-md="skip"><div class="qa-tiles">{cards}</div><p class="qa-all"><a class="text-link" href="{HUB}">Browse all {len(answers)} Shopify questions {icon("arrow")}</a></p></div>', soft=True)
        body += g['cta']()
        ld = g['schema']({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': a['question'], 'acceptedAnswer': {'@type': 'Answer', 'text': a['short_answer'] + ' How: ' + ' '.join(a['steps'])}}]
            + [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': x}} for q, x in a['faqs']]})
        g['page'](p, a['title'] + ' | BIG', a['description'], body, ld, trail=[('Shopify questions', g['BASE'] + HUB)], updated=UPDATED, image=(f'/assets/editorial/v5/{features[a["feature"]]["art"]}.webp' if a['feature'] in features else '/assets/editorial/v5/new-possibilities.webp'))

    # Hub
    chips = ''.join(f'<a href="#{s}">{icon(i)}{e(n)}</a>' for n, s, i in CATEGORIES if any(a['category'] == n for a in answers))
    groups = ''
    for n, s, i in CATEGORIES:
        items = [a for a in answers if a['category'] == n]
        if not items:
            continue
        cards = ''.join(
            f'<a class="qa-tile" href="{path_of(a)}" data-qa="{e((a["question"] + " " + a["short_answer"]).lower())}">{verdict(a, icon)}<strong>{e(a["question"])}</strong>'
            f'<span class="qa-snippet">{e(re.sub(r"^(Yes, with an app|Yes|Partly|No)[.:]\s*", "", a["short_answer"]))}</span><span class="read">Read the answer {icon("arrow")}</span></a>' for a in items)
        groups += f'<section class="qa-group" id="{s}" data-qa-group><div class="qa-group-head"><span class="feature-icon">{icon(i)}</span><h2>{e(n)}</h2><span>{len(items)} answers</span></div><div class="qa-tiles">{cards}</div></section>'
    hero = (f'<section class="qa-hero qa-hub-hero"><div class="site-wrap"><div class="site-breadcrumb"><a href="/">Home</a> / Shopify questions</div><span class="site-kicker">Shopify questions, answered</span>'
            f'<h1>Can I do this <em>on Shopify?</em></h1><p class="site-lead">Straight answers to {len(answers)} questions merchants ask before selling digital products: what Shopify does on its own, what needs an app, and how BIG Digital Downloads handles it.</p>'
            f'<div class="qa-search"><input type="search" placeholder="Search: courses, licence keys, upload, watermark…" aria-label="Search the questions" data-qa-search><span data-qa-status data-one="{{n}} answer" data-many="{{n}} answers" aria-live="polite">{len(answers)} answers</span></div>'
            f'<nav class="qa-chips" aria-label="Question topics">{chips}</nav></div></section>')
    body = hero + f'<section class="site-section qa-hub"><div class="site-wrap">{groups}<p class="site-empty" data-qa-empty hidden>No matching question yet. Try another word, or ask the team through the app.</p></div></section>'
    body += g['section']('Still wondering?', 'Ask a real person.', f'<div class="selling-next"><a href="/faq">{icon("help")} General questions about BIG {icon("arrow")}</a><a href="/features">{icon("spark")} Every BIG feature {icon("arrow")}</a><a href="{g["DOCS"]}">{icon("files")} The help centre {icon("arrow")}</a></div>', soft=True) + g['cta']()
    ld = g['schema']({'@context': 'https://schema.org', '@type': 'ItemList', 'name': 'Shopify questions, answered', 'numberOfItems': len(answers),
                      'itemListElement': [{'@type': 'ListItem', 'position': n, 'name': a['question'], 'url': g['BASE'] + path_of(a)} for n, a in enumerate(answers, 1)]})
    g['page'](HUB, 'Can I Do This on Shopify? Digital Product Questions | BIG', f'Straight answers to {len(answers)} questions about selling digital products on Shopify: courses, licence keys, uploads, streaming, PDFs, protection and more.', body, ld, kind='CollectionPage', updated=UPDATED)
    return answers


def llms_lines(g):
    """Markdown for llms.txt: every question with its short answer."""
    out = []
    for n, s, _ in CATEGORIES:
        items = [a for a in load(g) if a['category'] == n]
        if items:
            out.append(f'### {n}\n')
            out += [f'- [{a["question"]}]({g["BASE"]}{path_of(a)}): {a["short_answer"]}' for a in items]
            out.append('')
    return '\n'.join(out)
