import os, sys, re, html, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from gen3 import RE, AL
import tasks as TK
import hard as HD
import regler

OUT = os.path.join(ROOT, "src", "pages")
# Fasiten skal aldri ligge i repoet (nettstedet er offentlig).
FASIT = os.environ.get("MATTE_FASIT", os.path.join(os.path.dirname(ROOT), "matte-fasit.json"))
SEED = 2026
EXTRA_SEEDS = [101, 202, 303]

def H(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"~([^~]+)~", r"<s>\1</s>", s)
    s = re.sub(r"\^(-?\d+|[a-z])", lambda m: "<sup>" + m[1].replace("-", "−") + "</sup>", s)
    s = re.sub(r"√\[([^\]]+)\]", r'√<span class="rad">\1</span>', s)
    s = re.sub(r"\{([^{}|]+)\|([^{}|]+)\}", r'<span class="frac"><span>\1</span><span>\2</span></span>', s)
    return s

NIV = [("lav", "Lav", "Ferdighetstrening. Bruk reglene fra eksemplene."),
       ("middels", "Middels", "Anvendelse. Flere steg og tekstoppgaver."),
       ("hoy", "Høy", "Utfordring. Vanskeligere oppgaver, slik som på prøver og tentamen.")]

def levels(seed):
    base = TK.build_all(seed); hard = HD.hard_all(seed)
    out = {}
    for k, b in base.items():
        O = b["oppgaver"]
        out[k] = dict(lav=O[:2], middels=O[2:], hoy=[b["utfordring"]] + hard[k], raske=b["raske"])
        for n in ("lav", "middels", "hoy"):
            for o in out[k][n]: o["tittel"] = regler.titler(o["tittel"])
    return out

TASKS = levels(SEED)

def texts(o): return [p["text"] + "|" + (p.get("code") or "") for p in o["deler"]]
def count(L): return sum(len(o["deler"]) for n, _, _ in NIV for o in L[n])

def part_html(p):
    out = H(p["text"]) if p["text"] else ""
    if p.get("code"):
        out += f'<pre class="kode"><code>{html.escape(p["code"])}</code></pre>'
    return f"<li>{out}</li>"

def level_html(L, start=1, heading="h3"):
    """Tre nivåer med oppgaver. Nummereringen fortsetter gjennom nivåene."""
    o = []; k = start
    for key, name, desc in NIV:
        if not L[key]: continue
        o.append(f'  <section class="nivaa nivaa-{key}" data-nivaa="{key}"><{heading} class="nivaa-h"><span class="chip {key}">{name}</span> {desc}</{heading}>')
        o.append(f'    <ol class="oppg-liste" start="{k}">')
        for opp in L[key]:
            if opp["tittel"] == "Utfordring":
                o.append(f'      <li class="utfordring"><p class="o-tittel"><b>Utfordring.</b></p><ol class="deler">' + "".join(part_html(p) for p in opp["deler"]) + '</ol></li>')
            else:
                o.append(f'      <li><p class="o-tittel">{H(opp["tittel"])}</p><ol class="deler">' + "".join(part_html(p) for p in opp["deler"]) + '</ol></li>')
            k += 1
        o.append('    </ol>'); o.append('  </section>')
    return "\n".join(o)

def tasks_html(did, key):
    L = TASKS[did]
    o = [f'  <details class="curriculum-details oppgaver"><summary>Oppgaver ({count(L)}). Lav, middels og høy</summary>', '    <div class="oppg-boks">', level_html(L), '    </div>',
         f'    <p class="flere"><a class="btn btn-primary btn-sm" href="/8-trinn/{key}/oppgaver/#{did}">Flere oppgaver på øvesiden →</a></p>', '  </details>']
    return "\n".join(o)

