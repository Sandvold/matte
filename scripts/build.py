#!/usr/bin/env python3
"""Bygger alle sidene fra src/ til ferdige HTML-filer, og lager sitemap.xml.

    python3 scripts/build.py            # bygg (skriver filer)
    python3 scripts/build.py --check    # feiler hvis de ferdige filene ikke er oppdatert (for CI)

Ikke rediger index.html, 8-trinn/index.html osv. for hånd: de overskrives.
Rediger i src/ (pages.json, layout.html, header/footer, pages/*.html) eller assets/.
"""
import hashlib, html, json, os, re, sys, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'src')


def read(*p):
    with open(os.path.join(ROOT, *p), encoding='utf8') as f:
        return f.read()


def ver(path):
    return hashlib.md5(open(os.path.join(ROOT, path), 'rb').read()).hexdigest()[:8]


def out_file(page_path):
    return page_path.lstrip('/') if page_path.endswith('.html') else page_path.lstrip('/') + 'index.html'


def esc(s):
    return html.escape(s, quote=True)


def crumbs_html(page):
    cr = page.get('crumbs')
    if not cr:
        return ''
    parts = ['<a href="/">Matematikk</a>']
    for name, href in cr:
        parts.append(f'<a href="{href}">{esc(name)}</a>' if href else f'<span aria-current="page">{esc(name)}</span>')
    return '    <nav class="crumbs" aria-label="Brødsmulesti">' + ' <span class="sep" aria-hidden="true">›</span> '.join(parts) + '</nav>'


def jsonld(cfg, page):
    site = cfg['site']
    graph = []
    if page['path'] == '/':
        graph.append({'@type': 'WebSite', 'name': cfg['name'], 'url': site + '/', 'inLanguage': 'nb'})
    if page.get('crumbs'):
        items = [{'@type': 'ListItem', 'position': 1, 'name': 'Matematikk', 'item': site + '/'}]
        for i, (name, href) in enumerate(page['crumbs'], 2):
            items.append({'@type': 'ListItem', 'position': i, 'name': name, 'item': site + (href or page['path'])})
        graph.append({'@type': 'BreadcrumbList', 'itemListElement': items})
    if page.get('schema'):
        s = dict(page['schema']); s['url'] = site + page['path']; s['description'] = page['description']
        graph.append(s)
    if not graph:
        return ''
    data = {'@context': 'https://schema.org', '@graph': graph}
    return '  <script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + '</script>\n'


def radial_map(m):
    """Temaer rundt midten (uten undertema-tråder). Hele boksen er en lenke."""
    import math
    n = len(m['topics']); H = 600; cx, cy, rx, ry = 500, H / 2, 310, 215
    start = -90 + (180 / n if n % 2 == 0 else 0)
    px = lambda v: f'{v / 10:.2f}%'
    py = lambda v: f'{v / H * 100:.2f}%'
    paths, nodes, lis = [], [], []
    nodes.append(f'<div class="tn center" style="left:{px(cx)};top:{py(cy)};width:{px(210)}"><b>{esc(m["center"]["name"])}</b><small>{esc(m["center"]["short"])}</small></div>')
    for i, t in enumerate(m['topics']):
        a = math.radians(start + i * 360 / n)
        x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
        paths.append(f'<path d="M{cx},{cy} L{x:.0f},{y:.0f}"/>')
        soon = '<small class="snart">Kommer snart</small>' if t['soon'] else ''
        cls = 'tn topic' + (' soon' if t['soon'] else '')
        nodes.append(f'<a class="{cls}" href="{t["href"]}" style="left:{px(x)};top:{py(y)};width:{px(340)}"><b>{esc(t["name"])}</b><small>{esc(t["short"])}</small>{soon}</a>')
        lis.append(f'<li><a class="t" href="{t["href"]}"><b>{esc(t["name"])}</b> <span>{esc(t["short"])}</span></a></li>')
    svg = f'<svg viewBox="0 0 1000 {H}" preserveAspectRatio="none" aria-hidden="true">' + ''.join(paths) + '</svg>'
    return (f'<div class="tree-map" style="--tc:{m["color"]};aspect-ratio:1000/{H}" role="group" aria-label="{esc(m["label"])}">{svg}' + ''.join(nodes) + '</div>\n'
            f'      <ul class="tree-list" style="--tc:{m["color"]}" aria-label="{esc(m["label"])}">' + ''.join(lis) + '</ul>')


