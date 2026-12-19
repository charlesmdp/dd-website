"""BIG Digital Downloads reviews (/big-digital-downloads-review): real Shopify App Store reviews, quoted word for word.

Content lives in content/reviews.json: the rating and counts as shown on the App Store on the `checked` date,
statistics on the most recent reviews, verbatim quotes (store, country, date and time using the app as displayed
there) and every critical review, summarised, with what is true in the app today. Never add a review that is
not on the App Store, and never edit a quote.
"""
import datetime
import html
import json

PATH = '/big-digital-downloads-review'
e = lambda x: html.escape(str(x), quote=True)


def day(iso):
    d = datetime.date.fromisoformat(iso)
    return f'{d.day} {d.strftime("%b %Y")}'


def stars(n):
    return f'<span class="rv-stars" role="img" aria-label="{n} out of 5 stars">' + ''.join(
        f'<i class="{"on" if k < n else ""}"></i>' for k in range(5)) + '</span>'


def quote(q, source):
    lang = q.get('lang', 'en')
    paras = ''.join(f'<p>{e(p)}</p>' for p in q['text'].split('\n') if p.strip())
    gloss = f'<p class="rv-gloss">In English: {e(q["english"])}</p>' if q.get('english') else ''
    usage = f' · {e(q["usage"])}' if q.get('usage') else ''
    edited = 'Edited ' if q.get('edited') else ''
    return (f'<figure class="rv-card">{stars(q["stars"])}<blockquote translate="no" lang="{lang}">{paras}</blockquote>{gloss}'
            f'<figcaption><strong translate="no">{e(q["store"])}</strong><span>{e(q["country"])}{usage}</span>'
            f'<a href="{e(source)}" rel="noopener">{edited}{day(q["date"])} · Shopify App Store</a></figcaption></figure>')


THEMES = [
    ('support', 'A support team people name', 'support', 'Merchants mention the chat more than anything else, often by name: {named}. On paid plans the live chat is open 24/7; on Free, the help centre is.'),
    ('easy', 'Easy to set up', 'easy', 'Many reviews are written in the first hours: the product is set up, a test order goes through, and the files arrive.'),
    ('reliable', 'It keeps working', None, '{over_year} of the last {count} reviewers had used BIG for more than a year when they wrote.'),
    ('keys', 'Licence keys without the hassle', None, 'Software, game and course sellers use BIG to assign a key per order, from a list they upload or keys BIG generates.'),
    ('switch', 'Switching from another app', None, 'Some reviews come from stores that moved from another delivery app or from Shopify’s own digital attachments.'),
]


