"""Draws the 1200x630 picture that chat apps show for a link, one per language. Needs Chrome and Pillow.
Run after changing a headline or a screenshot: python3 tools/share.py, then tools/build.py. Shared by all three sites."""
import concurrent.futures, io, pathlib, subprocess, sys, tempfile
from PIL import Image
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import build
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
ROOT = build.ROOT

def draw(lang, dir_, text):
    icon, shot, headline, css = build.share(text, lang)
    page = f'''<!doctype html><html lang="{lang}" dir="{dir_}"><meta charset="utf-8"><style>*{{box-sizing:border-box;margin:0}}body{{width:1200px;height:630px;overflow:hidden;position:relative;padding:72px;font-family:-apple-system,sans-serif}}
.b{{display:flex;align-items:center;gap:20px;font-size:38px;font-weight:700}}.b img{{width:76px;border-radius:18px}}h1{{font-size:76px;line-height:1.08;letter-spacing:-.025em;font-weight:800;margin-top:60px;width:690px;text-wrap:balance}}:lang(ar) h1{{letter-spacing:0;line-height:1.3}}
.p{{position:absolute;inset-inline-end:80px;top:70px;width:310px;border-radius:44px;box-shadow:0 0 0 10px #fff,0 0 0 12px rgba(0,0,0,.12),0 40px 80px -20px rgba(0,0,0,.4)}}{css}</style><div class="b"><img src="{(ROOT / icon).as_uri()}">{build.make().name}</div><h1>{build.e(headline)}</h1><img class="p" src="{(ROOT / shot).as_uri()}"></html>'''
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        f = pathlib.Path(d, 'a.html'); f.write_text(page); png = pathlib.Path(d, 'a.png')
        subprocess.run([CHROME, '--headless=new', '--hide-scrollbars', '--allow-file-access-from-files', f'--user-data-dir={d}/p', '--window-size=1200,630', f'--screenshot={png}', f.as_uri()], capture_output=True, timeout=60)
        Image.open(io.BytesIO(png.read_bytes())).convert('RGB').save(ROOT / f'assets/img/{lang}-share.jpg', quality=84, optimize=True)
    return lang

site = build.make()
with concurrent.futures.ThreadPoolExecutor(3) as pool:
    print('drawn:', *pool.map(lambda l: draw(l, site.langs[l][2], site.text[l]), site.langs))
