# ExitDay website

Home, support and privacy pages of ExitDay, an iPhone app that counts days in the Schengen area.
https://omeryaldirgan.github.io/exitday-pages/

## How it is built

| Path | What it is |
|---|---|
| `content/<language>.json` | Every word on the site, one file per language |
| `tools/build.py` | Page layout and settings of this site |
| `tools/sitekit.py`, `tools/check.py`, `tools/share.py`, `assets/site.js` | Shared by the ExitDay, Promvio and Lexnot sites. Keep the three copies identical |
| `assets/` | Styles, pictures, fonts |
| `*.html`, `sitemap.xml` | Built files. Do not edit them by hand |

```bash
python3 tools/build.py   # writes the pages
python3 tools/check.py   # languages, links, titles, pictures, sizes
python3 tools/share.py   # only after changing a headline or screenshot; needs Chrome and Pillow, then build again
```

GitHub Pages serves the `main` branch as it is, so commit the built files too. A check runs on every push.

The addresses `privacy.html` and `support.html` in the root are used by the App Store and by the app. Do not move them.
When a privacy text changes, change `UPDATED` in `tools/build.py`.

## When the app is in the App Store

Set `LIVE = True` in `tools/build.py` and build. This adds the download buttons and the App Store banner.
