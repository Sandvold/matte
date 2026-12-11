#!/usr/bin/env python3
"""Kvalitetssjekk av hele nettstedet. Kjør etter hver endring, før commit.

    python3 scripts/check.py              # statiske sjekker (ingen nettleser nødvendig)
    python3 scripts/check.py --browser    # i tillegg: åpner alle sider i Chromium (Playwright), 1280 og 390 px
    python3 scripts/check.py --browser --shots /sti/til/mappe   # lagre skjermbilder

Sjekker: sidene finnes og er bygget (build --check), én h1, tittel/beskrivelse/canonical, unike ID-er,
interne lenker og #-ankre treffer, sitemap = indekserbare sider, ingen gamle github.io-lenker,
og (med --browser) ingen JS-feil, ingen sideveis scrolling, dyplenker og delt XP mellom sider.
"""
import json, os, re, subprocess, sys, threading, http.server, socketserver, functools, urllib.parse
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cfg = json.load(open(os.path.join(ROOT, 'src', 'pages.json'), encoding='utf8'))
BASE = cfg.get('base', '')
errors, warns = [], []


def err(m): errors.append(m)
def warn(m): warns.append(m)


def file_for(url_path):
    p = urllib.parse.unquote(url_path.split('#')[0].split('?')[0])
    if BASE and p.startswith(BASE + '/'): p = p[len(BASE):]
    cand = os.path.join(ROOT, p.lstrip('/'))
    if p.endswith('/'): cand = os.path.join(cand, 'index.html')
    return cand if os.path.isfile(cand) else None


class P(HTMLParser):
    def __init__(self):
        super().__init__(); self.ids = []; self.links = []; self.srcs = []; self.h1 = 0; self.title = ''; self._t = False
        self.meta = {}; self.canon = None
    def handle_starttag(self, tag, a):
        a = dict(a)
        if 'id' in a: self.ids.append(a['id'])
        if tag == 'a' and a.get('href'): self.links.append(a['href'])
        if tag in ('script', 'img', 'iframe', 'audio', 'source', 'link') and (a.get('src') or a.get('href')) and tag != 'a':
            self.srcs.append(a.get('src') or a.get('href'))
        if tag == 'h1': self.h1 += 1
        if tag == 'title': self._t = True
        if tag == 'meta' and a.get('name'): self.meta[a['name']] = a.get('content', '')
        if tag == 'link' and a.get('rel') == 'canonical': self.canon = a.get('href')
    def handle_endtag(self, tag):
        if tag == 'title': self._t = False
    def handle_data(self, d):
        if self._t: self.title += d


def parse(path):
    p = P(); p.feed(open(path, encoding='utf8').read()); return p


def static():
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', 'build.py'), '--check'], capture_output=True, text=True)
    if r.returncode: err('build --check: ' + r.stdout.strip())
    parsed, titles, descs = {}, {}, {}
    for pg in cfg['pages']:
        f = file_for(pg['path'])
        if not f: err(f'Mangler fil for {pg["path"]}'); continue
        d = parse(f); parsed[pg['path']] = d
        if d.h1 != 1: err(f'{pg["path"]}: {d.h1} stk h1 (skal være 1)')
        if not (10 <= len(d.title) <= 75): warn(f'{pg["path"]}: tittel {len(d.title)} tegn')
        ml = len(d.meta.get('description', ''))
        if not (60 <= ml <= 170): warn(f'{pg["path"]}: beskrivelse {ml} tegn (ønsket 60–170)')
        if d.canon != cfg['site'] + pg['path']: err(f'{pg["path"]}: canonical er {d.canon}')
        if len(d.ids) != len(set(d.ids)): err(f'{pg["path"]}: dobbelte id-er: ' + ', '.join(sorted({i for i in d.ids if d.ids.count(i) > 1})))
        titles.setdefault(d.title, []).append(pg['path']); descs.setdefault(d.meta.get('description'), []).append(pg['path'])
        txt = open(f, encoding='utf8').read()
        if not BASE and 'sandvold.github.io/matte' in txt: err(f'{pg["path"]}: gammel github.io-lenke')
        if re.search(r'(src|href)="(assets)/', txt): err(f'{pg["path"]}: relativ ressursbane (bruk /assets/…)')
    for k, v in list(titles.items()) + list(descs.items()):
        if len(v) > 1: err('Samme tittel/beskrivelse på: ' + ', '.join(v))
    for path, d in parsed.items():
        for href in d.links + d.srcs:
            if re.match(r'(https?:|mailto:|tel:|data:|//|javascript:)', href): continue
            if href == '#': continue
            if href.startswith('#'):
                if href[1:] not in d.ids: err(f'{path}: dødt anker {href}')
                continue
            tgt, _, frag = href.partition('#')
            tgt = tgt.split('?')[0]
            f = file_for(tgt)
            if not f: err(f'{path}: lenke til {href} treffer ingen fil'); continue
            if frag and f.endswith('.html'):
                if frag not in parse(f).ids: err(f'{path}: {href} – ankeret finnes ikke på målsiden')
    sm = open(os.path.join(ROOT, 'sitemap.xml'), encoding='utf8').read()
    in_sm = set(re.findall(r'<loc>([^<]+)</loc>', sm))
    want = {cfg['site'] + p['path'] for p in cfg['pages'] if p.get('sitemap', True) and not p.get('noindex')}
    if in_sm != want: err(f'sitemap avviker: {sorted(in_sm ^ want)}')
    # js-filer har gyldig syntaks (node)
    for js in ('core', 'matte'):
        r = subprocess.run(['node', '--check', os.path.join(ROOT, 'assets', js + '.js')], capture_output=True, text=True)
        if r.returncode: err(f'assets/{js}.js: {r.stderr.strip()[:300]}')