def raske_html(did):
    T = TASKS[did]; o = ['  <div class="raske"><p class="kicker">Raske oppgaver. Skriv svaret selv</p>']
    for k, r in enumerate(T["raske"], 1):
        code = f'<pre class="kode"><code>{html.escape(r["code"])}</code></pre>' if r.get("code") else ""
        alts = "|".join(r["alts"]) if r.get("alts") else ""
        o.append(f'    <form class="oppg" data-task="sjekk_{did}_{k}" data-type="{r["type"]}" data-ans="{html.escape(r["ans"], quote=True)}" data-alts="{html.escape(alts, quote=True)}" data-opts="{r["opts"]}" novalidate>\n'
                 f'      <div class="q">{H(r["q"])}</div>{code}\n'
                 f'      <div class="row"><input type="text" name="svar" autocomplete="off" placeholder="Skriv svaret her" aria-label="Svar på rask oppgave {k}"><button type="submit" class="btn btn-primary btn-sm">Sjekk</button></div>\n'
                 f'      <div class="feedback-box" role="status" aria-live="polite"></div>\n'
                 f'      <a class="hint" href="#{did}">Les reglene en gang til</a>\n    </form>')
    o.append('  </div>')
    return "\n".join(o)


CFG = [
 dict(key="regnerekkefolge", name="Regnerekkefølge", badge="Regnerekkefølge", h1="Regnerekkefølge <em>og regneregler</em>",
  intro="Du lærer å føre regnestykker, regne i riktig rekkefølge og regne med negative tall, potenser, røtter og brøk.", D=RE,
  goal="Bruke kommutative, assosiative og distributive egenskaper til å utvikle og kommunisere strategier for hoderegning og skriftlig regning. Regne med potenser og kvadratrøtter og forklare framgangsmåter og resultater. Beskrive og utforske faktorisering og primtallsfaktorisering og bruke det i brøkregning."),
 dict(key="algebra", name="Algebra", badge="Algebra", h1="<em>Algebra</em> på 8. trinn",
  intro="Du lærer å regne med bokstaver, trekke sammen, gange ut parenteser, faktorisere og finne mønstre.", D=AL,
  goal="Lage og forklare regneuttrykk med tall, variabler og konstanter knyttet til praktiske situasjoner. Utforske og generalisere geometriske mønstre og tallmønstre med egne ord og algebraisk. Utforske hvordan algoritmer kan skapes, testes og forbedres ved hjelp av programmering."),
]


KORT = {
 "forer": "Du lærer å skrive regnestykket først og regne steg for steg, med én linje per steg.",
 "regnerekkefolge": "Du lærer hvilken rekkefølge du regner i: parenteser først, så potens og rot, så gange og dele, og til slutt pluss og minus.",
 "negative": "Du regner med tall under null og lærer fortegnsreglene for pluss, minus, gange og dele.",
 "regneregler": "Du lærer smarte triks som gjør regningen lettere, for eksempel å bytte rekkefølge og dele opp tall.",
 "potenser": "En potens er gjentatt gange. Du lærer å gange, dele og forkorte potenser med samme grunntall.",
 "kvadratrot": "Kvadratrot er det motsatte av å opphøye i andre. Du regner med røtter og finner sidelengden i et kvadrat.",
 "primtall": "Du deler tall opp i primtall og bruker det til å finne felles faktorer og forkorte.",
 "brok": "Du forkorter, ganger, deler og legger sammen brøker. Du stryker like faktorer oppe og nede.",
 "tekst": "Du gjør en tekst om til et regnestykke, regner det ut og svarer med en setning.",
 "bokstavuttrykk": "En bokstav står for et tall. Du lager uttrykk og setter inn tall.",
 "trekke-sammen": "Du trekker sammen like ledd, for eksempel 3a + 2a = 5a.",
 "gange-dele": "Du ganger og deler med bokstaver og stryker like faktorer oppe og nede.",
 "gange-ut": "Du ganger ut parenteser, også med minus foran, og trekker sammen.",
 "faktorisere": "Du setter felles faktorer utenfor en parentes og bruker det til å forkorte.",
 "monstre": "Du finner regelen i tallrekker og figurer og skriver den med bokstaven n.",
 "programmering": "Du leser og skriver enkle algoritmer med løkker og hvis-setninger.",
}
MAPNAME = {"forer": "Føre regnestykker", "regnerekkefolge": "Regnerekkefølge", "negative": "Negative tall", "regneregler": "Regneregler", "potenser": "Potenser",
           "kvadratrot": "Kvadratrot", "primtall": "Primtall og faktorer", "brok": "Brøkregning", "tekst": "Tekstoppgaver", "bokstavuttrykk": "Bokstavuttrykk",
           "trekke-sammen": "Trekke sammen", "gange-dele": "Gange og dele", "gange-ut": "Gange ut parenteser", "faktorisere": "Faktorisere", "monstre": "Mønstre", "programmering": "Programmering"}