def build(g):
    data = json.loads((g['CONTENT'] / 'reviews.json').read_text())
    icon, section, page, schema, button = g['icon'], g['section'], g['page'], g['schema'], g['button']
    src = data['source']
    newest = src + '?sort_by=newest'
    sample = data['sample']
    total = data['count']
    pct = lambda n: round(100 * n / sample['written'])
    checked = day(data['checked'])
    named = ', '.join(sample['named'][:-1]) + ' and ' + sample['named'][-1]
    over_year = dict(sample['usage'])['After more than a year']

    # Hero: the score first, with the illustration.
    bars = ''.join(
        f'<li><span>{n} ★</span><span class="rv-bar"><i style="width:{max(0.6, 100 * c / total):.1f}%"></i></span><span>{c}</span></li>'
        for n, c in data['distribution'])
    body = (f'<section class="site-hero rv-hero"><div class="site-wrap split"><div><div class="site-breadcrumb"><a href="/">Home</a> / Reviews</div>'
            f'<span class="site-kicker">Merchant reviews</span><h1>BIG Digital Downloads reviews: what {total} merchants say</h1>'
            f'<p class="site-lead">Rated {data["rating"]} out of 5 from {total} reviews on the Shopify App Store. Every review on this page is quoted word for word, with the store, the country and the date shown there, and every critical review is included.</p>'
            f'<div class="site-actions">{button("Read every review on Shopify", newest)}{button("Start free", g["APP"], "secondary")}</div></div>'
            f'<div class="rv-hero-art"><img src="/assets/editorial/v5/merchant-reviews.webp" width="1536" height="1024" alt="Five clay stars and speech bubbles" fetchpriority="high">'
            f'<div class="rv-score"><strong>{data["rating"]}</strong>{stars(5)}<span>{total} reviews · counted {checked}</span><ul class="rv-dist" aria-label="Reviews by rating">{bars}</ul></div></div></div></section>')

    # Numbers that matter, from the most recent reviews.
    tiles = [
        (f'{round(100 * sample["five_star"] / sample["count"])}%', f'of the last {sample["count"]} reviews give 5 stars'),
        (f'{pct(sample["support"])}%', 'of the written ones mention the support team'),
        (str(sample['countries']), 'countries the reviewing stores are based in'),
        (str(over_year), 'reviewers had used BIG for more than a year'),
    ]
    body += section('In numbers', 'Twelve months of reviews.', '<div class="rv-tiles">' + ''.join(
        f'<div class="rv-tile"><strong>{e(a)}</strong><span>{e(b)}</span></div>' for a, b in tiles) + '</div>'
        + f'<p class="site-note">The last {sample["count"]} reviews, written between {day(sample["from"])} and {day(sample["to"])}. {sample["written"]} of them have a written comment.</p>',
        description='What the most recent reviews say, counted rather than picked.', id='numbers')

    # The newest written reviews.
    body += section('The latest reviews', 'Straight from the App Store.', '<div class="rv-grid">' + ''.join(quote(q, newest) for q in data['latest']) + '</div>'
                    + f'<p class="rv-more"><a class="text-link" href="{e(newest)}" rel="noopener">See every review, newest first {icon("arrow")}</a></p>',
                    description='The most recent reviews with a comment, as they appear on the Shopify App Store.', soft=True, id='latest')

    # What comes up again and again.
    themes = ''
    for key, title, stat, intro in THEMES:
        lead = intro.format(named=named, over_year=over_year, count=sample['count'])
        if stat:
            lead = f'{pct(sample[stat])}% of the written reviews of the last twelve months. ' + lead
        themes += (f'<div class="rv-theme" id="theme-{key}"><div class="rv-theme-head"><h3>{e(title)}</h3><p>{e(lead)}</p></div>'
                   f'<div class="rv-grid rv-grid-3">' + ''.join(quote(q, src) for q in data['themes'][key]) + '</div></div>')
    body += section('What merchants mention most', 'The same few things, again and again.', themes, id='themes')

    # Reviews written in other languages, with our translation.
    body += section('In their own words', 'Reviews from around the world.', '<div class="rv-grid rv-grid-4">' + ''.join(quote(q, src) for q in data['other_languages']) + '</div>'
                    + '<p class="site-note">Quotes stay in the language they were written in; the English line under each is our translation.</p>', soft=True, id='languages')

    # Every critical review, summarised, with what is true today.
    rows = ''.join(f'<tr><td>{day(c["date"])}<br>{stars(c["stars"])}</td><td>{e(c["country"])}</td><td>{e(c["reported"])}</td><td>{e(c["today"])}</td></tr>' for c in data['critical'])
    low = src + '?ratings%5B%5D=1&ratings%5B%5D=2&ratings%5B%5D=3'
    body += section('Critical reviews', 'What went wrong, and what is true today.',
                    f'<div class="site-table-wrap"><table class="site-table rv-table"><thead><tr><th>Date and rating</th><th>Store based in</th><th>What the merchant reported</th><th>What BIG does today</th></tr></thead><tbody>{rows}</tbody></table></div>'
                    f'<p class="site-note">Every review rated 1, 2 or 3 stars is listed here (there are no 2-star reviews), plus the 4-star reviews that asked for a change. We summarise them in our own words; <a href="{e(low)}" rel="noopener">read them in full on the Shopify App Store</a>, with the replies.</p>',
                    description='Out of {} reviews, {} give 1 star and {} give 3 stars. Here is each one.'.format(total, dict(data['distribution'])[1], dict(data['distribution'])[3]), id='critical')

    # Who writes the reviews.
    top = sample['top_countries']
    peak = top[0][1]
    countries = ''.join(f'<li><span>{e(c)}</span><span class="rv-bar"><i style="width:{100 * n / peak:.1f}%"></i></span><span>{n}</span></li>' for c, n in top)
    usage = ''.join(f'<li><span>{e(label)}</span><span class="rv-bar"><i style="width:{100 * n / sample["count"]:.1f}%"></i></span><span>{n}</span></li>' for label, n in sample['usage'])
    body += section('Who writes them', 'Stores of every size, in {} countries.'.format(sample['countries']),
                    f'<div class="rv-split"><div class="site-card"><h3>Where the stores are</h3><ul class="rv-dist rv-wide">{countries}</ul></div>'
                    f'<div class="site-card"><h3>When they wrote</h3><ul class="rv-dist rv-wide">{usage}</ul><p class="site-note">Time using the app when the review was written, as shown by the App Store.</p></div></div>',
                    description=f'The last {sample["count"]} reviews, by the country of the store and by how long it had used BIG.', soft=True, id='who')

    # Method and FAQ.
    faqs = [
        ('Is BIG Digital Downloads legit?', f'Yes. BIG Digital Downloads is a Shopify app made by Penida SAS, a company based in Paris, France. It is listed on the Shopify App Store with the Built for Shopify badge, which Shopify gives to apps that meet its highest standards for performance, design and integration, and it is rated {data["rating"]} out of 5 from {total} reviews ({checked}).'),
        ('What do merchants like most about BIG?', f'The support team first: {pct(sample["support"])}% of the written reviews of the last twelve months mention it, often by name. Then how easy the app is to set up, and the fact that it keeps working, sometimes for years.'),
        ('What do merchants criticise?', 'The critical reviews mention bandwidth costs that came as a surprise, the wish to try a paid plan first, and a few deliveries that went wrong. Today each plan shows its monthly bandwidth, downloads pause instead of being billed on every plan but Enterprise, Starter has a 7-day free trial and the Free plan has no time limit.'),
        ('Who answers the support chat?', f'People, not a bot: reviews thank {named}. The live chat is open 24/7 on every paid plan; the Free plan comes with the help centre.'),
        ('Are these reviews real?', 'Yes. Every quote is copied word for word from the Shopify App Store, with the store name, country and date shown there, and links back to it. Only the Shopify App Store collects reviews of the app; this page does not add or edit any.'),
    ]
    faq_html = '<div class="site-faq">' + ''.join(f'<details><summary><span>{e(q)}</span></summary><p>{e(a)}</p></details>' for q, a in faqs) + '</div>'
    body += section('Good to know', 'About these reviews.', faq_html
                    + f'<p class="site-note">How this page is made: reviews and counts come from the public Shopify App Store page of BIG Digital Downloads, checked on {checked}. Statistics cover the last {sample["count"]} reviews; themes count the reviews that mention them. Quotes keep their original spelling.</p>', id='questions')
    body += g['cta']()
    ld = schema({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faqs]})
    ld += schema({'@context': 'https://schema.org', '@type': 'SoftwareApplication', 'name': 'BIG Digital Downloads', 'applicationCategory': 'BusinessApplication', 'operatingSystem': 'Shopify',
                  'url': g['BASE'] + '/', 'publisher': {'@type': 'Organization', 'name': 'Penida SAS'},
                  'aggregateRating': {'@type': 'AggregateRating', 'ratingValue': data['rating'], 'reviewCount': total, 'bestRating': '5', 'worstRating': '1'}})
    page(PATH, f'BIG Digital Downloads Review: {total} Merchant Reviews | BIG',
         f'What {total} Shopify merchants say about BIG Digital Downloads, rated {data["rating"]}/5: dated reviews, the praise that comes up most, and every critical review.',
         body, extra=ld, updated=data['checked'], image='/assets/editorial/v5/merchant-reviews.webp')
    return PATH