def browser(shots):
    from playwright.sync_api import sync_playwright
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
        def translate_path(self, path):
            if BASE and path.startswith(BASE):
                path = path[len(BASE):] or '/'
            return super().translate_path(path)
    class S(socketserver.TCPServer):
        def handle_error(self, *a): pass
    srv = S(('127.0.0.1', 0), functools.partial(Q, directory=ROOT)); port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{port}{BASE}'
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for w in (1280, 390):
            for pg in cfg['pages']:
                ctx = b.new_context(viewport={'width': w, 'height': 900}); page = ctx.new_page(); msgs = []
                page.on('pageerror', lambda e, m=msgs: m.append(str(e)))
                page.on('console', lambda c, m=msgs: m.append(c.text) if c.type == 'error' and 'ERR_' not in c.text and 'Failed to load resource' not in c.text else None)
                page.route(re.compile(r'^https?://(?!127\.0\.0\.1)'), lambda r: r.abort())
                page.goto(base + pg['path'], wait_until='load'); page.wait_for_timeout(500)
                if msgs: err(f'{pg["path"]} @{w}: JS-feil: {msgs[:3]}')
                sw = page.evaluate('document.documentElement.scrollWidth')
                if sw > w + 1: err(f'{pg["path"]} @{w}: sideveis scrolling (scrollWidth {sw})')
                if shots:
                    os.makedirs(shots, exist_ok=True)
                    page.screenshot(path=os.path.join(shots, (pg['path'].strip('/').replace('/', '_') or 'hjem') + f'_{w}.png'), full_page=False)
                ctx.close()
        P = lambda: b.new_context(viewport={'width': 1280, 'height': 900})
        # steg for steg: Neste steg viser steg 2, Start på nytt går tilbake
        ctx = P(); page = ctx.new_page(); page.route(re.compile(r'^https?://(?!127\.0\.0\.1)'), lambda r: r.abort())
        page.goto(base + '/8-trinn/algebra/#bokstavuttrykk', wait_until='load'); page.wait_for_timeout(500)
        vis = lambda: page.evaluate("document.querySelectorAll('#bokstavuttrykk ol.steps li:not(.hid)').length")
        if vis() != 1: err(f'Steg-for-steg: forventet 1 synlig steg, fant {vis()}')
        page.click('#bokstavuttrykk [data-step=next]')
        if vis() != 2: err(f'Neste steg viste ikke steg 2 (synlige: {vis()})')
        page.click('#bokstavuttrykk [data-step=restart]')
        if vis() != 1: err('Start på nytt gikk ikke tilbake til steg 1')
        # raske oppgaver: feil svar gir ingen XP, riktig gir 10 XP bare én gang
        page.goto(base + '/8-trinn/regnerekkefolge/', wait_until='load'); page.wait_for_timeout(400)
        f1 = "form.oppg:nth-of-type(1)"
        f1 = "form[data-task='sjekk_forer_1']"
        ans = page.evaluate("document.querySelector('form.oppg').getAttribute('data-ans')").replace('\u2212', '-')
        page.fill(f1 + ' input', '12345'); page.click(f1 + ' button')
        if page.evaluate("document.getElementById('hud-xp').textContent") != '0': err('Feil svar ga XP')
        page.fill(f1 + ' input', ans); page.click(f1 + ' button')
        page.fill(f1 + ' input', ans); page.click(f1 + ' button')
        xp = page.evaluate("document.getElementById('hud-xp').textContent")
        if xp != '10': err(f'Riktig svar skulle gi 10 XP bare én gang (fikk {xp})')
        # XP deles mellom sider
        page.goto(base + '/', wait_until='load'); page.wait_for_timeout(300)
        xp = page.evaluate("document.getElementById('hud-xp').textContent")
        if xp != '10': err(f'XP ble ikke delt mellom sider (hovedside viser {xp})')
        ctx.close()
        # sjekker-funksjonen: likeverdige svar godtas
        ctx = P(); page = ctx.new_page(); page.goto(base + '/8-trinn/algebra/', wait_until='load')
        cases = [({'type':'num','ans':'8'},'8,0','ok'),({'type':'num','ans':'\u22122'},'-2','ok'),({'type':'frac','ans':'4/9'},'4/9','ok'),({'type':'frac','ans':'4/9'},'8/18','short'),
                 ({'type':'alt','alts':['4(2a+3)']},'4(2a + 3)','ok'),({'type':'primfaktorer','ans':'2^2 \u00b7 3 \u00b7 7'},'2*2*3*7','ok'),({'type':'primfaktorer','ans':'2^2 \u00b7 3 \u00b7 7'},'7 \u00b7 3 \u00b7 4','no'),
                 ({'type':'expr','ans':'3a + 4b','opts':{'noParen':True,'maxTerms':2}},'4b+3a','ok'),({'type':'expr','ans':'3a + 4b','opts':{'noParen':True,'maxTerms':2}},'5a+3b-2a+b','struct'),
                 ({'type':'expr','ans':'3a + 4b','opts':{}},'3a+5b','no'),({'type':'expr','ans':'\u22124bx + x^2','opts':{}},'x^2-4xb','ok')]
        for tt, raw, want in cases:
            got = page.evaluate("([t, r]) => window.matte.checkAns(t, r)", [tt, raw])
            if got != want: err(f'checkAns({tt}, {raw!r}) ga {got}, ventet {want}')
        # alle raske oppgaver: det oppgitte svaret må godtas av sjekkeren
        for pth in ('/8-trinn/regnerekkefolge/', '/8-trinn/algebra/'):
            page.goto(base + pth, wait_until='load'); page.wait_for_timeout(300)
            bad = page.evaluate("""() => Array.from(document.querySelectorAll('form.oppg')).filter(f => {
                const alts = f.getAttribute('data-alts'), o = {};
                (f.getAttribute('data-opts') || '').split(',').forEach(x => { if (x) { const kv = x.split('='); o[kv[0]] = kv.length > 1 ? Number(kv[1]) : true; } });
                const t = { type: f.getAttribute('data-type'), ans: f.getAttribute('data-ans'), alts: alts ? alts.split('|') : null, opts: o };
                return window.matte.checkAns(t, t.ans) !== 'ok'; }).map(f => f.getAttribute('data-task'))""")
            if bad: err(f'{pth}: egne fasitsvar godtas ikke: {bad}')
        # oversikten på temasiden: velg delemne i kartet
        page.goto(base + '/8-trinn/regnerekkefolge/', wait_until='load'); page.wait_for_timeout(300)
        page.click(".ov-kart button[data-panel=p-potenser]")
        if page.is_visible('#p-forer'): err('Oversikten viser fortsatt første delemne etter klikk')
        if not page.is_visible('#p-potenser'): err('Oversikten viser ikke valgt delemne')
        # øvesiden: nivåfilter og lenker
        page.goto(base + '/8-trinn/regnerekkefolge/oppgaver/', wait_until='load'); page.wait_for_timeout(300)
        n_all = page.evaluate("Array.from(document.querySelectorAll('.nivaa')).filter(e => e.offsetParent !== null).length")
        page.click("[data-filter=hoy]")
        n_hoy = page.evaluate("Array.from(document.querySelectorAll('.nivaa')).filter(e => e.offsetParent !== null).length")
        if not (n_hoy and n_hoy < n_all): err(f'Nivåfilteret virker ikke ({n_all} -> {n_hoy})')
        if page.evaluate("Array.from(document.querySelectorAll('.nivaa')).some(e => e.offsetParent !== null && !e.classList.contains('nivaa-hoy'))"): err('Filter høy viser andre nivåer')
        # tankekartet på 8. trinn: zoom inn og ut
        page.goto(base + '/8-trinn/', wait_until='load'); page.wait_for_timeout(300)
        page.click('a.topic[data-cx="262"][data-cy="205"]'); page.wait_for_timeout(700)
        if not page.evaluate("document.querySelector('.tree-map.corners').classList.contains('zoomed')"): err('Zoom inn virket ikke')
        if not page.is_visible('.zoom-out'): err('Zoom ut-knappen vises ikke når kartet er zoomet')
        page.click('.zoom-out'); page.wait_for_timeout(700)
        if page.evaluate("document.querySelector('.tree-map.corners').classList.contains('zoomed')"): err('Zoom ut virket ikke')
        if page.is_visible('.zoom-out'): err('Zoom ut-knappen vises uten zoom')
        ctx.close()
        b.close()
    srv.shutdown()


if __name__ == '__main__':
    static()
    if '--browser' in sys.argv:
        shots = sys.argv[sys.argv.index('--shots') + 1] if '--shots' in sys.argv else None
        browser(shots)
    for w in warns: print('ADVARSEL', w)
    for e in errors: print('FEIL', e)
    print('OK – ingen feil' if not errors else f'{len(errors)} feil'); sys.exit(1 if errors else 0)
