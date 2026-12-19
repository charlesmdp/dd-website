"""Icons for the rotating words of the homepage hero, drawn in the style of the original folder icon:
a pale translucent back shape, yellow (#FFC94D) and green (#01ECA6) pieces with soft shadows, and a white front.
Each is 42 x 34, like the folder. Order matches the rotating words: Digital Products (the original folder,
kept in the page), Ebooks, Templates, License Keys, Music & Videos."""

SHADOW = ('<filter id="hi-{n}" x="-40%" y="-40%" width="180%" height="190%" color-interpolation-filters="sRGB">'
          '<feDropShadow dx="0" dy="1.6" stdDeviation="1.4" flood-color="#5a2a10" flood-opacity=".18"/></filter>')
BACK = 'rgba(239,244,238,.8)'


def _svg(n, body):
    return (f'<svg class="hero-icon-svg" viewBox="0 0 42 34" width="42" height="34" fill="none" aria-hidden="true" focusable="false">'
            f'<defs>{SHADOW.format(n=n)}</defs>{body.format(f=f"url(#hi-{n})", back=BACK)}</svg>')


EBOOK = _svg('book', (
    '<path d="M4 7.5C4 6.1 5.1 5 6.5 5h29C36.9 5 38 6.1 38 7.5v22c0 1.4-1.1 2.5-2.5 2.5h-29C5.1 32 4 30.9 4 29.5Z" fill="{back}"/>'
    '<rect x="9.5" y="1.6" width="11" height="20" rx="1.8" transform="rotate(-9 15 11.6)" fill="#FFC94D" filter="{f}"/>'
    '<rect x="21.5" y="1.6" width="11" height="20" rx="1.8" transform="rotate(8 27 11.6)" fill="#01ECA6" filter="{f}"/>'
    '<path d="M5 13.2c5.6-1.5 11-.9 16 2.2 5-3.1 10.4-3.7 16-2.2v17.4c-5.6-1.3-11-.6-16 2.4-5-3-10.4-3.7-16-2.4Z" fill="#fff" filter="{f}"/>'
    '<path d="M21 15.4v17.6" stroke="#ECE6E1" stroke-width="1"/>'
    '<path d="M9 19c3-.6 6-.3 8.6.8M9 22.6c3-.6 6-.3 8.6.8M24.4 19.8c2.6-1.1 5.6-1.4 8.6-.8M24.4 23.4c2.6-1.1 5.6-1.4 8.6-.8" stroke="#E2DCD6" stroke-width="1.3" stroke-linecap="round"/>'))

TEMPLATE = _svg('tpl', (
    '<rect x="3" y="4" width="33" height="28" rx="3" transform="rotate(-6 19.5 18)" fill="{back}"/>'
    '<rect x="9" y="3" width="30" height="28" rx="3.2" transform="rotate(4 24 17)" fill="#fff" filter="{f}"/>'
    '<rect x="12.6" y="7.6" width="23" height="9.6" rx="2" transform="rotate(4 24 12.4)" fill="#FFC94D"/>'
    '<rect x="12.1" y="19.6" width="10" height="8.4" rx="2" transform="rotate(4 17 23.8)" fill="#01ECA6"/>'
    '<path d="M25.6 21.4l8.4.6M25.3 25.2l6.2.45" stroke="#E2DCD6" stroke-width="1.6" stroke-linecap="round"/>'))

KEY = _svg('key', (
    '<path d="M5 8.5C5 7.1 6.1 6 7.5 6h25C33.9 6 35 7.1 35 8.5v19c0 1.4-1.1 2.5-2.5 2.5h-25C6.1 30 5 28.9 5 27.5Z" fill="{back}"/>'
    '<rect x="11" y="9" width="26" height="20" rx="3.4" transform="rotate(-7 24 19)" fill="#fff" filter="{f}"/>'
    '<circle cx="17.3" cy="19.6" r="2" fill="#01ECA6"/>'
    '<g transform="rotate(-28 22 17)" filter="{f}">'
    '<circle cx="12.5" cy="17" r="6.4" fill="#FFC94D"/><circle cx="12.5" cy="17" r="2.3" fill="#fff"/>'
    '<path d="M18 15.3h19.4a1.7 1.7 0 0 1 0 3.4H34v3.4h-3.2v-3.4h-2.2v2.4h-3.2v-2.4H18Z" fill="#FFC94D"/></g>'))

MEDIA = _svg('media', (
    '<rect x="4" y="5" width="34" height="27" rx="4" fill="{back}"/>'
    '<g transform="rotate(10 31 10)" filter="{f}"><path d="M27.4 3.4l8.6-1.8v12.2" stroke="#FFC94D" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
    '<ellipse cx="25.4" cy="14" rx="3.1" ry="2.5" fill="#FFC94D"/><ellipse cx="33.8" cy="13.4" rx="3.1" ry="2.5" fill="#FFC94D"/>'
    '<path d="M27.4 3.4v10.4" stroke="#FFC94D" stroke-width="2.6" stroke-linecap="round"/></g>'
    '<rect x="4.5" y="11" width="27" height="20" rx="4" transform="rotate(-4 18 21)" fill="#fff" filter="{f}"/>'
    '<path d="M15.6 16.4l8.8 4.6-8.4 5.2Z" fill="#01ECA6" stroke="#01ECA6" stroke-width="1.6" stroke-linejoin="round"/>'))

ICONS = [EBOOK, TEMPLATE, KEY, MEDIA]
