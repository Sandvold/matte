"""Figurer og markering til steg-for-steg-eksemplene. Alt er vanlig HTML/SVG uten eksterne filer.

Markup i tekst (H): ^2 potens, √[x] rot, {a|b} brøk, ~x~ stryking, ⟦k:tekst⟧ farge (k = o, g, b, p, r) og ⟦u:tekst⟧ for to streker under svaret.
"""
import re, html, itertools

KEYS = "ogbpr"
_id = itertools.count(1)


def H(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"~([^~]+)~", r"<s>\1</s>", s)
    s = re.sub(r"\^(-?\d+|[a-z])", lambda m: "<sup>" + m[1].replace("-", "−") + "</sup>", s)
    s = re.sub(r"√\[([^\]]+)\]", r'√<span class="rad">\1</span>', s)
    s = re.sub(r"\{([^{}|]+)\|([^{}|]+)\}", r'<span class="frac"><span>\1</span><span>\2</span></span>', s)
    s = re.sub(r"⟦([ogbprus]):(.*?)⟧", lambda m: f'<span class="c-{m[1]}">{m[2]}</span>', s)
    return s


def _alt(s):
    return html.escape(s, quote=True)


# ------------------------------------------------------------------ HTML-figurer
def klammer(inner, label, k="o"):
    """Uttrykk med en farget strek under og en liten tekst under streken."""
    return f'<span class="kl c-{k}"><span class="ki">{H(inner)}</span><span class="kb">{H(label)}</span></span>'


def ledd(parts):
    """parts = [(tegn, uttrykk), …]. Viser hvert ledd i en egen farget boks med navn."""
    o = ['<div class="ledd" role="img" aria-label="Regnestykket delt i ledd">']
    for i, (tegn, e) in enumerate(parts):
        k = KEYS[i % 4]
        if i:
            o.append(f'<span class="ls">{tegn}</span>')
        o.append(f'<span class="lch b-{k}"><span class="le">{H(e)}</span><span class="ll">ledd {i + 1}</span></span>')
    o.append("</div>")
    return "".join(o)


def grupper(grp):
    """grp = [(farge, [ledd…], sum), …]. Like ledd samles i hver sin boks."""
    o = ['<div class="grupper">']
    for k, terms, res in grp:
        chips = "".join(f'<span class="chip b-{k}">{H(t)}</span>' for t in terms)
        o.append(f'<div class="gr b-{k}"><div class="chips">{chips}</div><div class="res">= {H(res)}</div></div>')
    o.append("</div>")
    return "".join(o)


def kort(par):
    """par = [(tekst, uttrykk), …] som små kort: ord → uttrykk."""
    o = ['<div class="kort">']
    for a, b in par:
        o.append(f'<div class="kt"><span class="ka">{H(a)}</span><span class="kp">→</span><span class="kb2">{H(b)}</span></div>')
    o.append("</div>")
    return "".join(o)


def tabell(head, rad, vis_navn=None):
    o = ['<div class="vtab"><table>']
    o.append("<tr>" + "".join(f'<th>{H(h)}</th>' for h in head) + "</tr>")
    for r in rad:
        o.append("<tr>" + "".join(f"<td>{H(c)}</td>" for c in r) + "</tr>")
    o.append("</table></div>")
    return "".join(o)


def feilriktig(feil, riktig):
    return ('<div class="fr"><div class="frf"><b>Feil</b><span>' + H(feil) + '</span></div>'
            '<div class="frr"><b>Riktig</b><span>' + H(riktig) + '</span></div></div>')


def fortegn():
    t = [("(+) · (+)", "+", "g"), ("(−) · (−)", "+", "g"), ("(+) · (−)", "−", "r"), ("(−) · (+)", "−", "r")]
    o = ['<div class="fortegn" role="img" aria-label="Fortegnsregler for gange og dele">']
    for a, s, k in t:
        o.append(f'<div class="ft b-{k}"><span>{a}</span><b class="c-{k}">= {s}</b></div>')
    o.append("</div>")
    return "".join(o)


