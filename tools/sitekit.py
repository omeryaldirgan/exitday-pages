"""Shared by exitday-pages, promvio-pages and lexnot; keep the three copies identical.

One text file per language goes in, plain HTML comes out. Every page gets its own address in every
language, so search engines and people without JavaScript see the right one.
"""
import hashlib, html, json, pathlib

e = html.escape
AUTHOR = 'Ömer Yaldırgan'
# Nothing may load from another server. The privacy pages promise that, so the browser enforces it.
CSP = "default-src 'none'; img-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self'; font-src 'self'; base-uri 'none'; form-action 'none'"


class Site:
    def __init__(self, root, *, key, name, base, store, store_id, live, langs, default, updated, color, category, icon, favicon, touch, og, world=None):
        """langs: {code: (folder, own name, 'ltr' or 'rtl')}. The default language lives in the root.
        world: the language for readers whose own language the site does not have; the default one if left out."""
        self.root = pathlib.Path(root)
        self.__dict__.update(key=key, name=name, base=base, store=store, store_id=store_id, live=live, langs=langs, default=default,
                             updated=updated, color=color, category=category, icon=icon, favicon=favicon, touch=touch, og=og, world=world or default)
        self.text = {l: json.loads((self.root / 'content' / f'{l}.json').read_text()) for l in langs}
        self.out = {}      # path -> html
        self.groups = []   # [{lang: path}], one per page

    # Addresses
    def folder(self, lang): return self.langs[lang][0]
    def up(self, path): return '../' * path.count('/')
    def url(self, path): return self.base + path.removesuffix('index.html')
    def asset(self, path, name):
        """The file's fingerprint is part of the address, so a changed file is never served from an old cache."""
        return f'{self.up(path)}{name}?v={hashlib.sha256((self.root / name).read_bytes()).hexdigest()[:8]}'

    # Pages
    def page(self, paths, lang, title, desc, body, *, data=None, cls='', auto=True):
        """paths: {lang: path} of the same page in each language. auto: open it in the reader's language."""
        path = paths[lang]
        if paths not in self.groups: self.groups.append(paths)
        alts = [(l, p) for l, p in paths.items()] + [('x-default', paths[self.world])]
        ld = [] if data is None else [json.dumps({'@context': 'https://schema.org', **data}, ensure_ascii=False).replace('</', '<\\/')]
        og = f'{self.base}{self.og.format(lang=lang)}'
        a = lambda n: self.asset(path, n)
        lines = [
            '<!doctype html>',
            f'<html lang="{lang}" dir="{self.langs[lang][2]}" data-site="{self.key}"' + (f' data-default data-world="{self.world}"' if lang == self.default else '') + (' data-auto' if auto else '') + '>',
            '<head>', '<meta charset="utf-8">', '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">',
            f'<meta http-equiv="Content-Security-Policy" content="{CSP}">',
            f'<title>{e(title)}</title>', f'<meta name="description" content="{e(desc)}">',
            f'<link rel="canonical" href="{self.url(path)}">',
            *(f'<link rel="alternate" hreflang="{l}" href="{self.url(p)}">' for l, p in alts),
            *([f'<meta name="apple-itunes-app" content="app-id={self.store_id}">'] if self.live else []),
            *(f'<meta name="theme-color" media="(prefers-color-scheme: {k})" content="{v}">' for k, v in self.color.items()),
            f'<meta property="og:type" content="website">', f'<meta property="og:site_name" content="{self.name}">',
            f'<meta property="og:url" content="{self.url(path)}">', f'<meta property="og:title" content="{e(title)}">',
            f'<meta property="og:description" content="{e(desc)}">', f'<meta property="og:locale" content="{lang.replace("-", "_")}">',
            f'<meta property="og:image" content="{og}">', '<meta property="og:image:width" content="1200">', '<meta property="og:image:height" content="630">',
            '<meta name="twitter:card" content="summary_large_image">',
            f'<link rel="icon" type="image/png" href="{a(self.favicon)}">', f'<link rel="apple-touch-icon" href="{a(self.touch)}">',
            f'<link rel="stylesheet" href="{a("assets/site.css")}">', f'<script src="{a("assets/site.js")}" defer></script>',
            *(f'<script type="application/ld+json">{x}</script>' for x in ld),
            '</head>', f'<body{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}>', body.strip(), '</body>', '</html>', '']
        self.out[path] = '\n'.join(lines)

    def languages(self, paths, lang, label, icon=''):
        """The language menu. Real links, so it works without JavaScript."""
        up = self.up(paths[lang])
        href = lambda l: (up + paths[l]).removesuffix('index.html') or './'
        items = ''.join(f'<li><a href="{href(l)}" lang="{l}" hreflang="{l}" data-offer="{e(self.text[l]["offer"])}"' + (' aria-current="true"' if l == lang else '') + f'>{self.langs[l][1]}</a></li>' for l in paths)
        return f'<details class="langs-menu"><summary aria-label="{e(label)}">{icon}<span>{self.langs[lang][1]}</span></summary><ul>{items}</ul></details>'

    def app(self, lang, desc, **more):
        return {'@type': 'SoftwareApplication', 'name': self.name, 'operatingSystem': 'iOS', 'applicationCategory': self.category, 'description': desc,
                'url': self.url(self.folder(lang) + 'index.html'), 'image': self.base + self.icon, 'inLanguage': lang, 'author': {'@type': 'Person', 'name': AUTHOR},
                **({'installUrl': self.store} if self.live else {}), **more}

    def questions(self, lang, pairs):
        return {'@type': 'FAQPage', 'inLanguage': lang, 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in pairs]}

    def missing(self, body):
        """404.html answers for any folder depth, so its addresses start at the site's own root."""
        root = '/' + self.base.split('/', 3)[3]
        css = self.asset('404.html', 'assets/site.css')
        self.out['404.html'] = f'<!doctype html>\n<html lang="{self.default}">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n<meta http-equiv="Content-Security-Policy" content="{CSP}">\n<title>404 – {self.name}</title>\n<meta name="robots" content="noindex">\n<link rel="icon" type="image/png" href="{root}{self.favicon}">\n<link rel="stylesheet" href="{root}{css}">\n</head>\n<body class="missing">\n{body.replace("{root}", root).strip()}\n</body>\n</html>\n'

    def finish(self):
        rows = []
        for g in self.groups:
            alts = ''.join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{self.url(p)}"/>' for l, p in g.items())
            rows += [f'<url><loc>{self.url(p)}</loc><lastmod>{self.updated}</lastmod>{alts}</url>' for p in g.values()]
        self.out['sitemap.xml'] = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + '\n'.join(rows) + '\n</urlset>\n'
        return self.out

    def write(self):
        for path, text in self.finish().items():
            f = self.root / path; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(text)
        old = [p for p in self.root.rglob('*.html') if '.git' not in p.parts and 'tools' not in p.parts and str(p.relative_to(self.root)) not in self.out]
        for p in old: p.unlink()
        print(f'{self.name}: {len(self.out)} files written' + (f', removed {[str(p.relative_to(self.root)) for p in old]}' if old else ''))
