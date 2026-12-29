"""Builds the ExitDay site. Run: python3 tools/build.py, then python3 tools/check.py"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from sitekit import Site, e

ROOT = pathlib.Path(__file__).resolve().parent.parent
LIVE = False            # True once the app can be downloaded: turns on the App Store buttons and the iPhone banner
UPDATED = '2026-12-29'  # date in the privacy policy and the sitemap
MAIL = 'omeryaldirgan@hotmail.com'
LANGS = {'en': ('', 'English', 'ltr'), 'tr': ('tr/', 'Türkçe', 'ltr'), 'es': ('es/', 'Español', 'ltr'), 'pt-BR': ('pt-br/', 'Português', 'ltr'),
         'ru': ('ru/', 'Русский', 'ltr'), 'uk': ('uk/', 'Українська', 'ltr'), 'ar': ('ar/', 'العربية', 'rtl')}
MONTHS = {'en': 'December', 'tr': 'Aralık', 'es': 'de diciembre de', 'pt-BR': 'de dezembro de', 'ru': 'декабря', 'uk': 'грудня', 'ar': 'ديسمبر'}
# The example behind the picture: 30 June to 26 December 2026 is 180 days. (first day, length) of each stay.
STAYS = [(8, 21), (46, 25), (95, 18), (154, 11)]
GLOBE = '<svg class="ico" width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15 15 0 0 1 0 20 15 15 0 0 1 0-20Z"/></svg>'


def window(alt, rtl):
    """180 lines, one per day: amber inside, coral today. One row, and three rows of 60 for phones. Right to left for Arabic."""
    inside = {d for a, n in STAYS for d in range(a, a + n)}
    def draw(rows, cls, more=''):
        per = 180 // rows; x = lambda d: (per - 1 - d % per if rtl else d % per) * 6 + 3
        line = lambda d, top, h: f'M{x(d)} {d // per * 128 + top}v{h}'
        path = lambda c, days, top, h: f'<path class="{c}" d="{"".join(line(d, top, h) for d in days)}"/>'
        sums = '' if rows > 1 else ''.join(f'<text x="{(x(a) + x(a + n - 1)) / 2:g}" y="136" text-anchor="middle">{n}</text>' for a, n in STAYS)
        return (f'<svg class="window {cls}" viewBox="0 0 {per * 6} {rows * 128 + (14 if rows == 1 else -20)}" {more}>' + path('out', [d for d in range(179) if d not in inside], 28, 48)
                + path('in', sorted(inside), 10, 84) + path('now', [179], 2, 100) + sums + '</svg>')
    return draw(1, 'one', f'role="img" aria-label="{e(alt)}"') + draw(3, 'rows', f'role="img" aria-label="{e(alt)}"')


def share(text, lang):
    """Icon, screenshot, headline and colours of the picture shown when a link is shared."""
    return 'assets/img/icon-180.png', f'assets/img/{lang}-summary.webp', text['home']['h1'], 'body{background:#FBF8F3;color:#231F1A;border-bottom:18px solid #FFB51A}h1,.b{font-family:ui-rounded,-apple-system,sans-serif}'


def make():
    s = Site(ROOT, key='exitday', name='ExitDay', base='https://omeryaldirgan.github.io/exitday-pages/', store='https://apps.apple.com/app/id6852690119', store_id='6852690119',
             live=LIVE, langs=LANGS, default='en', updated=UPDATED, color={'light': '#FBF8F3', 'dark': '#171411'}, category='TravelApplication',
             icon='icon.png', favicon='assets/img/icon-96.png', touch='assets/img/icon-180.png', og='assets/img/{lang}-share.jpg')
    of = lambda name: {l: v[0] + name for l, v in LANGS.items()}
    index, support, privacy = of('index.html'), of('support.html'), of('privacy.html')
    y, _, d = UPDATED.split('-')
    ul = lambda items, c='': f'<ul{f" class={chr(34)}{c}{chr(34)}" if c else ""}>' + ''.join(f'<li>{e(i)}</li>' for i in items) + '</ul>'

    for l in LANGS:
        t = s.text[l]; n = t['nav']; h = t['home']; up = '../' if LANGS[l][0] else ''; rtl = LANGS[l][2] == 'rtl'
        mail = f'<a href="mailto:{MAIL}?subject=ExitDay" dir="ltr">{MAIL}</a>'
        phone = lambda k, eager=False: f'<img class="phone" src="{up}assets/img/{l}-{k}.webp" width="640" height="1391" alt="{e(h["alt"][k])}"' + ('' if eager else ' loading="lazy"') + '>'
        store = (f'<a class="button" href="{s.store}">{e(t["store"]["get"])}</a>' if LIVE else f'<p class="button soon">{e(t["store"]["soon"])}</p>')

        def frame(paths, main, here=''):
            cur = lambda k: ' aria-current="page"' if k == here else ''
            return f'''<a class="skip" href="#main">{e(n["skip"])}</a>
<header class="top"><div class="wrap">
<a class="brand" href="./"><img src="{up}assets/img/icon-96.png" width="36" height="36" alt="">ExitDay</a>
<nav aria-label="{e(n["menu"])}"><a class="wide" href="./#features">{e(n["features"])}</a><a class="wide" href="./#price">{e(n["price"])}</a><a href="support.html"{cur("support")}>{e(n["support"])}</a><a href="privacy.html"{cur("privacy")}>{e(n["privacy"])}</a></nav>
{s.languages(paths, l, n["language"], GLOBE)}
</div></header>
<main id="main">
{main}
</main>
<footer class="foot"><div class="wrap"><span>© {y} Ömer Yaldırgan</span><nav aria-label="{e(n["foot"])}"><a href="./">ExitDay</a><a href="support.html">{e(n["support"])}</a><a href="privacy.html">{e(n["privacy"])}</a></nav></div></footer>'''

        r, f, p = h['rule'], h['features'], h['price']
        row = lambda k, shot: f'<section class="row"><div class="say"><h3>{e(f[k][0])}</h3><p>{e(f[k][1])}</p>{ul(f[k][2], "ticks")}</div>{phone(shot)}</section>'
        plan = lambda k, c: f'<section class="plan {c}"><h3>{e(p[k][0])}</h3><p>{e(p[k][1])}</p>{ul(p[k][2], "ticks")}</section>'
        s.page(index, l, h['title'], h['desc'], frame(index, f'''<section class="hero wrap">
<div class="say"><h1>{e(h["h1"])}</h1><p class="lead">{e(h["lead"])}</p>{store}<p class="small">{e(t["store"]["needs"])}</p>{ul(h["points"], "facts")}</div>
<div class="pair">{phone("plan", True)}{phone("summary", True)}</div>
</section>
<section class="rule"><div class="wrap">
<h2>{e(r["title"])}</h2><p class="lead">{e(r["text"])}</p>
{window(r["alt"], rtl)}
<ul class="legend"><li class="in">{e(r["legend"][0])}</li><li class="out">{e(r["legend"][1])}</li><li class="now">{e(r["legend"][2])}</li></ul>
<div class="three">{"".join(f"<section><h3>{e(a)}</h3><p>{e(b)}</p></section>" for a, b in r["points"])}</div>
</div></section>
<div class="features wrap" id="features"><h2>{e(f["title"])}</h2>{row("plan", "dates")}{row("photos", "photos")}{row("count", "count")}</div>
<section class="price" id="price"><div class="wrap"><h2>{e(p["title"])}</h2><p class="lead">{e(p["lead"])}</p><div class="plans">{plan("free", "free")}{plan("pro", "pro")}</div></div></section>
<section class="private wrap"><h2>{e(h["privacy"]["title"])}</h2><p class="lead">{e(h["privacy"]["text"])}</p><p><a class="more" href="privacy.html">{e(h["privacy"]["link"])}</a></p></section>
<section class="end wrap"><img src="{up}assets/img/icon-180.png" width="96" height="96" alt="" loading="lazy"><h2>{e(h["end"])}</h2>{store}
<aside><h3>{e(h["note"]["title"])}</h3><p>{e(h["note"]["text"])}</p></aside></section>'''),
               data=s.app(l, h['desc'], offers={'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}), auto=False)

        q = t['support']; pairs = [(a[1], a[2]) for g in q['groups'] for a in g[1]]
        groups = ''.join(f'<section class="faq"><h2>{e(g)}</h2>' + ''.join(f'<details id="{i}"><summary>{e(a)}</summary><p>{e(b)}</p></details>' for i, a, b in items) + '</section>' for g, items in q['groups'])
        s.page(support, l, q['title'], q['desc'], frame(support, f'''<article class="doc wrap"><h1>{e(q["h1"])}</h1><p class="lead">{e(q["lead"])}</p>
{groups}
<section class="contact" id="contact"><h2>{e(q["contact"][0])}</h2><p>{e(q["contact"][1])} {mail}</p><a class="button" href="mailto:{MAIL}?subject=ExitDay">{e(q["contact"][2])}</a></section></article>''', 'support'), data=s.questions(l, pairs))

        q = t['privacy']; date = f'{int(d)} {MONTHS[l]} {y}'
        body = ''.join(f'<section id="{i}"><h2>{e(a)}</h2><p>{e(b).replace("{mail}", mail)}</p></section>' for i, a, b in q['sections'])
        toc = ''.join(f'<li><a href="#{i}">{e(a)}</a></li>' for i, a, _ in q['sections'])
        s.page(privacy, l, q['title'], q['desc'], frame(privacy, f'''<article class="doc wrap"><h1>{e(q["h1"])}</h1><p class="small">{e(q["updated"]).replace("{date}", date)}</p><p class="lead">{e(q["lead"])}</p>
<nav class="toc" aria-label="{e(q["contents"])}"><ul>{toc}</ul></nav>
{body}</article>''', 'privacy'))

    s.missing('''<main class="wrap"><img src="{root}assets/img/icon-180.png" width="96" height="96" alt=""><h1>This page is not here.</h1><p class="lead">The address may have changed.</p><a class="button" href="{root}">Go to ExitDay</a></main>''')
    return s


if __name__ == '__main__': make().write()
