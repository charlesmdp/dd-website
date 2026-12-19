"""The complete FAQ (/faq): every question on one page, grouped by theme, searchable, marked up as FAQPage.

Content lives in content/faq-full.json. The homepage keeps its shorter FAQ from product.json.
"""
import json, html

e = lambda x: html.escape(str(x), quote=True)


def build(g):
    src = g['CONTENT'] / 'faq-full.json'
    icon = g['icon']
    if not src.exists():
        g['page']('/faq', 'Shopify Digital Downloads FAQ | BIG', 'Answers about selling digital products on Shopify with BIG.', g['hero']('Help centre', 'Good questions.<br>Straight answers.', 'Everything to know before your first download.', actions=False) + g['section']('Frequently asked questions', 'Let’s clear things up.', g['faq_html']()) + g['cta']())
        return 0
    data = json.loads(src.read_text())
    themes = data['themes']
    count = sum(len(t['items']) for t in themes)
    chips = ''.join(f'<a href="#{e(t["id"])}">{e(t["title"])} <span>{len(t["items"])}</span></a>' for t in themes)
    hero = (f'<section class="qa-hero qa-hub-hero"><div class="site-wrap"><div class="site-breadcrumb"><a href="/">Home</a> / FAQ</div><span class="site-kicker">Help centre</span>'
            f'<h1>Every question,<br><em>answered.</em></h1><p class="site-lead">{count} answers about selling digital products on Shopify with BIG Digital Downloads: plans and limits, delivery, licence keys, courses, streaming, customer uploads, protection and integrations.</p>'
            f'<div class="qa-search"><input type="search" placeholder="Search the FAQ: refund, licence key, course, upload…" aria-label="Search the FAQ" data-qa-search><span data-qa-status data-one="{{n}} answer" data-many="{{n}} answers" aria-live="polite">{count} answers</span></div>'
            f'<nav class="qa-chips faq-chips" aria-label="FAQ topics">{chips}</nav></div></section>')
    groups = ''
    for t in themes:
        items = ''
        for it in t['items']:
            more = f' <a class="text-link" href="{e(it["link"])}">Learn more {icon("arrow")}</a>' if it.get('link') else ''
            items += (f'<details data-qa="{e((it["q"] + " " + it["a"]).lower())}"><summary><span class="faq-symbol">{icon("help")}</span><span>{e(it["q"])}</span>'
                      f'<span class="faq-toggle">{icon("plus")}</span></summary><p><span>{e(it["a"])}</span>{more}</p></details>')
        intro = f'<p class="faq-theme-intro">{e(t["intro"])}</p>' if t.get('intro') else ''
        groups += f'<section class="qa-group faq-group" id="{e(t["id"])}" data-qa-group><h2>{e(t["title"])}</h2>{intro}<div class="site-faq">{items}</div></section>'
    body = hero + f'<section class="site-section qa-hub"><div class="site-wrap faq-full">{groups}<p class="site-empty" data-qa-empty hidden>No matching question yet. Try another word, or ask the team through the app.</p></div></section>'
    body += g['section']('Still curious?', 'Go a little deeper.', f'<div class="selling-next"><a href="/shopify-questions">{icon("help")} Can I do this on Shopify? {icon("arrow")}</a><a href="/ai">{icon("files")} Product facts and plans {icon("arrow")}</a><a href="{g["DOCS"]}">{icon("spark")} The help centre {icon("arrow")}</a></div>', soft=True) + g['cta']()
    ld = g['schema']({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': it['q'], 'acceptedAnswer': {'@type': 'Answer', 'text': it['a']}} for t in themes for it in t['items']]})
    g['page']('/faq', f'Shopify Digital Downloads FAQ: {count} Answers | BIG', f'{count} answers about selling digital products on Shopify with BIG: plans and limits, delivery, licence keys, courses, streaming, uploads, protection and integrations.', body, ld, updated=data.get('updated'))
    return count
