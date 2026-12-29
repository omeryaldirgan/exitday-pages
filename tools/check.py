"""Checks the built site. Run: python3 tools/check.py   Shared by all three sites; keep the copies identical."""
import json, pathlib, re, sys
from html.parser import HTMLParser
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import build
ROOT = pathlib.Path(__file__).resolve().parent.parent
site = build.make(); bad = []
def need(ok, *what):
    if not ok: bad.append(' '.join(map(str, what)))

class Page(HTMLParser):
    def __init__(self, text):
        super().__init__(); self.tags = []; self.ids = set(); self.title = ''; self._t = False; self.ld = []; self._ld = False; self.feed(text)
    def handle_starttag(self, tag, attrs):
        a = dict(attrs); self.tags.append((tag, a)); self._t = tag == 'title'; self._ld = a.get('type') == 'application/ld+json'
        if 'id' in a: need(a['id'] not in self.ids, 'duplicate id', a['id']); self.ids.add(a['id'])
    def handle_endtag(self, tag): self._t = self._ld = False
    def handle_data(self, d):
        if self._t: self.title += d
        if self._ld: self.ld.append(d)
    def all(self, tag): return [a for t, a in self.tags if t == tag]

# 1. The published files are exactly what the sources produce.
for path, text in site.out.items():
    f = ROOT / path
    need(f.exists() and f.read_text() == text, 'out of date, run tools/build.py:', path)

# 2. Every language has the same keys and list lengths.
def shape(o):
    if isinstance(o, dict): return {k: shape(v) for k, v in o.items()}
    if isinstance(o, list): return [shape(v) for v in o]
    return type(o).__name__
def compare(a, b, where):
    if type(a) != type(b): return need(False, 'different shape', where)
    if isinstance(a, dict):
        need(a.keys() == b.keys(), 'keys differ', where, set(a) ^ set(b))
        for k in a.keys() & b.keys(): compare(a[k], b[k], f'{where}.{k}')
    elif isinstance(a, list):
        need(len(a) == len(b), 'lengths differ', where, len(a), len(b))
        for i, (x, y) in enumerate(zip(a, b)): compare(x, y, f'{where}[{i}]')
first = site.default
for l in site.langs: compare(shape(site.text[first]), shape(site.text[l]), l)

# 3. Each page on its own, and the links between them.
pages = {p: Page(t) for p, t in site.out.items() if p.endswith('.html')}
titles = {}
for path, p in pages.items():
    if path == '404.html': continue
    need(len(p.all('h1')) == 1, path, 'needs one h1, has', len(p.all('h1')))
    desc = next((a['content'] for a in p.all('meta') if a.get('name') == 'description'), '')
    need(12 <= len(p.title) <= 75, path, 'title length', len(p.title)); need(40 <= len(desc) <= 175, path, 'description length', len(desc))
    titles.setdefault(p.title, []).append(path)
    links = {(a.get('rel'), a.get('hreflang')): a['href'] for a in p.all('link')}
    need(links[('canonical', None)] == site.url(path), path, 'canonical')
    levels = [int(t[1]) for t, _ in p.tags if t in ('h1', 'h2', 'h3', 'h4')]
    need(all(b - a <= 1 for a, b in zip(levels, levels[1:])), path, 'skips a heading level', levels)
    for t in p.ld: json.loads(t)
    for a in p.all('img'): need('alt' in a and a.get('width') and a.get('height'), path, 'image without alt or size', a.get('src'))
    for tag, a in p.tags:
        for key in ('href', 'src'):
            v = a.get(key)
            if not v or v.startswith('mailto:'): continue
            if v.startswith('http'):
                need(tag == 'a' or a.get('rel') in ('canonical', 'alternate'), path, 'loads from another server', v)
                if not v.startswith(site.base): continue
                target = v[len(site.base):]
            else: target = re.sub(r'^\./', '', str(pathlib.PurePosixPath(path).parent / v)) if not v.startswith('#') else path + v
            target, _, frag = target.partition('#'); target = target.split('?')[0]
            parts = []
            for x in target.split('/'): parts.pop() if x == '..' else parts.append(x) if x != '.' else None
            target = '/'.join(parts); f = ROOT / target
            if target in ('', '.') or f.is_dir(): target = (target.strip('/.') + '/index.html').lstrip('/')
            need((ROOT / target).exists(), path, 'broken link', v)
            if frag: need(target in pages and frag in pages[target].ids, path, 'missing anchor', v)
for g in site.groups:
    for path in g.values():
        got = {a['hreflang'] for a in pages[path].all('link') if a.get('hreflang')}
        need(got == set(g) | {'x-default'}, path, 'languages', got)
for t, ps in titles.items(): need(len(ps) == 1, 'same title', t, ps)
for f in (ROOT / 'assets').rglob('*'):
    if f.is_file(): need(f.stat().st_size < 300_000, 'large file', f.relative_to(ROOT), f.stat().st_size)
used = ''.join(site.out.values()) + (ROOT / 'assets/site.css').read_text()
for f in (ROOT / 'assets').rglob('*'):
    if f.is_file() and f.suffix not in ('.txt',) and f.name != '.DS_Store': need(f.name in used, 'unused file', f.relative_to(ROOT))
print('\n'.join(bad) or f'{site.name}: {len(pages)} pages, {len(site.langs)} languages, all checks passed'); sys.exit(bool(bad))