CORNER_COLORS = ['#7fdcc9', '#ffb59e', '#aab4ff', '#f5d77a']
def corners_map(m):
    """Fire temaer i hjørnene, delemnene som løse noder rundt hvert tema. JS (matte.js) gir zoom inn og ut."""
    import math
    W, H = 1000, 780
    centers = [(262, 205), (738, 205), (262, 575), (738, 575)] if len(m['topics']) == 4 else [(262, 205), (738, 205), (500, 585)]
    boxes = []   # (x, y, halv bredde, halv høyde) for overlapp-sjekk
    paths, nodes, lis = [], [], []
    px = lambda v: f'{v / 10:.2f}%'
    py = lambda v: f'{v / H * 100:.2f}%'
    cxm, cym = 500, 390
    nodes.append(f'<button type="button" class="tn center" data-zoom-out style="--tc:{m["color"]};left:{px(cxm)};top:{py(cym)};width:{px(150)}" aria-label="Vis alle temaene"><b>{esc(m["center"]["name"])}</b><small>{esc(m["center"]["short"])}</small></button>')
    boxes.append(('midten', cxm, cym, 75, 28))
    for i, t in enumerate(m['topics']):
        col = CORNER_COLORS[i % 4]; tx, ty = centers[i]
        paths.append(f'<path style="--tc:{col}" d="M{cxm},{cym} C{(cxm + tx) / 2:.0f},{cym} {tx},{(cym + ty) / 2:.0f} {tx},{ty}"/>')
        n = len(t['children'])
        # delemnene på en ellipse rundt temaet; annenhver node litt nærmere, så de ikke overlapper
        for j, c in enumerate(t['children']):
            ang = math.radians(-90 + (j + 0.5) * 360 / n)
            rx, ry = ((186, 160) if j % 2 == 0 else (170, 108)) if n > 6 else (190, 140)
            x, y = tx + rx * math.cos(ang), ty + ry * math.sin(ang)
            paths.append(f'<path style="--tc:{col}" class="thin" d="M{tx},{ty} L{x:.0f},{y:.0f}"/>')
            klar = c['href'] != t['href']   # egen side finnes
            nodes.append(f'<a class="tn leaf {"klar" if klar else "ikke-klar"}" style="--tc:{col};left:{px(x)};top:{py(y)};width:{px(124)}" href="{c["href"]}">{esc(c["name"])}</a>')
            boxes.append((c['name'], x, y, 62, 22))
        soon = '<small class="snart">Kommer snart</small>' if t['soon'] else f'<small class="ant">{n} {esc(m.get('unit', 'delemner'))}</small>'
        kort = f'<small class="kort">{esc(t["short"])}</small>'
        apne = '<small class="apne">' + ('Åpne trinnet →' if m.get('unit') == 'temaer' else 'Åpne temaet →') + '</small>'
        cls = 'tn topic' + (' soon' if t['soon'] else '')
        nodes.append(f'<a class="{cls}" data-cx="{tx}" data-cy="{ty}" style="--tc:{col};left:{px(tx)};top:{py(ty)};width:{px(176)}" href="{t["href"]}"><b>{esc(t["name"])}</b>{soon}{kort}{apne}</a>')
        boxes.append((t["name"], tx, ty, 88, 31))
        sub = ''.join(f'<li class="{"klar" if c["href"] != t["href"] else "ikke-klar"}"><a href="{c["href"]}">{esc(c["name"])}</a></li>' for c in t['children'])
        lis.append(f'<li style="--tc:{col}"><a class="t" href="{t["href"]}"><b>{esc(t["name"])}</b> <span>{esc(t["short"])}</span></a>' + (f'<ul>{sub}</ul>' if sub else '') + '</li>')
    # kontroll: ingen overlapp, alt innenfor tegneflaten
    for a_i, a in enumerate(boxes):
        assert 0 <= a[1] - a[3] and a[1] + a[3] <= W and 0 <= a[2] - a[4] and a[2] + a[4] <= H, f'utenfor kartet: {a[0]}'
        for b in boxes[a_i + 1:]:
            if abs(a[1] - b[1]) < a[3] + b[3] and abs(a[2] - b[2]) < a[4] + b[4]:
                raise AssertionError(f'overlapp i kartet: {a[:3]} / {b[:3]}')
    svg = f'<svg viewBox="0 0 {W} {H}" preserveAspectRatio="none" aria-hidden="true">' + ''.join(paths) + '</svg>'
    return (f'<div class="tree-map corners" data-h="{H}" style="--tc:{m["color"]};aspect-ratio:{W}/{H}" role="group" aria-label="{esc(m["label"])}">'
            f'<div class="zoom-inner">{svg}' + ''.join(nodes) + '</div>'
            '<button type="button" class="btn btn-soft btn-sm zoom-out" data-zoom-out hidden>← Zoom ut</button></div>\n'
            f'      <ul class="tree-list" style="--tc:{m["color"]}" aria-label="{esc(m["label"])}">' + ''.join(lis) + '</ul>')