def trapp():
    rader = [("1", "Parentes, brøkstrek og rottegn", "Regn ut det som står inni, først.", "o"),
             ("2", "Potenser", "Opphøy i eksponenten.", "g"),
             ("3", "Gange og dele", "Fra venstre mot høyre.", "b"),
             ("4", "Pluss og minus", "Fra venstre mot høyre.", "p")]
    o = ['<div class="trapp" role="img" aria-label="Regnerekkefølge i fire trinn, fra parentes til pluss og minus">']
    for i, (n, t, s, k) in enumerate(rader):
        o.append(f'<div class="tr b-{k}" style="margin-left:{i * 1.2}rem"><span class="tn c-{k}">{n}</span><span><b>{t}</b> <small>{s}</small></span></div>')
    o.append("</div>")
    return "".join(o)


def pot(base, n):
    ts = " · ".join([str(base)] * n)
    return klammer(ts, f"{n} like tall, så {base}^{n}", "o")


def potensrekke(base=2, fra=4, til=-3):
    from fractions import Fraction
    o = ['<div class="prekke" role="img" aria-label="Potensrekke som viser at eksponent 0 gir 1">']
    for e in range(fra, til - 1, -1):
        v = Fraction(base) ** e
        vs = str(v.numerator) if v.denominator == 1 else f"{{{v.numerator}|{v.denominator}}}"
        k = "g" if e == 0 else ("p" if e < 0 else "b")
        if e != fra:
            o.append(f'<span class="pd">:{base}</span>')
        o.append(f'<span class="pb b-{k}"><span class="pe">{base}<sup>{str(e).replace("-", "−")}</sup></span><span class="pv">{H(vs)}</span></span>')
    o.append("</div>")
    return "".join(o)


def snu(par):
    """par = [(før, etter), …]: fortegnene snur når det er minus foran parentesen."""
    o = ['<div class="snu" role="img" aria-label="Fortegnene snur">']
    for a, b in par:
        o.append(f'<div class="sn"><span class="chip b-b">{H(a)}</span><span class="sa">↓ snur</span><span class="chip b-r">{H(b)}</span></div>')
    o.append("</div>")
    return "".join(o)


def tallrekke(tall, steg):
    o = ['<div class="trekke" role="img" aria-label="Tallrekke">']
    for i, t in enumerate(tall):
        if i:
            o.append(f'<span class="ta">{steg} →</span>')
        o.append(f'<span class="chip b-b">{t}</span>')
    o.append("</div>")
    return "".join(o)


# ------------------------------------------------------------------ SVG-figurer
def _svg(w, h, inner, alt, defs=""):
    return (f'<svg class="vsvg" viewBox="0 0 {w} {h}" style="width:{int(w * 1.4)}px" role="img" aria-label="{_alt(alt)}" '
            f'xmlns="http://www.w3.org/2000/svg">{defs}{inner}</svg>')


def _markers(pre):
    d = ""
    for k in KEYS:
        d += (f'<marker id="{pre}{k}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
              f'<path d="M0,0 L10,5 L0,10 z" class="fl-{k}"/></marker>')
    return "<defs>" + d + "</defs>"


def tallinje(lo, hi, hopp=(), merk=(), alt="Tallinje"):
    """hopp = [(fra, til, farge, tekst)], merk = [(verdi, tekst, farge)]."""
    pre = f"m{next(_id)}"
    n = hi - lo
    u = min(44, 560 / n)
    x0 = 28
    W = int(n * u + 2 * x0)
    y = 74
    X = lambda v: x0 + (v - lo) * u
    o = [f'<line x1="{x0 - 10}" y1="{y}" x2="{W - x0 + 10}" y2="{y}" class="axis"/>']
    step = 1 if n <= 14 else 2
    for v in range(lo, hi + 1):
        big = v == 0
        o.append(f'<line x1="{X(v):.1f}" y1="{y - (7 if big else 4)}" x2="{X(v):.1f}" y2="{y + (7 if big else 4)}" class="{"axis" if big else "tick"}"/>')
        if (v - lo) % step == 0 or v == 0:
            lab = str(v).replace("-", "−")
            o.append(f'<text x="{X(v):.1f}" y="{y + 24}" text-anchor="middle" class="tl{" b" if big else ""}">{lab}</text>')
    for a, b, k, t in hopp:
        xa, xb = X(a), X(b)
        mid = (xa + xb) / 2
        o.append(f'<path d="M{xa:.1f},{y - 8} Q{mid:.1f},{y - 62} {xb:.1f},{y - 10}" class="arc st-{k}" marker-end="url(#{pre}{k})"/>')
        o.append(f'<text x="{mid:.1f}" y="{y - 46}" text-anchor="middle" class="at c-{k}">{html.escape(t)}</text>')
    for v, t, k in merk:
        o.append(f'<circle cx="{X(v):.1f}" cy="{y}" r="6.5" class="fl-{k}"/>')
        o.append(f'<text x="{X(v):.1f}" y="{y + 46}" text-anchor="middle" class="at c-{k}">{html.escape(t)}</text>')
    return _svg(W, 128, "".join(o), alt, _markers(pre))