COL = ['#7fdcc9', '#ffb59e', '#aab4ff', '#f5d77a']

def stepblock(steps, label):
    o = [f'  <p class="kicker">{label}</p>', '  <div class="step-wrap">', '    <ol class="steps">']
    for j, (e, w) in enumerate(steps, 1):
        o.append(f'      <li><span class="n">{j}</span><span class="e">{H(e)}</span><span class="w">{H(w)}</span></li>')
    o += ['    </ol>', '    <div class="step-btns">',
          '      <button type="button" class="btn btn-soft btn-sm" data-step="prev">← Ett steg tilbake</button>',
          '      <button type="button" class="btn btn-primary btn-sm" data-step="next">Neste steg →</button>',
          '      <button type="button" class="btn btn-soft btn-sm" data-step="restart">Start på nytt</button>',
          '    </div>', '  </div>']
    return o

DELEMNE_LAB = {"gange-ut": "areal-gange-ut", "faktorisere": "areal-faktorisere"}
ETTER_LAB = {"regnerekkefolge": ("regnerekkefolge", "knekk", "Prøv selv: Knekk uttrykket")}

def delemne(d, n, key):
    o = [f'<article class="card delemne" id="{d["id"]}">',
         f'  <div><p class="kicker">Delemne {n}</p><h2>{H(d["t"])}</h2></div>',
         '  <div class="box"><b class="lbl">Regler</b><ul>' + ''.join(f'<li>{H(r)}</li>' for r in d["rules"]) + '</ul></div>']
    o += stepblock(d["steps"], "Eksempel" + (" 1" if d.get("more") else "") + ". Klikk deg gjennom ett steg om gangen")
    for label, st in d.get("more", []):
        o += stepblock(st, label)
    if d["id"] in DELEMNE_LAB:
        o.append(f'{{{{lab:{DELEMNE_LAB[d["id"]]}}}}}')
    if d["husk"]:
        o.append('  <div class="box husk"><b class="lbl">Husk</b><ul>' + ''.join(f'<li>{H(r)}</li>' for r in d["husk"]) + '</ul></div>')
    o.append(tasks_html(d["id"], key))
    o.append(raske_html(d["id"]))
    o.append('</article>')
    return '\n'.join(o)

def oversikt(cfg):
    """Kart med delemnene til venstre og kort gjennomgang til høyre. Hele gjennomgangen ligger under."""
    D = cfg["D"]; key = cfg["key"]; n = len(D)
    W, Hh = 1000, 700; cx, cy = 500, 350
    rx, ry = (385, 275) if n > 7 else (372, 262)
    nodes = [f'<div class="tn center" style="--tc:{COL[0]};left:{cx / 10:.2f}%;top:{cy / Hh * 100:.2f}%;width:24%"><b>{H(cfg["name"])}</b><small>8. trinn</small></div>']
    paths = []; boxes = [("midten", cx, cy, 120, 34)]
    for i, d in enumerate(D):
        a = math.radians(-90 + 180 / n + i * 360 / n)
        x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
        col = COL[i % 4]
        paths.append(f'<path style="--tc:{col}" d="M{cx},{cy} L{x:.0f},{y:.0f}"/>')
        sel = ' aria-selected="true"' if i == 0 else ' aria-selected="false"'
        nodes.append(f'<button type="button" class="tn leaf" role="tab" data-panel="p-{d["id"]}"{sel} style="--tc:{col};left:{x / 10:.2f}%;top:{y / Hh * 100:.2f}%;width:21%">{i + 1}. {H(MAPNAME[d["id"]])}</button>')
        boxes.append((d["id"], x, y, 105, 30))
    for a_i, a in enumerate(boxes):
        assert 0 <= a[1] - a[3] and a[1] + a[3] <= W and 0 <= a[2] - a[4] and a[2] + a[4] <= Hh, f"utenfor: {a[0]}"
        for b in boxes[a_i + 1:]:
            assert not (abs(a[1] - b[1]) < a[3] + b[3] and abs(a[2] - b[2]) < a[4] + b[4]), f"overlapp: {a[0]} {b[0]}"
    kart = (f'<div class="ov-kart" role="tablist" aria-label="Delemner i {cfg["name"].lower()}">'
            f'<svg viewBox="0 0 {W} {Hh}" preserveAspectRatio="none" aria-hidden="true">' + "".join(paths) + '</svg>' + "".join(nodes) + '</div>')
    panels = []
    for i, d in enumerate(D):
        rules = d["rules"][:4]
        husk = f'<div class="box husk"><b class="lbl">Pass på</b><p>{H(d["husk"][0])}</p></div>' if d["husk"] else ""
        panels.append(
            f'<article class="ov-panel" id="p-{d["id"]}" role="tabpanel"{"" if i == 0 else " hidden"}>'
            f'<div class="ov-top"><span class="badge">Delemne {i + 1}</span><span class="ov-n">{len(D)} delemner</span></div>'
            f'<p class="ov-title">{H(d["t"])}</p><p class="ov-kort">{H(KORT[d["id"]])}</p>'
            '<ul class="ov-list">' + "".join(f"<li>{H(r)}</li>" for r in rules) + '</ul>' + husk +
            f'<div class="ov-btns"><a class="btn btn-primary" href="#{d["id"]}">Se hele gjennomgangen ↓</a>'
            f'<a class="btn btn-soft" href="/8-trinn/{key}/oppgaver/#{d["id"]}">Øv på delemnet →</a></div></article>')
    return f'<div class="oversikt">{kart}<div class="ov-panels">' + "".join(panels) + '</div></div>'