def tree_map(name):
    """Tankekart (venstre mot høyre) fra src/maps/<name>.json. Barn-noder lenker rett til undersider/dyplenker."""
    m = json.loads(read('src', 'maps', name + '.json'))
    if m.get('layout') == 'corners':
        return corners_map(m)
    has_kids = any(t['children'] for t in m['topics'])
    if not has_kids:
        return radial_map(m)
    rowh = 64 if has_kids else 104
    rows = []  # y-sentre
    ty = []
    y = rowh / 2 + 20
    for t in m['topics']:
        k = max(1, len(t['children']))
        rh = rowh if t['children'] else max(rowh, 96)   # temaer uten undertemaer trenger plass til forklaringen
        ys = [y + i * rh for i in range(k)]
        if not t['children']: ys = [y + (rh - rowh) / 2]
        t['_ys'] = ys if t['children'] else []
        ty.append(sum(ys) / len(ys)); y += k * rh
    H = y + 20
    cx, tx, lx = 135, (440 if has_kids else 600), 830
    cw, tw, lw = 220, 290, 210
    cy = (ty[0] + ty[-1]) / 2
    px = lambda v: f'{v / 10:.2f}%'
    py = lambda v: f'{v / H * 100:.2f}%'
    paths, nodes, lis = [], [], []
    def curve(x1, y1, x2, y2):
        mx = (x1 + x2) / 2
        return f'<path d="M{x1:.0f},{y1:.0f} C{mx:.0f},{y1:.0f} {mx:.0f},{y2:.0f} {x2:.0f},{y2:.0f}"/>'
    nodes.append(f'<div class="tn center" style="left:{px(cx)};top:{py(cy)};width:{px(cw)}"><b>{esc(m["center"]["name"])}</b><small>{esc(m["center"]["short"])}</small></div>')
    for t, yy in zip(m['topics'], ty):
        cls = 'tn topic' + (' soon' if t['soon'] else '')
        paths.append(curve(cx + cw / 2, cy, tx - tw / 2, yy))
        soon = '<small class="snart">Kommer snart</small>' if t['soon'] else ''
        nodes.append(f'<a class="{cls}" href="{t["href"]}" style="left:{px(tx)};top:{py(yy)};width:{px(tw)}"><b>{esc(t["name"])}</b><small>{esc(t["short"])}</small>{soon}</a>')
        sub = ''
        for c, cy2 in zip(t['children'], t['_ys']):
            paths.append(curve(tx + tw / 2, yy, lx - lw / 2, cy2))
            nodes.append(f'<a class="tn leaf" href="{c["href"]}" style="left:{px(lx)};top:{py(cy2)};width:{px(lw)}">{esc(c["name"])}</a>')
            sub += f'<li><a href="{c["href"]}">{esc(c["name"])}</a></li>'
        lis.append(f'<li><a class="t" href="{t["href"]}"><b>{esc(t["name"])}</b> <span>{esc(t["short"])}</span></a>' + (f'<ul>{sub}</ul>' if sub else '') + '</li>')
    svg = f'<svg viewBox="0 0 1000 {H:.0f}" preserveAspectRatio="none" aria-hidden="true">' + ''.join(paths) + '</svg>'
    return (f'<div class="tree-map" style="--tc:{m["color"]};aspect-ratio:1000/{H:.0f}" role="group" aria-label="{esc(m["label"])}">{svg}' + ''.join(nodes) + '</div>\n'
            f'      <ul class="tree-list" style="--tc:{m["color"]}" aria-label="{esc(m["label"])}">' + ''.join(lis) + '</ul>')