def kvadrater(ns):
    """Kvadrater med n × n ruter. Viser at roten av arealet er sidelengden."""
    cell = 22
    gap = 40
    W = sum(n * cell for n in ns) + gap * (len(ns) + 1)
    Hh = max(ns) * cell + 76
    x = gap
    o = []
    for n in ns:
        k = "g"
        top = 26 + (max(ns) - n) * cell
        o.append(f'<text x="{x + n * cell / 2}" y="16" text-anchor="middle" class="at c-{k}">{n}·{n} = {n * n} ruter</text>')
        for r in range(n):
            for c in range(n):
                o.append(f'<rect x="{x + c * cell}" y="{top + r * cell}" width="{cell}" height="{cell}" class="cell fs-{k} st-{k}"/>')
        o.append(f'<line x1="{x}" y1="{top + n * cell + 12}" x2="{x + n * cell}" y2="{top + n * cell + 12}" class="st-o brace"/>')
        o.append(f'<text x="{x + n * cell / 2}" y="{top + n * cell + 32}" text-anchor="middle" class="at c-o">side = √{n * n} = {n}</text>')
        x += n * cell + gap
    return _svg(W, Hh, "".join(o), "Kvadrater som viser at kvadratroten er sidelengden")


def _tre(n, forste=None):
    def bygg(v, f=None):
        if f is None:
            d = next((d for d in range(2, int(v ** .5) + 1) if v % d == 0), None)
            f = (d, v // d) if d else None
        if f is None:
            return {"n": v, "k": []}
        return {"n": v, "k": [bygg(f[0]), bygg(f[1])]}
    return bygg(n, forste)


def faktortre(n, forste=None, navn=None):
    tre = _tre(n, forste)
    sp, dy, r = 54, 56, 18
    blad = [0]

    def lay(t, d):
        if not t["k"]:
            t["x"] = blad[0] * sp + sp / 2
            blad[0] += 1
        else:
            for c in t["k"]:
                lay(c, d + 1)
            t["x"] = sum(c["x"] for c in t["k"]) / len(t["k"])
        t["y"] = d * dy + 26
        t["d"] = d

    lay(tre, 0)
    dmax = [0]

    def alle(t, f):
        f(t)
        for c in t["k"]:
            alle(c, f)

    alle(tre, lambda t: dmax.__setitem__(0, max(dmax[0], t["d"])))
    o = []

    def kanter(t):
        for c in t["k"]:
            o.append(f'<line x1="{t["x"]:.1f}" y1="{t["y"] + r}" x2="{c["x"]:.1f}" y2="{c["y"] - r}" class="axis"/>')
            kanter(c)
    kanter(tre)

    def noder(t):
        prim = not t["k"]
        o.append(f'<circle cx="{t["x"]:.1f}" cy="{t["y"]}" r="{r}" class="{"fs-g st-g" if prim else "fs-n st-n"} nd"/>')
        o.append(f'<text x="{t["x"]:.1f}" y="{t["y"] + 5}" text-anchor="middle" class="at{" c-g" if prim else ""}">{t["n"]}</text>')
        for c in t["k"]:
            noder(c)
    noder(tre)
    W = max(blad[0], 1) * sp
    Hh = dmax[0] * dy + 56
    return _svg(W, Hh, "".join(o), f"Faktortre for {n}. Grønne sirkler er primtall.")


def to_traer(n, f1, f2):
    return f'<div class="traer">{faktortre(n, f1)}{faktortre(n, f2)}</div>'


def mynter(grp):
    """grp = [(verdi, antall), …]"""
    r = 17
    x = r + 4
    o = []
    for v, n in grp:
        k = "b" if v == 1 else "o"
        for _ in range(n):
            o.append(f'<circle cx="{x}" cy="{r + 4}" r="{r}" class="fs-{k} st-{k} nd"/><text x="{x}" y="{r + 9}" text-anchor="middle" class="at c-{k}">{v}</text>')
            x += 2 * r + 6
        x += 14
    return _svg(x, 2 * r + 10, "".join(o), "Mynter")


def rekt(hoyde, grupper, topp, celler=True, rad=30, inne=None):
    """Rektangel som viser gange ut / faktorisering.
    grupper = [(tekst i rute, bredde, farge, antall ruter)], topp = tekst over hver gruppe, hoyde = antall rader.
    celler=False tegner ett felt per gruppe, med tekst fra `inne`."""
    pre = 46
    x0 = pre + 8
    W = x0 + sum(b * a for _, b, _, a in grupper) + 14
    y0 = 34
    Hh = y0 + hoyde * rad + 12
    o = []
    x = x0
    for gi, (t, b, k, a) in enumerate(grupper):
        if celler:
            for rr in range(hoyde):
                for cc in range(a):
                    o.append(f'<rect x="{x + cc * b}" y="{y0 + rr * rad}" width="{b}" height="{rad}" class="cell fs-{k} st-{k}"/>')
                    o.append(f'<text x="{x + cc * b + b / 2}" y="{y0 + rr * rad + rad / 2 + 5}" text-anchor="middle" class="at c-{k}">{html.escape(t)}</text>')
        else:
            o.append(f'<rect x="{x}" y="{y0}" width="{b * a}" height="{hoyde * rad}" class="cell fs-{k} st-{k}"/>')
            o.append(f'<text x="{x + b * a / 2}" y="{y0 + hoyde * rad / 2 + 5}" text-anchor="middle" class="at c-{k}">{html.escape(inne[gi])}</text>')
        o.append(f'<text x="{x + b * a / 2}" y="22" text-anchor="middle" class="at c-{k}">{html.escape(topp[gi])}</text>')
        x += b * a
    cy = y0 + hoyde * rad / 2
    o.append(f'<circle cx="{pre - 10}" cy="{cy}" r="15" class="badge"/><text x="{pre - 10}" y="{cy + 5}" text-anchor="middle" class="at">{hoyde}</text>')
    return _svg(W, Hh, "".join(o), "Rektangel delt i ruter som viser arealet")


def buer(c, termer, tegn="+"):
    """c(t1 + t2): to buer fra tallet foran parentesen til hvert ledd inni."""
    pre = f"m{next(_id)}"
    sp = 34
    toks = [c, "("]
    for i, t in enumerate(termer):
        if i:
            toks.append(tegn if isinstance(tegn, str) else tegn[i - 1])
        toks.append(t)
    toks.append(")")
    xs = [30 + i * sp for i in range(len(toks))]
    o = []
    for t, x in zip(toks, xs):
        o.append(f'<text x="{x}" y="30" text-anchor="middle" class="at big">{html.escape(t)}</text>')
    tx = [xs[2 + 2 * i] for i in range(len(termer))]
    for i, x in enumerate(tx):
        k = "o" if i == 0 else "g"
        o.append(f'<path d="M{xs[0]},40 C{xs[0]},{82 + i * 14} {x},{82 + i * 14} {x},42" class="arc st-{k}" marker-end="url(#{pre}{k})"/>')
    W = xs[-1] + 40
    return _svg(W, 76 + 8 * len(termer), "".join(o), "Buer som viser at tallet ganges med hvert ledd", _markers(pre))