def page(cfg):
    D = cfg["D"]; key = cfg["key"]
    etter = ETTER_LAB.get(key)
    nav_parts = []
    art_parts = []
    for i, d in enumerate(D, 1):
        nav_parts.append(f'<a class="btn btn-soft btn-sm" href="#{d["id"]}">{H(d["t"])}</a>')
        art_parts.append(delemne(d, i, key))
        if etter and d["id"] == etter[0]:
            nav_parts.append(f'<a class="btn btn-soft btn-sm" href="#{etter[1]}">{H(etter[2])}</a>')
            art_parts.append(f'{{{{lab:{etter[1]}}}}}')
    nav = ''.join(nav_parts)
    arts = '\n\n      '.join(art_parts)
    return f'''    <section class="theme-page" id="tema" aria-labelledby="{key}-head">
      <div class="brand-row" style="justify-content: space-between;">
        <div>
          <span class="badge">8. trinn · {cfg["badge"]}</span>
          <h1 class="page-h" id="{key}-head">{cfg["h1"]}</h1>
          <p class="leseklart">{cfg["intro"]}</p>
        </div>
        <div class="brand-row"><a class="btn btn-primary btn-sm" href="/8-trinn/{key}/oppgaver/">Alle oppgaver</a><a class="btn btn-soft btn-sm" href="/8-trinn/">Til 8. trinn</a></div>
      </div>
      {oversikt(cfg)}
      <div class="box"><b class="lbl">Slik bruker du siden</b><ol style="margin:0;padding-left:1.2em;line-height:1.7"><li>Velg et delemne i kartet og les den korte gjennomgangen.</li><li>Les reglene lenger ned, og klikk deg gjennom eksemplene, ett steg om gangen.</li><li>Regn oppgavene i kladdeboka. Velg nivå: lav, middels eller høy.</li><li>Sjekk deg selv med de raske oppgavene. Du får 10 XP for hver riktige, bare første gang.</li></ol></div>
      <nav class="nav-pills" aria-label="Delemner">{nav}</nav>

      {arts}

      <details class="curriculum-details"><summary>{cfg["name"]} – kompetansemål (MAT01-06)</summary>{cfg["goal"]}</details>
    </section>
'''

# ---------------------------------------------------------------- øveside
def ovelse_levels(did, seen):
    """Nye oppgaver til øvesiden fra tre andre serier. Ingen oppgave gjentas fra temasiden eller fra hverandre."""
    out = dict(lav=[], middels=[], hoy=[])
    for sd in EXTRA_SEEDS:
        L = EXTRA[sd][did]
        for key in ("lav", "middels", "hoy"):
            for opp in L[key]:
                if opp["tittel"] == "Utfordring": continue
                tx = texts(opp)
                if any(t in seen for t in tx): continue
                seen.update(tx); out[key].append(opp)
    return out