def sok_index(cfg, files):
    """Søkeindeks for søkeboksen øverst: sider og delemner med #tagger. Bygges av de ferdige sidene."""
    label = {}
    for pg in cfg['pages']:
        if pg.get('nav'):
            label[pg['path']] = pg['nav']
    rows = []
    strip = lambda h: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h))).strip()
    for pg in cfg['pages']:
        if pg.get('noindex') or pg['path'] in ('/', '/404.html'):
            continue
        segs = [x for x in pg['path'].strip('/').split('/') if x]
        name = label.get(pg['path']) or (pg.get('crumbs') or [[pg['title']]])[-1][0]
        if segs and segs[-1] == 'oppgaver':
            name = label.get('/' + '/'.join(segs[:-1]) + '/', name) + ' – oppgaver'
        rows.append({'t': name, 'u': pg['path'], 'k': segs + ['side'], 'x': pg['description']})
        html_page = files[out_file(pg['path'])]
        for mo in re.finditer(r'<article class="card (delemne|lab-card)" id="([\w-]+)">(.*?)</article>', html_page, re.S):
            head = re.search(r'<p class="kicker">(.*?)</p>\s*<h2>(.*?)</h2>', mo.group(3), re.S)
            if not head:
                continue
            kind = 'lab' if mo.group(1) == 'lab-card' else 'delemne'
            rows.append({'t': ('Øv: ' if segs[-1] == 'oppgaver' else '') + strip(head.group(2)), 'u': pg['path'] + '#' + mo.group(2),
                         'k': segs + [kind, mo.group(2)], 'x': strip(mo.group(3))[:1200], 'p': name})
    return json.dumps(rows, ensure_ascii=False, separators=(',', ':')) + '\n'


