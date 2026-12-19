"""Landing pages for the December 2026 capabilities: courses, quizzes, streaming, uploads, hidden keys…

Each page pairs an illustration with a product mock drawn in HTML/CSS (in the site's own style, not a
copy of the app's interface), a numbered list, a comparison table and an FAQ marked up as FAQPage.
"""
import runpy, html

e = lambda x: html.escape(str(x), quote=True)


def load(g):
    return runpy.run_path(str(g['CONTENT'] / 'features-v5.py'))['FEATURES']


def window(title, body, cls=''):
    return (f'<div class="fx-window {cls}"><div class="fx-window-bar"><i></i><i></i><i></i>'
            f'<span>{title}</span></div><div class="fx-window-body">{body}</div></div>')


def mock(kind, icon):
    check = icon('check')
    if kind == 'course':
        lessons = [('Welcome to the class', '4:12', 'done'), ('Reading winter light', '11:40', 'done'),
                   ('Your first golden-hour shoot', '9:05', 'now'), ('Quiz: light & shadow', '5 questions', ''),
                   ('Module 2 · Editing the shot', 'Opens in 3 days', 'lock')]
        rows = ''.join(f'<li class="fx-lesson {s}"><span class="fx-dot">{check if s=="done" else (icon("lock") if s=="lock" else "")}</span><span>{e(t)}<small>{e(d)}</small></span></li>' for t, d, s in lessons)
        body = (f'<div class="fx-course"><div class="fx-player"><div class="fx-video"><span class="fx-play">{icon("play")}</span>'
                f'<div class="fx-chapters"><i style="width:22%"></i><i style="width:30%"></i><i style="width:18%"></i><b style="left:38%"></b></div>'
                f'<div class="fx-video-meta"><span>Chapter 2 · The blue hour</span><span>1.25×  CC</span></div></div>'
                f'<div class="fx-lesson-title"><small>Module 1 · Lesson 3</small><strong>Your first golden-hour shoot</strong></div></div>'
                f'<aside class="fx-curriculum"><div class="fx-progress"><span class="fx-ring" style="--p:62"><b>62%</b></span><div><strong>Winter Light Masterclass</strong><small>8 of 13 lessons</small></div></div><ol>{rows}</ol></aside></div>')
        return window('Student area', body, 'wide')
    if kind == 'training':
        weeks = [('Week 1', 'Foundations', 'Completed', 'done'), ('Week 2', 'Building the routine', 'In progress · 3/5', 'now'),
                 ('Week 3', 'Going further', 'Unlocks Monday', 'lock'), ('Week 4', 'Final assessment', 'Unlocks in 2 weeks', 'lock')]
        tl = ''.join(f'<li class="{s}"><span class="fx-dot">{check if s=="done" else (icon("lock") if s=="lock" else "")}</span><div><small>{w}</small><strong>{t}</strong><em>{st}</em></div></li>' for w, t, st, s in weeks)
        email = (f'<div class="fx-mail"><div class="fx-mail-head"><span class="fx-avatar">B</span><div><strong>Your next module is ready</strong><small>To: sam@example.com</small></div></div>'
                 f'<p>Hi Sam, week 3 of <b>Calm Leadership</b> is now open.</p><span class="fx-btn">Start module 3 {icon("arrow")}</span></div>')
        body = (f'<div class="fx-training"><ol class="fx-timeline">{tl}</ol><div class="fx-side">{email}'
                f'<div class="fx-tagcard">{icon("key")}<div><small>Access</small><strong>Customer tag <code>club-member</code></strong><em>+ 24 students enrolled by CSV</em></div></div></div></div>')
        return window('Programme · Calm Leadership', body, 'wide')
    if kind == 'quiz':
        opts = [('A shutter speed of 1/1000 s', ''), ('A wider aperture such as f/1.8', 'right'), ('A lower ISO', 'wrong'), ('A smaller sensor', '')]
        o = ''.join(f'<li class="{c}"><span>{chr(65+i)}</span>{e(t)}{check if c=="right" else ""}</li>' for i, (t, c) in enumerate(opts))
        body = (f'<div class="fx-quiz"><div class="fx-quiz-top"><small>Question 3 of 5</small><span class="fx-pill lilac">{icon("spark")} Drafted from the lesson</span></div>'
                f'<h4>Which setting gives you a softer, blurred background?</h4><ol class="fx-options">{o}</ol>'
                f'<div class="fx-quiz-foot"><div class="fx-score"><b>80%</b><span>Passed · 4 of 5 correct</span></div><span class="fx-btn">Next lesson {icon("arrow")}</span></div></div>')
        return window('Quiz · Light & aperture', body)
    if kind == 'certificate':
        body = (f'<div class="fx-cert"><div class="fx-cert-paper"><span class="fx-seal">{icon("award")}</span><small>Certificate of completion</small>'
                f'<strong class="fx-cert-name">Alex Martin</strong><p>has completed</p><b>Winter Light Masterclass</b><div class="fx-cert-foot"><span>18 December 2026</span><span>13 lessons · 4 quizzes</span></div></div>'
                f'<div class="fx-cert-actions"><span class="fx-btn">{icon("download")} Download PDF</span><span class="fx-btn ghost">{icon("globe")} Share public page</span></div></div>')
        return window('Certificate', body)
    if kind == 'stream':
        tracks = [('01', 'Morning Field', '3:42', 'on'), ('02', 'Copper Light', '4:05', ''), ('03', 'Night Train', '2:58', '')]
        t = ''.join(f'<li class="{c}"><span>{n}</span><strong>{e(a)}</strong>{"<i class=fx-eq><b></b><b></b><b></b></i>" if c else ""}<small>{d}</small></li>' for n, a, d, c in tracks)
        email = (f'<div class="fx-mail"><div class="fx-mail-head"><span class="fx-avatar">N</span><div><strong>Your order is ready</strong><small>Northern Sound Studio</small></div></div>'
                 f'<div class="fx-stream-row"><span>{icon("play")} Lesson.mp4</span><span class="fx-btn">Watch online</span></div>'
                 f'<div class="fx-stream-row"><span>{icon("headphones")} Album · 12 tracks</span><span class="fx-btn">Listen online</span></div>'
                 f'<div class="fx-stream-row"><span>{icon("files")} Notes.pdf</span><span class="fx-btn">Read online</span></div></div>')
        player = (f'<div class="fx-audio"><div class="fx-cover"></div><div class="fx-audio-main"><small>Now playing</small><strong>Morning Field</strong>'
                  f'<div class="fx-wave">{"".join(f"<i style=height:{h}%></i>" for h in [30,55,80,45,70,95,60,40,75,50,85,35,65,45,25,55,70,40])}</div></div></div><ol class="fx-tracks">{t}</ol>'
                  f'<div class="fx-switch"><span class="on">Streaming + download</span><span>Streaming only</span></div>')
        return f'<div class="fx-pair">{window("Delivery email", email)}{window("Player page", player)}</div>'
    if kind == 'upload':
        body = (f'<div class="fx-product"><div class="fx-product-img"><span></span></div><div class="fx-product-info"><small>Custom artwork</small><strong>Watercolour pet portrait</strong><b class="fx-price">$49.00</b>'
                f'<label class="fx-label">Upload your photo</label><div class="fx-drop"><div class="fx-crop"><i></i><i></i><i></i><i></i></div><div><strong>milo-garden.jpg</strong><small>2.4 MB · cropped 4:5 {check}</small></div></div>'
                f'<label class="fx-check"><span></span>I’ll send my file later</label><div class="fx-note">Note: please keep his red collar!</div><span class="fx-btn full">Add to cart</span></div></div>')
        inbox = (f'<div class="fx-inbox"><small>Received files</small><div class="fx-inbox-row"><span class="fx-thumb"></span><div><strong>milo-garden.jpg</strong><em>Order #1042 · Jamie R.</em></div><span class="fx-pill green">Approve</span><span class="fx-pill">Ask again</span></div></div>')
        return window('Product page', body + inbox, 'wide')
    if kind == 'keys':
        tiles = ''.join('<i></i>' for _ in range(4))
        body = (f'<div class="fx-keys"><div class="fx-mail small"><div class="fx-mail-head"><span class="fx-avatar">P</span><div><strong>Your game key is ready</strong><small>Pixel Harbor Games</small></div></div>'
                f'<p>For security, your key is not shown in this email.</p><span class="fx-btn">Reveal my key {icon("arrow")}</span></div>'
                f'<div class="fx-reveal" data-reveal><small>Starfall Odyssey · PC</small><strong>Your licence key</strong>'
                f'<div class="fx-code"><span class="fx-code-hidden">{tiles}{tiles}{tiles}</span><code class="fx-code-shown">7KQX-M2PL-9TRW-4ZDA</code></div>'
                f'<button type="button" class="fx-btn" data-reveal-button data-show="Show my key" data-hide="Hide my key">{icon("eye")} <span>Show my key</span></button>'
                f'<em class="fx-viewed">First viewed: 18 Dec 2026, 14:02</em></div></div>')
        return window('Secure key page', body, 'wide')
    if kind == 'lead':
        form = (f'<div class="fx-lead"><div class="fx-lead-cover"><span>2027</span><small>Planner</small></div><div><span class="fx-pill lilac">Free download</span><strong>Get the 2027 printable planner</strong>'
                f'<p>12 monthly pages, ready to print. Sent straight to your inbox.</p><div class="fx-input">you@example.com</div><label class="fx-check on"><span>{check}</span>Send me tips and new releases</label><span class="fx-btn full">Send me the planner</span></div></div>')
        rows = ''.join(f'<li><span>{a}</span><em>{b}</em></li>' for a, b in [('lea@example.com', 'Today, 09:14'), ('omar@example.com', 'Today, 08:51'), ('ines@example.com', 'Yesterday')])
        subs = f'<div class="fx-subs"><div><small>Sign-ups</small><span class="fx-pill">{icon("download")} Export CSV</span></div><ul>{rows}</ul></div>'
        return f'<div class="fx-pair">{window("Your store", form)}{window("Free planner · sign-ups", subs)}</div>'
    if kind == 'ai':
        body = (f'<div class="fx-chat"><div class="fx-msg me">Put my latest file on sale for $12</div>'
                f'<div class="fx-msg bot"><span class="fx-alfred">{icon("bot")}</span><div><p>Here is the product I will create on Shopify. Nothing changes until you confirm.</p>'
                f'<div class="fx-card"><small>New digital product</small><strong>Watercolour Brush Pack</strong><ul><li><span>Price</span><b>$12.00</b></li><li><span>Files</span><b>brushes.zip · 84 MB</b></li><li><span>Emails sent</span><b>None</b></li></ul>'
                f'<div class="fx-card-actions"><span class="fx-btn">Confirm</span><span class="fx-btn ghost">Cancel</span></div></div></div></div>'
                f'<div class="fx-suggest"><span>What did I sell this week?</span><span>Draft a course about…</span><span>Which keys did #1042 get?</span></div></div>')
        return window('Alfred · your personal assistant', body)
    if kind == 'watermark':
        page = (f'<div class="fx-pdf"><div class="fx-pdf-page"><div class="fx-marks">{"".join("<i>LUMEN</i>" for _ in range(9))}</div><b></b><p></p><p></p><p class="short"></p><p></p><p></p><p class="short"></p>'
                f'<em class="fx-stamp">Licensed to jamie@example.com · Order #1042</em></div>'
                f'<div class="fx-settings"><small>Logo watermark</small><div class="fx-seg"><span>Corner</span><span>Centre</span><span class="on">Tiled</span></div>'
                f'<label>Opacity <i style="--v:22%"></i></label><label>Size <i style="--v:48%"></i></label><label>Angle <i style="--v:62%"></i></label>'
                f'<label class="fx-check on"><span>{check}</span>Also on JPG &amp; PNG</label>'
                f'<label class="fx-check on"><span>{check}</span>Invisibly mark delivered PDFs</label>'
                f'<div class="fx-ip"><small>Trace a leaked file</small><div><code>guide-copy.pdf</code><span class="fx-pill green">Match found</span></div><div><em>Order #1042 · jamie@example.com</em></div></div>'
                f'<div class="fx-ip"><small>Most active addresses</small><div><code>203.0.113.24</code><em>41 downloads</em><span class="fx-pill red">Blocked</span></div><div><code>198.51.100.7</code><em>6 downloads</em><span class="fx-pill">Block</span></div></div></div></div>')
        return window('Stamping & tracing', page, 'wide')
    return ''