def ovelse_page(cfg, fasit):
    D = cfg["D"]; key = cfg["key"]
    nav = ''.join(f'<a class="btn btn-soft btn-sm" href="#{d["id"]}">{H(MAPNAME[d["id"]])}</a>' for d in D)
    arts = []; total = 0
    for i, d in enumerate(D, 1):
        did = d["id"]
        seen = set(t for k in ("lav", "middels", "hoy") for o in TASKS[did][k] for t in texts(o))
        L = ovelse_levels(did, seen)
        PUBLISERT.setdefault("ovelse-" + key, {})[did] = L
        total += count(L)
        fasit.setdefault(did, {})["ovelse"] = {k: [{"tittel": o["tittel"], "deler": [{"tekst": p["text"], "svar": p["ans"]} for p in o["deler"]]} for o in L[k]] for k in L}
        arts.append(f'<article class="card delemne" id="{did}">\n  <div><p class="kicker">Delemne {i} · {count(L)} deloppgaver</p><h2>{H(d["t"])}</h2></div>\n'
                    f'  <p class="leseklart">{H(KORT[did])} <a href="/8-trinn/{key}/#{did}">Les gjennomgangen</a>.</p>\n' + level_html(L, 1) + '\n</article>')
    body = '\n\n      '.join(arts)
    return f'''    <section class="theme-page ovelse" id="tema" data-filter="alle" aria-labelledby="{key}-ovelse-head">
      <div class="brand-row" style="justify-content: space-between;">
        <div>
          <span class="badge">8. trinn · {cfg["badge"]} · Øveside</span>
          <h1 class="page-h" id="{key}-ovelse-head">Oppgaver i <em>{cfg["name"].lower()}</em></h1>
          <p class="leseklart">Her er mange oppgaver til alle delemnene. Velg nivå. Lav er ferdighetstrening, middels er anvendelse, og høy er vanskelige oppgaver som på prøver. Regn i kladdeboka.</p>
        </div>
        <a class="btn btn-soft btn-sm" href="/8-trinn/{key}/">Til gjennomgangen</a>
      </div>
      <div class="filter" role="group" aria-label="Velg nivå"><span class="kicker">Vis nivå</span>
        <button type="button" class="btn btn-primary btn-sm" data-filter="alle" aria-pressed="true">Alle</button>
        <button type="button" class="btn btn-soft btn-sm" data-filter="lav" aria-pressed="false">Lav</button>
        <button type="button" class="btn btn-soft btn-sm" data-filter="middels" aria-pressed="false">Middels</button>
        <button type="button" class="btn btn-soft btn-sm" data-filter="hoy" aria-pressed="false">Høy</button></div>
      <nav class="nav-pills" aria-label="Delemner">{nav}</nav>

      {body}
    </section>
''', total

EXTRA = {sd: levels(sd) for sd in EXTRA_SEEDS}
PUBLISERT = {}

def dump_fasit(fasit):
    for did, L in TASKS.items():
        fasit.setdefault(did, {})["tema"] = {k: [{"tittel": o["tittel"], "deler": [{"tekst": p["text"], "svar": p["ans"]} for p in o["deler"]]} for o in L[k]] for k in ("lav", "middels", "hoy")}
        fasit[did]["raske"] = L["raske"]
    json.dump(fasit, open(FASIT, "w", encoding="utf8"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    fasit = {}
    for c in CFG:
        open(f"{OUT}/{c['key']}.html", "w", encoding="utf8").write(page(c))
        html_, total = ovelse_page(c, fasit)
        open(f"{OUT}/{c['key']}-oppgaver.html", "w", encoding="utf8").write(html_)
        print(c["key"], "øveside:", total, "deloppgaver")
    dump_fasit(fasit)
    grupper = [("tema", TASKS)] + [(n, L) for n, L in PUBLISERT.items()]
    feil, adv = regler.sjekk_alle(grupper)
    f2, tall = regler.sjekk_regning(grupper)
    feil += f2
    print(f"Regnekontroll: {tall['sjekket']} deloppgaver regnet på nytt uavhengig, {tall['hoppet']} hoppet over (tekst, forklaringer, åpne svar)")
    for a in adv: print("ADVARSEL", a)
    if feil:
        for f in feil[:40]: print("FEIL", f)
        sys.exit(f"{len(feil)} regelbrudd i oppgavene")
    print("ok, regler holdt")