def build():
    cfg = json.loads(read('src', 'pages.json'))
    layout = read('src', 'layout.html')
    header = read('src', 'header.html').rstrip('\n')
    footer = read('src', 'footer.html').rstrip('\n')
    favicon = read('src', 'favicon.html').rstrip('\n')
    nav_pages = [p for p in cfg['pages'] if p.get('nav')]
    sitenav = '<nav class="site-nav" aria-label="Sider">\n' + '\n'.join(
        f'        <a href="{p["path"]}">{esc(p["nav"])}</a>' for p in nav_pages) + '\n      </nav>'
    footer = footer.replace('{{sitenav}}', sitenav)
    tops = [p for p in cfg['pages'] if p.get('topnav')]
    def topnav(page):
        out = []
        cr = page.get('crumbs') or []
        if page['path'] != '/' and not page.get('noindex'):
            if len(cr) >= 2:
                href, label = cr[-2][1], cr[-2][0]
            else:
                href, label = '/', 'forsiden'
            out.append(f'<a class="btn btn-secondary btn-sm back" href="{href}">← Tilbake til {esc(label)}</a>')
        for t in tops:
            cur = page['path'] == t['path'] or (t['path'] != '/' and page['path'].startswith(t['path']))
            cls = 'btn btn-primary btn-sm' if cur else 'btn btn-soft btn-sm'
            out.append(f'<a class="{cls}" href="{t["path"]}"' + (' aria-current="page"' if cur else '') + f'>{esc(t["topnav"])}</a>')
        out.append('<a class="btn btn-soft btn-sm naturfag-link" href="https://naturfag.sandvold.as/">Naturfag ↗</a>')
        return '<nav class="topnav" aria-label="Hovedmeny">' + ''.join(out) + '</nav>'
    files = {}
    css_v, core_v, sok_v = ver('assets/site.css'), ver('assets/core.js'), ver('assets/sok.js')
    for page in cfg['pages']:
        body = read('src', 'pages', page['body'] + '.html').rstrip('\n')
        import re as _re
        body = _re.sub(r'\{\{map:(\w+)\}\}', lambda mo: tree_map(mo.group(1)), body)
        body = _re.sub(r'\{\{lab:([\w-]+)\}\}', lambda mo: read('src', 'labs', mo.group(1) + '.html').rstrip('\n'), body)
        styles = ''.join(f'  <link rel="stylesheet" href="/assets/{n}.css?v={ver(f"assets/{n}.css")}">\n' for n in page.get('styles', []))
        scripts = ''.join(f'  <script src="/assets/{n}.js?v={ver(f"assets/{n}.js")}"></script>\n' for n in page.get('scripts', []))
        legacy = ''
        if page.get('legacy'):
            legacy = ('  <script>/* Gamle lenker fra enkeltsideversjonen (gamle #-ankre) sendes til riktig side */\n'
                      '  (function(){var m=' + json.dumps(cfg['legacy_hashes'], ensure_ascii=False) + ';\n'
                      '  function go(){var h=location.hash.replace("#","");if(m[h])location.replace(m[h]);}go();addEventListener("hashchange",go);})();</script>\n')
        url = cfg['site'] + page['path']
        repl = {
            'title': esc(page['title']), 'description': esc(page['description']), 'url': url,
            'og_title': esc(page.get('og_title', page['title'])), 'site_name': esc(cfg['name']),
            'robots': '<meta name="robots" content="noindex,follow">\n  ' if page.get('noindex') else '',
            'favicon': favicon.strip(), 'css_v': css_v, 'core_v': core_v, 'sok_v': sok_v, 'styles': styles, 'jsonld': jsonld(cfg, page),
            'header': header.replace('{{topnav}}', topnav(page)), 'crumbs': crumbs_html(page), 'body': body, 'footer': footer,
            'scripts': scripts, 'legacy': legacy,
        }
        out = layout
        for k, v in repl.items():
            out = out.replace('{{' + k + '}}', v)
        base = cfg.get('base', '')
        if base:  # prosjektside på github.io/<repo>/: alle rot-stier får prefiks
            out = re.sub(r'(href|src)="/(?!/)', lambda mo: f'{mo.group(1)}="{base}/', out)
        assert '{{' not in out.replace('{{sitenav}}', ''), f'Ubrukt plassholder i {page["path"]}'
        files[out_file(page['path'])] = out
    files['assets/sok.json'] = sok_index(cfg, files)
    today = datetime.date.today().isoformat()
    urls = ''.join(
        f'  <url>\n    <loc>{cfg["site"]}{p["path"]}</loc>\n    <lastmod>{p.get("lastmod", today)}</lastmod>\n'
        f'    <changefreq>{p.get("changefreq", "monthly")}</changefreq>\n    <priority>{p.get("priority", "0.5")}</priority>\n  </url>\n'
        for p in cfg['pages'] if p.get('sitemap', True) and not p.get('noindex'))
    files['sitemap.xml'] = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + '</urlset>\n'
    return files


def strip_lastmod(s):
    import re
    return re.sub(r'<lastmod>[^<]*</lastmod>', '', s)


def main():
    files = build()
    check = '--check' in sys.argv
    bad = []
    for rel, content in files.items():
        full = os.path.join(ROOT, rel)
        if check:
            cur = open(full, encoding='utf8').read() if os.path.exists(full) else None
            same = cur is not None and (strip_lastmod(cur) == strip_lastmod(content) if rel == 'sitemap.xml' else cur == content)
            if not same:
                bad.append(rel)
        else:
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, 'w', encoding='utf8') as f:
                f.write(content)
            print('skrev', rel)
    if check:
        if bad:
            print('Ikke oppdatert (kjør python3 scripts/build.py):', ', '.join(bad)); sys.exit(1)
        print('Alle sider er oppdatert.')


if __name__ == '__main__':
    main()