def build(g):
    features = load(g); icon = g['icon']; review = g['product']['reviews']; by_path = {f['path']: f for f in features}
    for f in features:
        chips = ''.join(f'<li>{icon("check")}{e(c)}</li>' for c in f['chips'])
        hero = (f'<section class="selling-hero fx-hero"><div class="site-wrap"><div class="site-breadcrumb"><a href="/">Home</a> / <a href="/features">Features</a> / {e(f["short"])}</div>'
                f'<div class="selling-hero-grid"><div><span class="fx-new">New in BIG</span><span class="site-kicker">{e(f["kicker"])}</span><h1>{f["h1"]}</h1><p class="site-lead">{e(f["lead"])}</p>'
                f'<ul class="fx-chips">{chips}</ul><div class="site-actions">{g["button"]("Start free on Shopify")}{g["button"]("See it in action", "#demo", "secondary")}</div>'
                f'<a class="selling-rating" href="{review["url"]}"><span>★★★★★</span> {review["rating"]}/5 from {review["count"]} Shopify reviews</a></div>'
                f'<img src="/assets/editorial/v5/{f["art"]}.webp" width="1536" height="1024" alt="Illustration: {e(f["short"].lower())} with BIG Digital Downloads" fetchpriority="high"></div></div></section>')
        steps = ''.join(f'<li><span>0{i+1}</span><p>{e(s)}</p></li>' for i, s in enumerate(f['steps']))
        demo = (f'<div class="fx-demo"><div class="fx-stage" data-md="skip">{mock(f["mock"], icon)}</div><div><span class="site-kicker">How it works</span><ol class="delivery-steps">{steps}</ol>'
                f'<p class="site-note">Illustrative preview. Names, files and figures are examples.</p></div></div>')
        body = hero + g['section']('See it in action', e(f['short']) + ', step by step.', demo, id='demo')
        items = ''.join(f'<li><span class="fx-num">{i+1:02d}</span><div><h3>{e(h)}</h3><p>{e(p)}</p></div></li>' for i, (h, p) in enumerate(f['list']))
        body += g['section']('Everything included', e(f['list_title']) + '.', f'<ol class="fx-list">{items}</ol>', soft=True, id='features-list')
        uses = ''.join(f'<article class="site-card"><span class="feature-icon">{icon(i)}</span><h3>{e(h)}</h3><p class="site-muted">{e(p)}</p></article>' for i, h, p in f['uses'])
        body += g['section']('Made for', 'Who it’s for.', f'<div class="site-grid">{uses}</div>')
        ctitle, cols, rows = f['compare']
        table = (f'<div class="site-table-wrap fx-compare"><table><thead><tr><th scope="col"></th>' + ''.join(f'<th scope="col">{e(c)}</th>' for c in cols) + '</tr></thead><tbody>'
                 + ''.join('<tr><th scope="row">' + e(r[0]) + '</th>' + ''.join(f'<td>{e(x)}</td>' for x in r[1:]) + '</tr>' for r in rows) + '</tbody></table></div>')
        if len(rows[0]) == 2:  # two-column table: label + explanation
            table = (f'<div class="site-table-wrap fx-compare"><table><thead><tr>' + ''.join(f'<th scope="col">{e(c)}</th>' for c in cols) + '</tr></thead><tbody>'
                     + ''.join(f'<tr><th scope="row">{e(a)}</th><td>{e(b)}</td></tr>' for a, b in rows) + '</tbody></table></div>')
        body += g['section']('Side by side', e(ctitle), table, soft=True)
        body += g['section']('Good questions', 'Questions about ' + e(f['short'].lower()) + '.', g['faq_html'](f['faqs']), id='questions')
        related = ''.join(f'<a class="fx-related" href="{r}"><span class="feature-icon">{icon(by_path[r]["icon"])}</span><strong>{e(by_path[r]["short"])}</strong><small>{e(by_path[r]["card"])}</small><span class="read">Explore {icon("arrow")}</span></a>' for r in f['related'])
        guides = ''.join(f'<a href="/blog/{s}">{icon("files")} {e(g["guide_titles"].get(s, s))} {icon("arrow")}</a>' for s in f['guides'] if s in g['guide_titles'])
        body += g['section']('Keep exploring', 'More new ways to sell.', f'<div class="fx-related-grid">{related}</div>' + (f'<div class="selling-next fx-guides">{guides}</div>' if guides else '') + g['answer_links'](f['path']))
        body += g['cta']()
        faq_ld = g['schema']({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in f['faqs']]})
        app_ld = g['schema']({'@context': 'https://schema.org', '@type': 'SoftwareApplication', 'name': 'BIG Digital Downloads', 'applicationCategory': 'BusinessApplication', 'operatingSystem': 'Shopify', 'url': g['BASE'] + f['path'], 'featureList': [h for h, _ in f['list']], 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD', 'url': g['APP']}})
        g['page'](f['path'], f['title'], f['description'], body, faq_ld + app_ld, trail=[('Features', g['BASE'] + '/features')], updated='2026-12-18', image=f'/assets/editorial/v5/{f["art"]}.webp')
    return features


def showcase(g):
    """Homepage section: every new capability, in the bento layout of the site."""
    icon = g['icon']; features = load(g); by = {f['path']: f for f in features}
    big = by['/shopify-course-app']
    lead = (f'<div class="nf-tile nf-lead"><div class="nf-copy"><span class="fx-new">New</span><span class="feature-icon">{icon(big["icon"])}</span>'
            f'<h3><a href="{big["path"]}">Sell online courses.<br><em>Right inside Shopify.</em></a></h3><p>{e(big["card"])} Video lessons, drip modules, progress and a student area in your colours.</p>'
            f'<ul class="nf-points"><li>{icon("check")}Video with chapters</li><li>{icon("check")}Drip modules</li><li>{icon("check")}Memberships by customer tag</li></ul>'
            f'<div class="nf-links"><a class="read" href="{big["path"]}">Explore the course app {icon("arrow")}</a><a href="/sell-training-programs-on-shopify">Training programmes</a><a href="/online-course-certificates">Certificates</a></div></div>'
            f'<img src="/assets/editorial/v5/course-app.webp" width="1536" height="1024" alt="Clay illustration of an online course with video lessons and a graduation cap" loading="lazy"></div>')
    order = ['/sell-quizzes-on-shopify', '/stream-digital-products-on-shopify', '/shopify-file-upload-field', '/hidden-license-keys', '/shopify-lead-magnet', '/shopify-ai-assistant', '/shopify-pdf-watermark']
    tiles = ''
    for p in order:
        f = by[p]
        tiles += (f'<a class="nf-tile nf-pic" href="{p}"><img src="/assets/editorial/v5/{f["art"]}.webp" width="1536" height="1024" alt="" loading="lazy"><div class="nf-copy"><span class="feature-icon">{icon(f["icon"])}</span><h3>{e(f["short"])}</h3><p>{e(f["card"])}</p>'
                  f'<span class="read">Learn more {icon("arrow")}</span></div></a>')
    tiles += (f'<a class="nf-tile nf-all" href="/features#new-in-big"><div class="nf-copy"><span class="feature-icon">{icon("spark")}</span><h3>Ten new ways to sell, one app.</h3>'
              f'<p>Courses, quizzes, certificates, streaming, uploads, hidden keys, lead magnets, Alfred and watermarks.</p><span class="read">See every new feature {icon("arrow")}</span></div></a>')
    return (f'<section class="site-section nf-section" id="new-features"><div class="site-wrap"><div class="section-heading"><div><span class="site-kicker">New in BIG · December 2026</span>'
            f'<h2>Sell more than downloads.<br><em>Courses, quizzes, keys &amp; more.</em></h2></div><p>Everything you can now sell and deliver from one Shopify app. Pick a feature to see how it works.</p></div>'
            f'<div class="nf-grid">{lead}{tiles}</div></div></section>')
