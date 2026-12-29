// Language only; the pages work without this file.
// Support and privacy pages, which the app opens without a language, switch to the reader's own.
// The home page never switches by itself, it offers the language in a bar.
(function () {
  var html = document.documentElement, key = html.dataset.site + '.lang';
  var links = [].slice.call(document.querySelectorAll('.langs-menu a[hreflang]'));
  function find(tag) {
    tag = String(tag || '').toLowerCase();
    var base = tag.split('-')[0];
    return links.filter(function (a) { return a.hreflang.toLowerCase() === tag; })[0] ||
      links.filter(function (a) { return a.hreflang.toLowerCase().split('-')[0] === base; })[0];
  }
  function saved() { try { return localStorage.getItem(key); } catch (e) { return null; } }
  function save(v) { try { localStorage.setItem(key, v); return true; } catch (e) { return false; } }
  function go(a) { location.replace(a.pathname + location.hash); }

  links.forEach(function (a) {
    a.addEventListener('click', function () { if (!save(a.hreflang)) a.search = '?lang=' + a.hreflang; });
  });

  var asked = new URLSearchParams(location.search).get('lang'), kept = saved(), want;
  if (asked) want = find(asked);
  else if ('default' in html.dataset) {
    want = kept ? find(kept) : (navigator.languages || [navigator.language]).map(find).filter(Boolean)[0] || find(html.dataset.world);
  }
  if (want && want.hreflang !== html.lang) {
    if (asked || 'auto' in html.dataset) return go(want);
    if (!kept) {
      var bar = document.createElement('p'), a = document.createElement('a'), x = document.createElement('button');
      bar.className = 'offer'; bar.lang = want.hreflang; bar.dir = want.hreflang === 'ar' ? 'rtl' : 'ltr';
      a.href = want.href; a.textContent = want.dataset.offer; a.addEventListener('click', function () { save(want.hreflang); });
      x.type = 'button'; x.textContent = '×'; x.setAttribute('aria-label', 'Close'); x.addEventListener('click', function () { save(html.lang); bar.remove(); });
      bar.append(a, x); document.body.prepend(bar);
    }
  }

  // A link to one answer opens it.
  function open() { var el = location.hash && document.getElementById(location.hash.slice(1)); if (el && el.tagName === 'DETAILS') el.open = true; }
  addEventListener('hashchange', open); open();
  // The menu closes when you click elsewhere or press Escape.
  var menu = document.querySelector('.langs-menu');
  addEventListener('click', function (ev) { if (menu && !menu.contains(ev.target)) menu.open = false; });
  addEventListener('keydown', function (ev) { if (menu && ev.key === 'Escape') menu.open = false; });
})();
