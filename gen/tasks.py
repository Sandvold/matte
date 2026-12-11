"""Oppgavegeneratorer for matteportalen. Alle oppgaver regnes ut i kode. Svarene vises aldri på siden (bare i fasit.json)."""
import re, random, math, io, contextlib
from fractions import Fraction as F
import sympy as sp
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, convert_xor

# ---------- tall som tekst ----------
def M(n):
    n = F(n)
    if n.denominator != 1: raise ValueError(n)
    return ("−" if n < 0 else "") + str(abs(n.numerator))
def P(n): return f"({M(n)})" if F(n) < 0 else M(n)
def ans_str(x):
    x = F(x)
    if x.denominator == 1: return M(x)
    return ("−" if x < 0 else "") + f"{abs(x.numerator)}/{x.denominator}"
def ans_disp(x):
    x = F(x)
    if x.denominator == 1: return M(x)
    return ("−" if x < 0 else "") + "{%d|%d}" % (abs(x.numerator), x.denominator)

# ---------- evaluator for tekstuttrykk (én sannhetskilde: uttrykket slik eleven ser det) ----------
def _sq(x):
    x = F(x)
    if x < 0: raise ValueError
    a, b = math.isqrt(x.numerator), math.isqrt(x.denominator)
    if a * a != x.numerator or b * b != x.denominator: raise ValueError("ikke kvadrattall")
    return F(a, b)
def ev(s):
    t = s
    t = re.sub(r"√\[([^\]]+)\]", r"sqrt_(\1)", t)
    while re.search(r"\{[^{}|]+\|[^{}|]+\}", t):
        t = re.sub(r"\{([^{}|]+)\|([^{}|]+)\}", r"((\1)/(\2))", t)
    t = t.replace("·", "*").replace("−", "-")
    t = re.sub(r"\^(-?\d+)", r"**(\1)", t)
    t = re.sub(r"(?<![\w.'])(\d+),(\d+)(?![\w.'])", lambda m: f"F('{m[1]}.{m[2]}')", t)
    t = re.sub(r"(?<![\w.'])(\d+)(?![\w.'])", r"F(\1)", t)
    try:
        return F(eval(t, {"F": F, "sqrt_": _sq}))
    except ValueError:  # røtter som ikke er kvadrattall hver for seg: regn eksakt med sympy
        u = re.sub(r"√\[([^\]]+)\]", r"sqrt(\1)", s)
        while re.search(r"\{[^{}|]+\|[^{}|]+\}", u):
            u = re.sub(r"\{([^{}|]+)\|([^{}|]+)\}", r"((\1)/(\2))", u)
        u = u.replace("·", "*").replace("−", "-").replace("^", "**").replace(",", ".")
        v = sp.nsimplify(sp.sympify(u, rational=True))
        if not v.is_Rational: raise ValueError("ikke rasjonalt")
        return F(int(v.p), int(v.q))

def fill(disp, v):
    out = re.sub(r"@\(([a-z])\)", lambda m: P(v[m[1]]), disp)
    return re.sub(r"@([a-z])", lambda m: M(v[m[1]]), out)

def draw(rng, spec):
    v = {}
    for k, r in spec.items():
        v[k] = rng.choice(r) if isinstance(r, (list, tuple)) and not (len(r) == 2 and all(isinstance(i, int) for i in r) and False) and not isinstance(r, range) else rng.choice(list(r))
    return v

def T(rng, disp, vars, ok=None, frac=False, nonzero=(), lim=3000, seen=None):
    """Trekker tilfeldige tall til uttrykket er pent. Returnerer (tekst, svar)."""
    for _ in range(5000):
        v = {k: (rng.randint(r[0], r[1]) if isinstance(r, tuple) else rng.choice(r)) for k, r in vars.items()}
        if any(v[k] == 0 for k in nonzero): continue
        if ok and not ok(v): continue
        text = fill(disp, v)
        if seen is not None and text in seen: continue
        try: a = ev(text)
        except Exception: continue
        if not frac and a.denominator != 1: continue
        if frac and (a.denominator > 12 or a.denominator == 1 and False or abs(a.numerator) > 40): continue
        if abs(a) > lim: continue
        if seen is not None: seen.add(text)
        return text, a
    raise RuntimeError("fant ikke tall til " + disp)

def part(text, ans, code=None): return dict(text=text, ans="" if ans is None else ans if isinstance(ans, str) else ans_str(ans), code=code)
def opp(tittel, deler): return dict(tittel=tittel, deler=deler)
def pe(rng, seen, tittel, templ, frac=False):
    """Oppgave med deloppgavene a, b, c fra tre maler (lett → vanskelig)."""
    ds = []
    for d, vars, *rest in templ:
        ok = rest[0] if rest else None
        t, a = T(rng, d, vars, ok=ok, frac=frac, seen=seen)
        ds.append(part(t, a))
    return opp(tittel, ds)
def rask(q, type_, ans, alts=None, opts=None):
    return dict(q=q, type=type_, ans=ans if isinstance(ans, str) else ans_str(ans), alts=alts, opts=opts or "")

# =====================================================================
# 8. TRINN: REGNEREKKEFØLGE
# =====================================================================
NAMES = ["Cecilie", "David", "Mari", "Jonas", "Amina", "Ola", "Sara", "Nils", "Ida", "Omar", "Emma", "Lukas"]
def g_forer(rng):
    seen = set(); O = []
    ds = []
    for _ in range(3):
        a, b, p, q = rng.randint(2, 9), rng.randint(2, 9), rng.choice([5, 10, 20]), rng.choice([1, 5, 10])
        n1, n2 = rng.sample(NAMES, 2)
        ds.append(part(f"{n1} har {a} mynter på {p} kr, og {n2} har {b} mynter på {q} kr. Skriv regnestykket og finn hvor mye de har til sammen.", a * p + b * q))
    O.append(opp("Skriv regnestykket først, og regn ut.", ds))
    ds = []
    for _ in range(3):
        n, pr = rng.randint(2, 6), rng.choice([12, 15, 18, 25, 30]); s = rng.choice([100, 200, 500])
        ds.append(part(f"{rng.choice(NAMES)} kjøper {n} sjokolader til {pr} kr hver og betaler med {s} kr. Hvor mye får hen tilbake?", s - n * pr))
    O.append(opp("Skriv regnestykket og regn ut.", ds))
    O.append(pe(rng, seen, "Regn ut. Skriv én linje per steg, og start hver nye linje med =.", [
        ("@a + @b · @c", dict(a=(2, 9), b=(2, 9), c=(2, 9))),
        ("@a · @b − @c", dict(a=(3, 9), b=(3, 9), c=(2, 9)), lambda v: v['a'] * v['b'] > v['c']),
        ("{@a + @b|@c} + @d · @e", dict(a=(10, 30), b=(2, 20), c=[2, 3, 4, 5, 6], d=(2, 6), e=(2, 6)), lambda v: (v['a'] + v['b']) % v['c'] == 0)]))
    ds = []
    for _ in range(3):
        a, b, c = rng.randint(6, 30), rng.randint(2, 20), rng.choice([2, 3, 4, 5, 6])
        while (a + b) % c: b += 1
        ds.append(part(f"Legg sammen {a} og {b}, og del summen på {c}.", F(a + b, c)))
    O.append(opp("Skriv regnestykket med brøkstrek, og regn ut.", ds))
    ds = []
    for _ in range(3):
        a, b, c = rng.randint(2, 5), rng.randint(2, 6), rng.randint(2, 6)
        n = rng.choice([2, 3, 4]); price = rng.choice([20, 30, 40]); k = rng.choice([4, 5])
        ds.append(part(f"En klasse på {k * n} elever skal på tur. Bussen koster {price * 10} kr, og hver elev betaler i tillegg {a * 10} kr for inngang. Hvor mye betaler hver elev til sammen hvis de deler bussen likt?", F(price * 10, k * n) + a * 10))
    # sikre pene tall
    ds = []
    for _ in range(3):
        k = rng.choice([4, 5, 8, 10]); bus = k * rng.randint(10, 30); inn = rng.choice([40, 50, 60, 80])
        ds.append(part(f"En gruppe på {k} elever leier en minibuss til {bus} kr. Prisen deles likt. I tillegg betaler hver elev {inn} kr i inngang. Hvor mye betaler hver elev til sammen?", F(bus, k) + inn))
    O.append(opp("Skriv regnestykket og regn ut.", ds))
    ut = opp("Utfordring", [part("Skriv ett regnestykke som viser hvor mye 3 kinobilletter til 120 kr og 2 popcorn til 45 kr koster til sammen, hvis du har en rabatt på 50 kr. Regn ut.", 3 * 120 + 2 * 45 - 50)])
    r = [rask("Regn ut: " + (t := T(rng, "@a + @b · @c", dict(a=(3, 9), b=(2, 9), c=(2, 9)))[0]), "num", ev(t)),
         rask("Regn ut: " + (t2 := T(rng, "{@a + @b|@c} + @d · @e", dict(a=(10, 30), b=(2, 20), c=[2, 3, 4, 5], d=(2, 6), e=(2, 6)), ok=lambda v: (v['a'] + v['b']) % v['c'] == 0)[0]), "num", ev(t2))]
    return dict(oppgaver=O, utfordring=ut, raske=r)

def g_regnerekkefolge(rng):
    seen = set(); O = []
    O.append(pe(rng, seen, "Regn ut.", [
        ("@a + @b · @c", dict(a=(2, 12), b=(2, 9), c=(2, 9))),
        ("@a · @b − @c · @d", dict(a=(3, 9), b=(3, 9), c=(2, 6), d=(2, 6)), lambda v: v['a'] * v['b'] > v['c'] * v['d']),
        ("@a + @b · @c − @d · @e", dict(a=(2, 15), b=(2, 8), c=(2, 8), d=(2, 8), e=(2, 8)), lambda v: v['a'] + v['b'] * v['c'] > v['d'] * v['e'])]))
    O.append(pe(rng, seen, "Regn ut. Husk parentesene.", [
        ("(@a + @b) · @c", dict(a=(2, 9), b=(2, 9), c=(2, 9))),
        ("@a · (@b − @c) + @d", dict(a=(2, 9), b=(6, 15), c=(1, 5), d=(1, 20)), lambda v: v['b'] > v['c']),
        ("(@a + @b) · (@c − @d)", dict(a=(1, 9), b=(1, 9), c=(6, 15), d=(1, 5)), lambda v: v['c'] > v['d'])]))
    O.append(pe(rng, seen, "Regn ut. Brøkstreken virker som en parentes.", [
        ("{@a + @b|@c}", dict(a=(5, 30), b=(5, 30), c=[2, 3, 4, 5, 6, 7]), lambda v: (v['a'] + v['b']) % v['c'] == 0),
        ("{@a + @b|@c} + @d · @e", dict(a=(5, 30), b=(2, 20), c=[2, 3, 4, 5, 6], d=(2, 8), e=(2, 8)), lambda v: (v['a'] + v['b']) % v['c'] == 0),
        ("{@a + @b|@c} + @d · @e − {@f − @g · @h|@i}", dict(a=(5, 30), b=(2, 20), c=[2, 3, 4, 5], d=(2, 5), e=(2, 5), f=(15, 40), g=(2, 5), h=(2, 5), i=[2, 3, 4, 5]), lambda v: (v['a'] + v['b']) % v['c'] == 0 and v['f'] > v['g'] * v['h'] and (v['f'] - v['g'] * v['h']) % v['i'] == 0)]))
    O.append(pe(rng, seen, "Regn ut. Pass på rekkefølgen.", [
        ("@a + @b · @c^2", dict(a=(2, 20), b=(2, 5), c=(2, 5))),
        ("@a^2 − @b · @c", dict(a=(4, 10), b=(2, 6), c=(2, 6)), lambda v: v['a'] ** 2 > v['b'] * v['c']),
        ("@a · @b^2 − @c · (@d + @e)", dict(a=(2, 4), b=(3, 6), c=(2, 5), d=(1, 9), e=(1, 9)), lambda v: v['a'] * v['b'] ** 2 > v['c'] * (v['d'] + v['e']))]))
    O.append(pe(rng, seen, "Regn ut. Her er det mange ledd.", [
        ("@a · @b + @c · @d − @e", dict(a=(2, 9), b=(2, 9), c=(2, 9), d=(2, 9), e=(1, 20))),
        ("{@a · @b|@c} + @d · (@e − @f)", dict(a=(2, 12), b=(2, 12), c=[2, 3, 4, 6], d=(2, 6), e=(5, 12), f=(1, 4)), lambda v: (v['a'] * v['b']) % v['c'] == 0 and v['e'] > v['f']),
        ("@a · (@b + @c) − {@d + @e · @f|@g}", dict(a=(2, 6), b=(1, 9), c=(1, 9), d=(2, 20), e=(2, 6), f=(2, 6), g=[2, 3, 4, 5, 6]), lambda v: (v['d'] + v['e'] * v['f']) % v['g'] == 0)]))
    # utfordring: parentesoppgave verifisert ved prøving
    cands = []
    nums = [2, 3, 8, 2]
    ops = ["+", "·", "+"]
    expr = lambda s: ev(s)
    # 2 + 3 · 8 + 2 med parentes: finn parentesplassering som gir 50
    base = ["2", "+", "3", "·", "8", "+", "2"]
    res = {}
    for i in range(0, 7, 2):
        for j in range(i + 2, 7, 2):
            t = base[:]; t.insert(j + 1, ")"); t.insert(i, "(")
            s = " ".join(t).replace("( ", "(").replace(" )", ")")
            try: res[s] = ev(s)
            except Exception: pass
    sol = [s for s, a in res.items() if a == 42]
    ut = opp("Utfordring", [part("Sett inn én parentes slik at svaret blir 42: 2 + 3 · 8 + 2. Prøv deg fram.", sol[0] if sol else "ingen")])
    assert sol, res
    r = [rask("Regn ut: " + (t := T(rng, "@a + @b · @c − @d", dict(a=(5, 15), b=(2, 9), c=(2, 9), d=(1, 12)))[0]), "num", ev(t)),
         rask("Regn ut: " + (t2 := T(rng, "(@a + @b) · @c − @d", dict(a=(2, 9), b=(2, 9), c=(2, 6), d=(2, 12)))[0]), "num", ev(t2))]
    return dict(oppgaver=O, utfordring=ut, raske=r)

def g_negative(rng):
    seen = set(); O = []
    O.append(pe(rng, seen, "Regn ut.", [
        ("@a + @(b)", dict(a=(2, 9), b=(-9, -2))),
        ("@a − @(b)", dict(a=(2, 9), b=(-9, -2))),
        ("@a − @(b) + @(c)", dict(a=(-9, -2), b=(-9, -2), c=(-9, -2)))]))
    O.append(pe(rng, seen, "Gang eller del. Husk fortegnsreglene.", [
        ("@(a) · @(b)", dict(a=(-9, -2), b=(2, 9))),
        ("@(a) · @(b)", dict(a=(-9, -2), b=(-9, -2))),
        ("{@a|@b}", dict(a=(-72, 72), b=[-9, -8, -6, -4, -3, -2, 2, 3, 4, 6, 8, 9]), lambda v: v['a'] % v['b'] == 0 and v['a'] != 0 and v['a'] < 0)]))
    O.append(pe(rng, seen, "Regn ut. Gange kommer før pluss og minus.", [
        ("@a + @b · @(c)", dict(a=(2, 20), b=(2, 9), c=(-9, -2))),
        ("@a · @(b) − @c · @(d)", dict(a=(2, 9), b=(-9, -2), c=(2, 9), d=(-9, -2))),
        ("@a + @b · @c − @d · @(e)", dict(a=(1, 9), b=(1, 9), c=(1, 9), d=(1, 9), e=(-9, -1)))]))
    O.append(pe(rng, seen, "Regn ut.", [
        ("@(a) · @(b) · @(c)", dict(a=(-5, -2), b=(-5, -2), c=(2, 5))),
        ("@(a)^2 − @b", dict(a=(-9, -2), b=(1, 20))),
        ("@(a)^3 + @b · @(c)", dict(a=(-4, -2), b=(2, 9), c=(-9, -2)))]))
    ds = []
    for _ in range(3):
        t0 = rng.randint(-12, -3); up = rng.randint(5, 20); dn = rng.randint(2, 9)
        ds.append(part(f"Klokka 06 var det {M(t0)} °C. Til klokka 14 steg temperaturen med {up} grader. Utpå kvelden falt den med {dn} grader. Hva var temperaturen da?", t0 + up - dn))
    O.append(opp("Temperatur.", ds))
    ut = opp("Utfordring", [part("Finn to tall som ganget med hverandre blir −24, og som til sammen er 2.", "−4 og 6")])
    assert -4 * 6 == -24 and -4 + 6 == 2
    r = [rask("Regn ut: " + (t := T(rng, "@a − @(b) + @(c)", dict(a=(2, 12), b=(-9, -2), c=(-9, -2)))[0]), "num", ev(t)),
         rask("Regn ut: " + (t2 := T(rng, "@a + @b · @(c)", dict(a=(2, 20), b=(2, 9), c=(-9, -2)))[0]), "num", ev(t2))]
    return dict(oppgaver=O, utfordring=ut, raske=r)

def g_regneregler(rng):
    seen = set(); O = []
    O.append(pe(rng, seen, "Bytt rekkefølge så du får et rundt tall først. Regn ut.", [
        ("@a · @b · @c", dict(a=[4, 5, 2, 8], b=(3, 19), c=[25, 20, 50, 125]), lambda v: (v['a'], v['c']) in [(4, 25), (5, 20), (2, 50), (8, 125), (2, 25), (4, 50)]),
        ("@a + @b + @c", dict(a=(11, 69), b=(11, 59), c=(11, 69)), lambda v: (v['a'] + v['c']) % 10 == 0 and v['a'] + v['b'] + v['c'] < 200),
        ("@a · @b · @c · @d", dict(a=[2, 4, 5], b=(3, 9), c=[5, 25, 20], d=(3, 12)), lambda v: (v['a'] * v['c']) in (10, 100, 20, 50))]))
    O.append(pe(rng, seen, "Regn i hodet. Del opp det ene tallet, for eksempel 7 · 21 = 7 · (20 + 1).", [
        ("@a · @b", dict(a=(3, 9), b=[11, 12, 21, 31, 41])),
        ("@a · @b", dict(a=(3, 9), b=[19, 29, 39, 98, 99, 101, 102])),
        ("@a · @b", dict(a=(11, 15), b=[19, 21, 29, 31, 98, 102]))]))
    O.append(pe(rng, seen, "Regn ut på den smarteste måten.", [
        ("@a · @b + @a · @c", dict(a=(3, 9), b=(1, 99), c=(1, 99)), lambda v: v['b'] + v['c'] == 100),
        ("@a · @b − @a · @c", dict(a=(3, 12), b=(50, 99), c=(1, 49)), lambda v: v['b'] - v['c'] in (10, 100) and v['b'] != v['c']),
        ("@a · @b + @c · @b", dict(a=(10, 99), b=(2, 9), c=(10, 99)), lambda v: v['a'] + v['c'] == 100)]))
    ds = []
    for kind in ["comm", "assoc", "sub"]:
        a, b, c = rng.sample(range(2, 20), 3)
        if kind == "comm":
            t = f"{a} − {b} = {b} − {a}"; l, r_ = a - b, b - a
        elif kind == "assoc":
            t = f"({a} · {b}) · {c} = {a} · ({b} · {c})"; l, r_ = (a * b) * c, a * (b * c)
        else:
            t = f"{a + 40} − ({b} − {c}) = {a + 40} − {b} − {c}"; l, r_ = a + 40 - (b - c), a + 40 - b - c
        ds.append(part(t, "ja" if l == r_ else "nei"))
    ds = [ds[0], ds[1], ds[2]]
    O.append(opp("Stemmer likheten? Regn ut begge sidene og svar ja eller nei.", ds))
    ds = []
    for _ in range(3):
        n, k, p = rng.randint(4, 9), rng.choice([8, 12, 25]), rng.choice([4, 5, 25])
        ds.append(part(f"Et lag kjøper {n} esker med {k} baller. Hver ball koster {p} kr. Hvor mye koster alt?", n * k * p))
    O.append(opp("Tekstoppgave. Regn på den måten du synes er enklest.", ds))
    ut = opp("Utfordring", [part("Finn tallet som mangler: 25 · 48 = 100 · ?", F(25 * 48, 100))])
    r = [rask("Regn smart i hodet: " + (t := T(rng, "@a · @b · @c", dict(a=[4], b=(3, 19), c=[25]))[0]), "num", ev(t)),
         rask("Regn smart i hodet: " + (t2 := T(rng, "@a · @b", dict(a=(3, 9), b=[19, 21, 29, 31, 98, 102]))[0]), "num", ev(t2))]
    return dict(oppgaver=O, utfordring=ut, raske=r)

def g_potenser(rng):
    seen = set(); O = []
    O.append(pe(rng, seen, "Regn ut.", [
        ("@a^2", dict(a=(2, 12))), ("@a^3", dict(a=(2, 6))), ("@a^4", dict(a=(2, 5)))]))
    ds = []
    for _ in range(3):
        a, n = rng.choice([2, 3, 5, 7, 10]), rng.randint(3, 5)
        ds.append(part(f"Skriv som en potens: {' · '.join([str(a)] * n)}", f"{a}^{n}"))
    O.append(opp("Skriv som potens.", ds))
    O.append(pe(rng, seen, "Bruk potensreglene og regn ut. Skriv først svaret som en potens hvis du vil.", [
        ("@a^@b · @a^@c", dict(a=[2, 3, 5], b=(2, 3), c=(2, 3))),
        ("{@a^@b|@a^@c}", dict(a=[2, 3, 5, 10], b=(4, 7), c=(2, 3)), lambda v: v['b'] > v['c']),
        ("{@a^@b · @a^@c|@a^@d}", dict(a=[2, 3, 5], b=(2, 4), c=(2, 4), d=(1, 4)), lambda v: v['b'] + v['c'] > v['d'])]))
    O.append(pe(rng, seen, "Regn ut. Potens regnes før gange.", [
        ("@a + @b · @c^2", dict(a=(2, 20), b=(2, 5), c=(2, 5))),
        ("@a · @b^2 − @c^3", dict(a=(2, 5), b=(3, 6), c=(2, 3)), lambda v: v['a'] * v['b'] ** 2 > v['c'] ** 3),
        ("{@a^2 + @b^2|@c} + @d^0", dict(a=[3, 6, 9, 5], b=[4, 8, 12, 12], c=[5, 10, 15, 13], d=(2, 9)), lambda v: (v['a'], v['b'], v['c']) in [(3, 4, 5), (6, 8, 10), (9, 12, 15), (5, 12, 13)])]))
    ds = []
    for t, a in [("2^-3", F(1, 8)), ("5^-2", F(1, 25)), ("10^-3", F(1, 1000))]:
        assert ev(t) == a
        ds.append(part(f"Regn ut og skriv svaret som brøk: {t}", a))
    ds[1] = part("Regn ut og skriv svaret som brøk: 4^-2", F(1, 16))
    assert ev("4^-2") == F(1, 16)
    ds[2] = part("Regn ut og skriv svaret som brøk: 3^-3", F(1, 27)); assert ev("3^-3") == F(1, 27)
    O.append(opp("Negative eksponenter.", ds))
    ut = opp("Utfordring", [part("Hvilket tall er størst: 2^10 eller 10^3? Regn ut begge.", f"2^10 = {2**10} er størst, 10^3 = {10**3}")])
    r = [rask("Regn ut: " + (t := T(rng, "{@a^@b · @a^@c|@a^@d}", dict(a=[2, 3, 5], b=(2, 4), c=(2, 4), d=(1, 4)), ok=lambda v: v['b'] + v['c'] > v['d'])[0]), "num", ev(t)),
         rask("Regn ut: " + (t2 := T(rng, "@a + @b · @c^2", dict(a=(2, 20), b=(2, 5), c=(2, 5)))[0]), "num", ev(t2))]
    return dict(oppgaver=O, utfordring=ut, raske=r)

def g_kvadratrot(rng):
    seen = set(); O = []
    O.append(pe(rng, seen, "Regn ut.", [
        ("√[@a]", dict(a=[4, 9, 16, 25, 36, 49]), None), ("√[@a]", dict(a=[64, 81, 100, 121, 144]), None), ("√[@a]", dict(a=[169, 196, 225, 400, 900]), None)]))
    O.append(pe(rng, seen, "Regn ut. Rot ganger rot er rot av tallene ganget sammen.", [
        ("√[@a] · √[@b]", dict(a=[8, 2, 18, 12, 27, 50], b=[2, 8, 3, 12, 3, 2]), lambda v: math.isqrt(v['a'] * v['b']) ** 2 == v['a'] * v['b']),
        ("√[@a] · √[@b]", dict(a=[8, 18, 50, 12, 20, 45], b=[2, 8, 2, 3, 5, 5]), lambda v: math.isqrt(v['a'] * v['b']) ** 2 == v['a'] * v['b']),
        ("@a · √[@b] · √[@c]", dict(a=(2, 5), b=[8, 18, 12], c=[2, 8, 3]), lambda v: math.isqrt(v['b'] * v['c']) ** 2 == v['b'] * v['c'])]))
    O.append(pe(rng, seen, "Regn ut. Rottegnet virker som en parentes.", [
        ("√[@a + @b]", dict(a=(1, 60), b=(1, 60)), lambda v: math.isqrt(v['a'] + v['b']) ** 2 == v['a'] + v['b']),
        ("@a · √[@b] − √[@c^2 − @d]", dict(a=(2, 5), b=[16, 25, 36, 49], c=(5, 12), d=(1, 20)), lambda v: math.isqrt(v['c'] ** 2 - v['d']) ** 2 == v['c'] ** 2 - v['d'] and v['c'] ** 2 > v['d']),
        ("√[@a^2 + @b^2]", dict(a=[3, 6, 5, 8, 9], b=[4, 8, 12, 15, 12]), lambda v: math.isqrt(v['a'] ** 2 + v['b'] ** 2) ** 2 == v['a'] ** 2 + v['b'] ** 2)]))
    ds = []
    for n in sorted(rng.sample([9, 16, 25, 36, 49, 64, 81, 100, 121, 144], 3)):
        ds.append(part(f"Et kvadrat har areal {n} cm². Hvor lange er sidene?", math.isqrt(n)))
    O.append(opp("Areal og sidelengde.", ds))
    ds = []
    for n in rng.sample([20, 30, 40, 50, 60, 70, 80, 90, 110, 130], 3):
        lo = math.isqrt(n); assert lo * lo != n
        ds.append(part(f"Mellom hvilke to hele tall ligger √[{n}]? Skriv for eksempel «5 og 6».", f"{lo} og {lo + 1}"))
    O.append(opp("Overslag.", ds))
    ut = opp("Utfordring", [part("Er √[16 + 9] det samme som √[16] + √[9]? Regn ut begge og svar ja eller nei.", "nei"), part("Et kvadrat har omkrets 36 cm. Hva er arealet?", 81)])
    assert ev("√[16 + 9]") != ev("√[16] + √[9]")
    r = [rask("Regn ut: " + (t := T(rng, "@a · √[@b] − √[@c^2 − @d]", dict(a=(2, 5), b=[16, 25, 36, 49], c=(5, 12), d=(1, 20)), ok=lambda v: math.isqrt(v['c'] ** 2 - v['d']) ** 2 == v['c'] ** 2 - v['d'] and v['c'] ** 2 > v['d'])[0]), "num", ev(t)),
         rask("Regn ut: " + (t2 := T(rng, "√[@a] · √[@b]", dict(a=[8, 18, 50, 12], b=[2, 8, 2, 3]), ok=lambda v: math.isqrt(v['a'] * v['b']) ** 2 == v['a'] * v['b'])[0]), "num", ev(t2))]
    return dict(oppgaver=O, utfordring=ut, raske=r)

# ---------- primtall ----------
def faktorer(n):
    f = {}; d = 2
    while d * d <= n:
        while n % d == 0: f[d] = f.get(d, 0) + 1; n //= d
        d += 1
    if n > 1: f[n] = f.get(n, 0) + 1
    return f
def fak_str(f): return " · ".join(f"{p}^{k}" if k > 1 else str(p) for p, k in sorted(f.items()))
def er_prim(n): return n > 1 and all(n % d for d in range(2, math.isqrt(n) + 1))

def g_primtall(rng):
    O = []
    ds = []
    for n in [rng.choice([7, 9, 11, 15, 21]), rng.choice([23, 27, 33, 39, 41, 51]), rng.choice([57, 59, 61, 87, 91, 97])]:
        ds.append(part(f"Er {n} et primtall? Svar ja eller nei.", "ja" if er_prim(n) else "nei"))
    O.append(opp("Primtall eller ikke?", ds))
    lo = rng.choice([10, 20, 30]); hi = lo + 10
    O.append(opp("Primtall i en rekke.", [part(f"Skriv opp alle primtall mellom {lo} og {hi}.", ", ".join(str(n) for n in range(lo + 1, hi) if er_prim(n)) or "ingen"),
                                         part("Skriv opp de ti første primtallene.", "2, 3, 5, 7, 11, 13, 17, 19, 23, 29"),
                                         part("Hvorfor er 1 ikke et primtall? Forklar med dine egne ord.", "Et primtall har akkurat to ulike faktorer, 1 og seg selv. 1 har bare én.")]))
    for tittel, ns in [("Primtallsfaktoriser. Skriv svaret som et produkt, for eksempel 2 · 2 · 3.", [rng.choice([12, 18, 20]), rng.choice([28, 30, 42, 45]), rng.choice([60, 66, 70, 84])]),
                       ("Primtallsfaktoriser og skriv svaret med potenser, for eksempel 2^2 · 3.", [rng.choice([72, 96, 108]), rng.choice([180, 200, 252]), rng.choice([360, 504, 900])]),
                       ("Primtallsfaktoriser.", [rng.choice([150, 225, 270]), rng.choice([396, 420, 450, 588]), rng.choice([840, 1000, 1260, 1800])])]:
        O.append(opp(tittel, [part(f"{n}", fak_str(faktorer(n))) for n in ns]))
    ut = opp("Utfordring", [part("Hva er det minste tallet du kan gange 84 med for å få et kvadrattall? Primtallsfaktoriser 84 først.", 21), part("Hva er kvadratroten av tallet du fikk?", 42)])
    assert fak_str(faktorer(84)) == "2^2 · 3 · 7" and 84 * 21 == 42 ** 2
    ns = rng.sample([24, 36, 40, 45, 48, 50, 54, 56, 63, 75], 2)
    r = [rask(f"Primtallsfaktoriser {ns[0]}. Skriv for eksempel 2 · 2 · 3.", "primfaktorer", fak_str(faktorer(ns[0]))),
         rask(f"Er {rng.choice([51, 53, 57, 59])} et primtall? Skriv ja eller nei.", "alt", "ja", alts=["ja"])]
    # sett riktig svar for andre rask
    q = r[1]["q"]; n = int(re.search(r"\d+", q)[0]); r[1]["ans"] = "ja" if er_prim(n) else "nei"; r[1]["alts"] = [r[1]["ans"]]
    return dict(oppgaver=O, utfordring=ut, raske=r)

# ---------- brøk ----------

def g_brok(rng):
    O = []
    ds = []
    for n, d in [rng.choice([(6, 8), (10, 15), (9, 12), (4, 10)]), rng.choice([(12, 18), (14, 21), (24, 36), (18, 27)]), rng.choice([(42, 56), (45, 75), (36, 84), (60, 90)])]:
        ds.append(part(f"{{{n}|{d}}}", F(n, d)))
    O.append(opp("Forkort så mye som mulig.", ds))
    used = set()
    def ok_ans(x, maxn=12, maxd=12): return x.denominator <= maxd and x.numerator <= maxn and x != 1 and x.denominator != 1
    def fr_pair(cancel):
        for _ in range(5000):
            a, b, c, d = rng.randint(1, 9), rng.randint(2, 12), rng.randint(1, 9), rng.randint(2, 12)
            if math.gcd(a, b) != 1 or math.gcd(c, d) != 1 or a >= b or c >= d: continue
            x = F(a, b) * F(c, d)
            if not ok_ans(x): continue
            cr = math.gcd(a, d) > 1 or math.gcd(c, b) > 1
            if cr != cancel: continue
            key = (a, b, c, d)
            if key in used: continue
            used.add(key)
            return f"{{{a}|{b}}} · {{{c}|{d}}}", x
    def fr_triple():
        FR = [(2, 3), (3, 4), (4, 5), (5, 6), (3, 5), (5, 8), (7, 9), (3, 8), (5, 9), (7, 10), (4, 9), (5, 7), (2, 5), (9, 10)]
        for _ in range(5000):
            tri = rng.sample(FR, 3)
            x = F(1)
            for n, d in tri: x *= F(n, d)
            if ok_ans(x, 12, 12): return " · ".join(f"{{{n}|{d}}}" for n, d in tri), x
    p = [fr_pair(False), fr_pair(True), fr_triple()]
    O.append(opp("Gang og forkort. Bruk primtallsfaktorisering hvis du vil.", [part(t, x) for t, x in p]))
    def dv():
        for _ in range(5000):
            a, b, c, d = rng.randint(1, 9), rng.randint(2, 12), rng.randint(1, 9), rng.randint(2, 12)
            if math.gcd(a, b) != 1 or math.gcd(c, d) != 1 or a >= b or c >= d: continue
            x = F(a, b) / F(c, d)
            if (a, b, c, d) in used or not ok_ans(x): continue
            used.add((a, b, c, d))
            return f"{{{a}|{b}}} delt på {{{c}|{d}}}", x
    O.append(opp("Del. Snu den siste brøken og gang.", [part(t, x) for t, x in (dv(), dv(), dv())]))
    def ad():
        for _ in range(5000):
            d = rng.choice([4, 6, 8, 9, 10, 12]); a, b = rng.randint(1, d - 1), rng.randint(1, d - 1)
            x = F(a + b, d)
            if (a, b, d) in used or x.denominator == 1 or x.denominator == d or x.numerator > 12: continue
            used.add((a, b, d))
            return f"{{{a}|{d}}} + {{{b}|{d}}}", x
    O.append(opp("Legg sammen. Forkort svaret.", [part(t, x) for t, x in (ad(), ad(), ad())]))
    ds = []
    seen_ = set()
    for _ in range(3):
        for _t in range(500):
            d = rng.choice([3, 4, 5, 6, 8]); n = rng.randint(1, d - 1); w = d * rng.randint(2, 6)
            if (n, d) not in seen_: seen_.add((n, d)); break
        ds.append(part(f"Hvor mye er {{{n}|{d}}} av {w} kr?", F(n * w, d)))
    O.append(opp("Brøkdel av en mengde.", ds))
    ut = opp("Utfordring", [part("{12|35} · {25|18} delt på {10|21}. Regn ut og forkort.", "1")])
    assert F(12, 35) * F(25, 18) / F(10, 21) == 1
    r = []
    for cancel in (True, True):
        t, x = fr_pair(cancel)
        r.append(rask(f"Regn ut og forkort: {t}. Skriv svaret som brøk, for eksempel 3/5.", "frac", x))
    return dict(oppgaver=O, utfordring=ut, raske=r)

def g_tekst(rng):
    O = []
    def p1():
        a, b, k = rng.randint(100, 250), rng.randint(30, 90), rng.choice([2, 3, 4, 5])
        while (a + b) % k: a += 1
        return part(f"{k} venner kjøper pizza til {a} kr og brus til {b} kr. De deler regningen likt. Hvor mye betaler hver?", F(a + b, k))
    def p2():
        n, p, r_ = rng.randint(3, 9), rng.choice([15, 25, 35, 45]), rng.choice([10, 20, 30])
        return part(f"En bok koster {p} kr. Du kjøper {n} bøker og får {r_} kr i rabatt til sammen. Hva må du betale?", n * p - r_)
    def p3():
        v, t = rng.choice([4, 5, 6, 8]), rng.randint(2, 6); w = rng.choice([3, 4, 5])
        return part(f"Ola sykler {v * 5} km på 5 timer, og så sykler han {w * 10} km til. Hvor mange kilometer sykler han til sammen?", v * 5 + w * 10)
    def p4():
        k = rng.choice([4, 5, 6]); a = rng.randint(8, 30); b = rng.randint(4, 12)
        return part(f"Ei klasse har {k} grupper. Hver gruppe har {a} kort, og læreren tar bort {b} kort fra hver gruppe. Hvor mange kort er igjen til sammen?", k * (a - b))
    def p5():
        k = rng.choice([3, 4, 6]); h = rng.choice([90, 120, 150, 180]); x = rng.choice([30, 60, 90])
        return part(f"Tre venner jobber {k} timer hver for {h} kr i timen. Så gir de bort {x * 3} kr til en innsamling. Hvor mye har de igjen til sammen?", 3 * k * h - x * 3)
    def p6():
        a, k = rng.choice([48, 60, 72, 84]), rng.choice([2, 3, 4, 6]); b = rng.choice([5, 8, 10, 12])
        return part(f"Et basseng rommer {a * 10} liter. Det fylles med {b * 10} liter i minuttet i {k} minutter. Hvor mange liter mangler?", a * 10 - b * 10 * k)
    pools = [p1, p2, p3, p4, p5, p6]
    seen = set()
    def pick(fs):
        out = []
        for f in fs:
            for _ in range(200):
                x = f()
                if x["text"] not in seen and F(x["ans"].replace("−", "-")) > 0: seen.add(x["text"]); out.append(x); break
        return out
    O.append(opp("Regn ut. Skriv regnestykket og svar med en setning.", pick([p1, p2, p4])))
    O.append(opp("Regn ut. Skriv regnestykket og svar med en setning.", pick([p2, p3, p5])))
    O.append(opp("Regn ut. Gjør et overslag først.", pick([p6, p1, p5])))
    O.append(opp("Regn ut. Du må gjøre flere regnestykker.", pick([p4, p6, p3])))
    O.append(opp("Regn ut.", pick([p5, p1, p2])))
    ut = opp("Utfordring", [part("Skriv selv en tekstoppgave som passer til regnestykket 3 · 25 + 40. Regn ut svaret.", 115)])
    a1 = rng.randint(120, 200); b1 = rng.randint(30, 80); k1 = 4
    while (a1 + b1) % k1: a1 += 1
    a2, n2, p2_ = rng.randint(5, 9), rng.randint(3, 9), rng.choice([12, 15, 18, 25])
    r = [rask(f"{k1} venner kjøper mat til {a1} kr og drikke til {b1} kr. De deler likt. Hvor mye betaler hver?", "num", F(a1 + b1, k1)),
         rask(f"En kaffe koster {p2_} kr. Du kjøper {n2} kaffe og får {a2} kr i rabatt til sammen. Hva må du betale?", "num", n2 * p2_ - a2)]
    return dict(oppgaver=O, utfordring=ut, raske=r)

# =====================================================================
# 8. TRINN: ALGEBRA (sympy)
# =====================================================================
X = sp.symbols("a b c x y n")
a_, b_, c_, x_, y_, n_ = X
TR = standard_transformations + (implicit_multiplication_application, convert_xor)
def sym(s):
    t = s.replace("−", "-").replace("·", "*")
    while re.search(r"\{[^{}|]+\|[^{}|]+\}", t):
        t = re.sub(r"\{([^{}|]+)\|([^{}|]+)\}", r"((\1)/(\2))", t)
    return parse_expr(t, local_dict={k: v for k, v in zip("abcxyn", X)}, transformations=TR)

def fmt_term(coef, mono):
    """mono: dict var->eksp. Returnerer tekst uten fortegn for leddet, med koeffisient."""
    vs = "".join(f"{v}^{e}" if e > 1 else v for v, e in sorted(mono.items()))
    c = abs(coef)
    if not vs: return str(c)
    return (str(c) if c != 1 else "") + vs
def fmt_poly(expr):
    expr = sp.expand(expr)
    if expr == 0: return "0"
    gens = sorted([s for s in expr.free_symbols], key=lambda s: s.name)
    p = sp.Poly(expr, *gens)
    terms = []
    for monom, coef in p.terms():
        mono = {g.name: e for g, e in zip(gens, monom) if e}
        terms.append((sum(monom), mono, coef))
    terms.sort(key=lambda t: (-t[0], sorted(t[1].items())))
    out = ""
    for i, (_, mono, coef) in enumerate(terms):
        s = fmt_term(coef, mono)
        if i == 0: out += ("−" if coef < 0 else "") + s
        else: out += (" − " if coef < 0 else " + ") + s
    return out
def disp_poly_terms(terms):
    out = ""
    for i, (coef, mono) in enumerate(terms):
        s = fmt_term(coef, mono)
        if i == 0: out += ("−" if coef < 0 else "") + s
        else: out += (" − " if coef < 0 else " + ") + s
    return out
def term_sympy(coef, mono): return coef * sp.prod([sp.Symbol(v) ** e for v, e in mono.items()])
def rterm(rng, vars_, maxexp=1, cmax=9):
    c = rng.choice([i for i in range(-cmax, cmax + 1) if i]); v = rng.choice(vars_)
    return c, {v: rng.randint(1, maxexp)}
def clean(e):  # ingen koeffisient 0 og pent
    return e

def g_bokstavuttrykk(rng):
    O = []; seen = set()
    O.append(pe(rng, seen, "Finn verdien av uttrykket.", [
        ("@c · a − @d når a = @v", dict(c=(2, 6), d=(1, 9), v=(2, 9)), None),
        ("@c · a + @d når a = @v", dict(c=(2, 6), d=(1, 9), v=(2, 9)), None),
        ("a^2 − @c · a når a = @v", dict(c=(1, 6), v=(2, 9)), lambda v: True)]))
    # tilpass: disp inneholder "når a = v"; konverter til evaluerbar via erstatning
    # (se patch under)
    return None

# Egen enkel evaluering av uttrykk i én variabel
def eval_var(expr_text, **vals):
    e = sym(expr_text)
    return sp.nsimplify(e.subs({sp.Symbol(k): v for k, v in vals.items()}))


def g_bokstavuttrykk(rng):
    O = []
    def ev1():
        for _ in range(200):
            c, d, v, form = rng.randint(2, 6), rng.randint(1, 9), rng.randint(2, 9), rng.choice(["{c}a − {d}", "{c}a + {d}"])
            e = form.format(c=c, d=d)
            return part(f"Finn verdien av {e} når a = {v}.", int(eval_var(e.replace("−", "-"), a=v)))
    def ev2():
        c, d, u, v = rng.randint(2, 6), rng.randint(2, 6), rng.randint(2, 7), rng.randint(2, 7)
        e = f"{c}a + {d}b"
        return part(f"Finn verdien av {e} når a = {u} og b = {v}.", int(eval_var(e, a=u, b=v)))
    def ev3():
        c, v = rng.randint(2, 5), rng.randint(2, 6)
        e = f"a^2 + {c}a"
        return part(f"Finn verdien av {e} når a = {v}.", int(eval_var(e, a=v)))
    def ev4():
        c, d, u, v = rng.randint(2, 5), rng.randint(2, 5), rng.randint(2, 5), rng.randint(1, 4)
        e = f"{c}a^2 − {d}b"
        return part(f"Finn verdien av {e} når a = {u} og b = {v}.", int(eval_var(e.replace("−", "-"), a=u, b=v)))
    def uniq(fs):
        out, seen = [], set()
        for f in fs:
            for _ in range(100):
                x = f()
                if x["text"] not in seen: seen.add(x["text"]); out.append(x); break
        return out
    O.append(opp("Sett inn tallet og regn ut.", uniq([ev1, ev1, ev3])))
    O.append(opp("Sett inn tallene og regn ut.", uniq([ev2, ev2, ev4])))
    bank_a = [("Fem mer enn et tall", "a + 5"), ("Tre mindre enn et tall", "a − 3"), ("Tre ganger så mye som et tall", "3a"),
              ("Halvparten av et tall", "{a|2}"), ("Et tall ganget med 4 og så pluss 7", "4a + 7"), ("Dobbelt så mye som et tall, minus 1", "2a − 1")]
    bank_ab = [("Summen av to tall, a og b", "a + b"), ("Produktet av to tall, a og b", "ab"), ("Differansen mellom a og b", "a − b"),
               ("To ganger a pluss tre ganger b", "2a + 3b"), ("a ganger b, pluss 5", "ab + 5")]
    ch = rng.sample(bank_a, 3); ch2 = rng.sample(bank_ab, 3)
    O.append(opp("Skriv uttrykket. Kall tallet a.", [part(t + ".", r) for t, r in ch]))
    O.append(opp("Skriv uttrykket.", [part(t + ".", r) for t, r in ch2]))
    ds = []
    combos = rng.sample([(40, 20), (50, 30), (60, 40), (80, 50), (40, 30), (60, 20)], 3); ts = rng.sample([2, 3, 4, 5, 6], 3)
    for (fast, per), t in zip(combos, ts):
        ds.append(part(f"En sykkelutleie tar {fast} kr i fast pris og {per} kr per time. Skriv et uttrykk for prisen for x timer, og regn ut prisen for {t} timer.", f"{fast} + {per}x, {fast + per * t} kr"))
    O.append(opp("Uttrykk fra hverdagen.", ds))
    ds = []
    for (u, v) in rng.sample([(6, 4), (3, 9), (5, 7), (8, 2), (10, 6)], 3):
        ds.append(part(f"Et rektangel har sidene a og b. Skriv et uttrykk for omkretsen, og regn ut omkretsen når a = {u} og b = {v}.", f"2a + 2b, {2 * u + 2 * v}"))
    O.append(opp("Rektangel.", ds))
    ut = opp("Utfordring", [part("Ola er x år. Mari er 3 år eldre enn Ola, og Lukas er dobbelt så gammel som Ola. Skriv et uttrykk for summen av alderne deres, og regn ut summen når Ola er 12 år.", f"x + (x + 3) + 2x = 4x + 3, {4 * 12 + 3}")])
    c, d, v = rng.randint(2, 6), rng.randint(1, 9), rng.randint(3, 9)
    c2, u, w = rng.randint(2, 6), rng.randint(2, 7), rng.randint(2, 7)
    r = [rask(f"Finn verdien av {c}a − {d} når a = {v}.", "num", c * v - d),
         rask(f"Finn verdien av {c2}a + 3b når a = {u} og b = {w}.", "num", c2 * u + 3 * w)]
    assert all(F(x["ans"].replace("−", "-")) >= 0 for x in r)
    return dict(oppgaver=O, utfordring=ut, raske=r)

def poly_sum(rng, vars_, n, maxexp=1, cmax=9):
    """n ledd som kan trekkes sammen til 2–3 ledd"""
    for _ in range(2000):
        terms = [rterm(rng, vars_, maxexp, cmax) for _ in range(n)]
        e = sum(term_sympy(c, m) for c, m in terms)
        e = sp.expand(e)
        if e == 0: continue
        res = fmt_poly(e)
        nt = res.count(" + ") + res.count(" − ") + 1
        if nt == len(set(tuple(sorted(m.items())) for _, m in terms)) and nt < n and nt >= 1:
            # minst én sammentrekning, ingen koeffisient over 20
            if all(abs(c) <= 20 for c in sp.Poly(e, *sorted(e.free_symbols, key=lambda s: s.name)).coeffs()):
                return disp_poly_terms(terms), res
    raise RuntimeError

def g_trekke_sammen(rng):
    O = []; seen = set()
    def grp(n, vs, me=1, tittel="Trekk sammen."):
        ds = []
        for _ in range(3):
            for _t in range(50):
                t, r_ = poly_sum(rng, vs, n, me)
                if t not in seen: seen.add(t); break
            ds.append(part(t, r_))
        return ds
    O.append(opp("Trekk sammen.", grp(3, ["a"]) if False else [part(*poly_sum(rng, ["a"], 3)) for _ in range(3)]))
    O.append(opp("Trekk sammen.", [part(*poly_sum(rng, ["a", "b"], 4)) for _ in range(3)]))
    O.append(opp("Trekk sammen. Noen ledd kan ikke trekkes sammen.", [part(*poly_sum(rng, ["x", "y"], 5)) for _ in range(3)]))
    O.append(opp("Trekk sammen. Pass på potensene.", [part(*poly_sum(rng, ["a"], 4, 2)) for _ in range(3)]))
    O.append(opp("Trekk sammen.", [part(*poly_sum(rng, ["a", "b"], 5, 2)) for _ in range(3)]))
    ds = []
    for _ in range(3):
        u, v, w = rng.randint(2, 9), rng.randint(2, 9), rng.randint(1, 5)
        ds.append(part(f"Et rektangel har sidene {u}x og {v}. Et annet har sidene {w}x og {v}. Skriv et uttrykk for omkretsen av begge til sammen, og trekk sammen.", fmt_poly(2 * (u * x_ + v) + 2 * (w * x_ + v))))
    ut = opp("Utfordring", [ds[0]])
    # dropp tekstoppgave i utfordring hvis sympy-oppstilling usikker: den er verifisert via fmt_poly
    r = [rask(f"Trekk sammen: {(p := poly_sum(rng, ['a', 'b'], 4))[0]}", "expr", p[1], opts="noParen,maxTerms=" + str(p[1].count(' + ') + p[1].count(' − ') + 1)),
         rask(f"Trekk sammen: {(p2 := poly_sum(rng, ['x', 'y'], 5))[0]}", "expr", p2[1], opts="noParen,maxTerms=" + str(p2[1].count(' + ') + p2[1].count(' − ') + 1))]
    return dict(oppgaver=O, utfordring=ut, raske=r)

def mono_str(c, mono):
    return (("−" if c < 0 else "") if abs(c) == 1 and mono else M(c) if not mono or abs(c) != 1 else "") + "".join(f"{v}^{e}" if e > 1 else v for v, e in sorted(mono.items()))
def monostr(c, mono):
    vs = "".join(f"{v}^{e}" if e > 1 else v for v, e in sorted(mono.items()))
    if not vs: return M(c)
    if c == 1: return vs
    if c == -1: return "−" + vs
    return M(c) + vs
def mono_expr(c, mono): return c * sp.prod([sp.Symbol(v) ** e for v, e in mono.items()])

def g_gange_dele(rng):
    O = []
    def rm(maxc=6, vs=("a", "b"), maxe=1, nv=(1, 2)):
        k = rng.randint(*nv); chosen = rng.sample(list(vs), min(k, len(vs)))
        return rng.randint(2, maxc), {v: rng.randint(1, maxe) for v in chosen}
    def prod_part(maxe=1, three=False):
        for _ in range(500):
            f = [rm(5, ("a", "b"), maxe) for _ in range(3 if three else 2)]
            e = sp.prod([mono_expr(c, m) for c, m in f])
            txt = " · ".join(monostr(c, m) for c, m in f)
            p = sp.Poly(e, a_, b_) if e.free_symbols else None
            c0 = sp.Poly(e, *sorted(e.free_symbols, key=lambda s: s.name)).coeffs()[0] if e.free_symbols else int(e)
            if abs(c0) <= 60:
                return part(txt, fmt_poly(e))
    def div_part(extra=False):
        for _ in range(500):
            dc, dm = rm(4, ("a", "b"), 2, (1, 2)); qc, qm = rm(5, ("a", "b"), 2, (1, 2))
            num_c = dc * qc; num_m = {}
            for v in set(dm) | set(qm): num_m[v] = dm.get(v, 0) + qm.get(v, 0)
            if sum(num_m.values()) > 5 or max(num_m.values()) > 4: continue
            txt = "{" + monostr(num_c, num_m) + "|" + monostr(dc, dm) + "}"
            res = fmt_poly(mono_expr(qc, qm))
            if extra:
                ec, em = rm(5, ("a", "b"), 1, (1, 2)); txt += " + " + monostr(ec, em); res = fmt_poly(mono_expr(qc, qm) + mono_expr(ec, em))
            return part(txt, res)
    O.append(opp("Regn ut.", [prod_part() for _ in range(3)]))
    O.append(opp("Regn ut. Skriv potenser der det passer.", [part("a · a", "a^2"), part(f"{rng.randint(2, 5)}a · a", None), part(f"{rng.randint(2, 4)}a · {rng.randint(2, 4)}a · a", None)]))
    # sett svar for rrad over
    for p_ in O[-1]["deler"]:
        p_["ans"] = fmt_poly(sym(p_["text"].replace("·", "*")))
    O.append(opp("Gang sammen.", [prod_part(2) for _ in range(3)]))
    O.append(opp("Del. Skriv ut faktorene og stryk like faktorer oppe og nede.", [div_part() for _ in range(3)]))
    O.append(opp("Regn ut. Del først, og trekk så sammen.", [div_part(True) for _ in range(3)]))
    ut = opp("Utfordring", [part("Hva er forskjellen på 6a^2 og (6a)^2? Skriv begge uten parentes.", f"6a^2 og {fmt_poly((6 * a_) ** 2)}")])
    d = div_part(); d2 = prod_part()
    r = [rask("Regn ut: " + d["text"], "expr", d["ans"], opts="noParen"), rask("Regn ut: " + d2["text"], "expr", d2["ans"], opts="noParen,maxTerms=1")]
    return dict(oppgaver=O, utfordring=ut, raske=r)

def paren_expr(rng, kind):
    """returnerer (tekst, sympy-uttrykk)"""
    if kind == "simple":
        k = rng.randint(2, 6); u = rng.choice([a_, x_, y_]); m = rng.randint(1, 8) * rng.choice([-1, 1])
        return f"{k}({fmt_poly(u + m)})", k * (u + m)
    if kind == "twoVar":
        k = rng.randint(2, 6); c1 = rng.randint(1, 5); c2 = rng.randint(1, 5) * rng.choice([-1, 1])
        return f"{k}({fmt_poly(c1 * a_ + c2 * b_)})", k * (c1 * a_ + c2 * b_)
    if kind == "minus":
        c1 = rng.randint(1, 6); c2 = rng.randint(1, 6) * rng.choice([-1, 1])
        return f"−({fmt_poly(c1 * a_ + c2 * b_)})", -(c1 * a_ + c2 * b_)
    if kind == "letter":
        u = rng.choice([a_, x_]); m = rng.randint(1, 5) * rng.choice([-1, 1])
        inner = f"{u.name} {'+' if m > 0 else '−'} {abs(m) if abs(m) != 1 else ''}b"
        return f"{u.name}({inner})", u * (u + m * b_)
    if kind == "two":
      while True:
        k1, k2 = rng.randint(2, 5), rng.randint(2, 5); m1, m2 = rng.randint(1, 8), rng.randint(1, 8) * rng.choice([-1, 1])
        c1, c2 = rng.randint(1, 4), rng.randint(1, 4)
        e1 = c1 * a_ + m1; e2 = c2 * a_ + m2
        sign = 1 if rng.random() < 0.5 else -1
        s = f"{k1}({fmt_poly(e1)})" + (" + " if sign == 1 else " − ")
        res = k1 * e1 + sign * k2 * e2
        if res.has(a_) and sp.expand(res).coeff(a_) != 0:   # a-leddene skal ikke ta hverandre
            return s + f"{k2}({fmt_poly(e2)})", res
def g_gange_ut(rng):
    O = []
    usedt = set()
    def mk(kind):
        for _ in range(200):
            t, e = paren_expr(rng, kind)
            if t not in usedt: usedt.add(t); return part(t, fmt_poly(e))
    # sjekk at tekstform = sympyform
    O.append(opp("Gang ut parentesen.", [mk("simple"), mk("simple"), mk("twoVar")]))
    O.append(opp("Gang ut parentesen. Minus foran parentesen snur alle fortegnene.", [mk("minus"), mk("minus"), mk("minus")]))
    O.append(opp("Gang ut parentesen. Bokstaven foran ganges med hvert ledd.", [mk("letter") for _ in range(3)]))
    O.append(opp("Gang ut og trekk sammen.", [mk("two") for _ in range(3)]))
    ds = []
    for _ in range(3):
        h, w, k = rng.randint(2, 6), rng.randint(2, 7), rng.randint(2, 5)
        ds.append(part(f"Et rektangel er {h} høyt og x + {w} bredt. Skriv arealet som {h}(x + {w}), og gang ut parentesen. Regn så ut arealet når x = {k}.", f"{fmt_poly(h * (x_ + w))}, {h * (k + w)}"))
    O.append(opp("Areal.", ds))
    ut = opp("Utfordring", [part("Gang ut og trekk sammen: 2(x + 3) − (x − 4) + 3(2x − 1)", fmt_poly(2 * (x_ + 3) - (x_ - 4) + 3 * (2 * x_ - 1)))])
    t, e = paren_expr(rng, "two"); t2, e2 = paren_expr(rng, "simple")
    r = [rask("Gang ut og trekk sammen: " + t, "expr", fmt_poly(e), opts="noParen,maxTerms=2"), rask("Gang ut: " + t2, "expr", fmt_poly(e2), opts="noParen,maxTerms=2")]
    return dict(oppgaver=O, utfordring=ut, raske=r)

def fakt(terms):
    """terms: liste (coef, mono). Returnerer (utenfor, innenfor) som tekst."""
    g = 0
    for c, _ in terms: g = math.gcd(g, abs(c))
    common = {}
    vs = set(v for _, m in terms for v in m)
    for v in vs:
        mn = min(m.get(v, 0) for _, m in terms)
        if mn: common[v] = mn
    inner = []
    for c, m in terms:
        mm = {v: e - common.get(v, 0) for v, e in m.items() if e - common.get(v, 0) > 0}
        inner.append((c // g, mm))
    out = monostr(g, common) if (g > 1 or common) else ""
    return out, disp_poly_terms(inner)
def g_faktorisere(rng):
    O = []
    def keyf(t): 
        c, m = t
        return (0 if m else 1, sorted(m.items()))
    def lin(vars_, nt=2, maxg=9, maxe=1):
        for _ in range(2000):
            g = rng.randint(2, maxg)
            terms = []
            for i in range(nt):
                c = rng.randint(1, 6) * rng.choice([-1, 1])
                m = {}
                if i < nt - 1 or rng.random() < 0.6:
                    m = {rng.choice(vars_): rng.randint(1, maxe)}
                terms.append((c * g, m))
            if len(set(tuple(sorted(m.items())) for _, m in terms)) < nt: continue
            terms.sort(key=keyf)
            if terms[0][0] < 0: continue
            out, inner = fakt(terms)
            if not out: continue
            inner_terms = [(c // math.gcd(*[abs(cc) for cc, _ in terms]) , m) for c, m in terms]
            return disp_poly_terms(terms), out, inner, terms
    def fp(vars_, nt=2, maxg=9, maxe=1):
        t, o, i, _ = lin(vars_, nt, maxg, maxe); return part(t, f"{o}({i})")
    used = set()
    def fpu(*a, **k):
        for _ in range(100):
            x = fp(*a, **k)
            if x["text"] not in used: used.add(x["text"]); return x
    O.append(opp("Faktoriser så mye som mulig.", [fpu(["a", "b"]) for _ in range(3)]))
    O.append(opp("Faktoriser så mye som mulig.", [fpu(["x", "y"], 2, 12) for _ in range(3)]))
    O.append(opp("Faktoriser så mye som mulig. Sjekk ved å gange ut igjen.", [fpu(["a", "b"], 3, 6) for _ in range(3)]))
    O.append(opp("Faktoriser så mye som mulig. Ikke alle uttrykk har felles bokstaver.", [fpu(["a", "x"], 2, 6, 2) for _ in range(3)]))
    ds = []
    for g, k, u in rng.sample([(2, 2, 5), (3, 2, 4), (5, 2, 5), (3, 3, 2), (4, 2, 3), (2, 3, 4), (6, 2, 1)], 3):
        num = f"{g * k}x + {g * k * u}"
        assert sp.simplify(sym("(" + num + ")/" + str(k)) - (g * x_ + g * u)) == 0
        ds.append(part("{" + num + "|" + str(k) + "}", f"{g}x + {g * u}"))
    O.append(opp("Faktoriser telleren, og forkort.", ds))
    ut = opp("Utfordring", [part("Forkort {3x + 6y|x + 2y}. Faktoriser først.", "3"), part("Forkort {4a + 8|a + 2}.", "4")])
    assert sp.simplify(sym("(3x + 6y)/(x + 2y)") - 3) == 0 and sp.simplify(sym("(4a + 8)/(a + 2)") - 4) == 0
    import itertools
    def alts(terms):
        o, i = fakt(terms)
        g = 0
        for c, _ in terms: g = math.gcd(g, abs(c))
        common = {}
        for v in set(v for _, m in terms for v in m):
            mn = min(m.get(v, 0) for _, m in terms)
            if mn: common[v] = mn
        inner = [(c // g, {v: e - common.get(v, 0) for v, e in m.items() if e - common.get(v, 0) > 0}) for c, m in terms]
        n = lambda t: t.replace(" ", "").replace("−", "-").replace("·", "")
        res = set()
        for perm in itertools.permutations(inner):
            ins = disp_poly_terms(list(perm))
            res.add(n(f"{o}({ins})")); res.add(n(f"({ins}){o}"))
        return sorted(res)
    r = []
    for vs, nt, mg in [(["a", "b"], 2, 9), (["x", "y"], 2, 12)]:
        t, o, i, terms = lin(vs, nt, mg)
        r.append(rask("Faktoriser så mye som mulig: " + t, "alt", f"{o}({i})", alts=alts(terms)))
    return dict(oppgaver=O, utfordring=ut, raske=r)

def g_monstre(rng):
    O = []
    def seq(n=5): s = rng.randint(1, 9); d = rng.randint(2, 9); return [s + d * i for i in range(n)], s, d
    ds = []
    for _ in range(3):
        sq, s, d = seq(); nxt = [sq[-1] + d, sq[-1] + 2 * d]
        ds.append(part(f"{', '.join(map(str, sq))}, …", ", ".join(map(str, nxt))))
    O.append(opp("Finn de to neste tallene i rekka.", ds))
    ds = []
    for _ in range(3):
        sq, s, d = seq(4); k = s - d
        rule = f"{d}n" + (f" + {k}" if k > 0 else f" − {-k}" if k < 0 else "")
        ds.append(part(f"{', '.join(map(str, sq))}, …", rule))
    O.append(opp("Rekka følger en regel. Skriv regelen som et uttrykk for tall nummer n.", ds))
    ds = []
    for _ in range(3):
        d = rng.randint(2, 7); k = rng.randint(-4, 6); nn = rng.choice([10, 12, 20, 50, 100])
        rule = f"{d}n" + (f" + {k}" if k > 0 else f" − {-k}" if k < 0 else "")
        ds.append(part(f"Regelen for en rekke er {rule}. Hva er tall nummer {nn}?", d * nn + k))
    O.append(opp("Bruk regelen.", ds))
    ds = []
    for _ in range(3):
        d = rng.randint(2, 6); k = rng.randint(-3, 5); nn = rng.randint(10, 40)
        v = d * nn + k
        rule = f"{d}n" + (f" + {k}" if k > 0 else f" − {-k}" if k < 0 else "")
        ds.append(part(f"Regelen for en rekke er {rule}. Hvilket tall nummer i rekka er {v}?", nn))
    O.append(opp("Hvilket tall nummer er det? Løs den ved å tenke baklengs.", ds))
    ds = []
    for _ in range(3):
        base, d = rng.randint(3, 6), rng.choice([3, 4, 5]); nn = rng.choice([10, 20, 30])
        ds.append(part(f"Figur 1 er bygd av {base + d} fyrstikker. Hver ny figur trenger {d} fyrstikker mer enn den forrige. Hvor mange fyrstikker trenger figur {nn}?", base + d * nn))
    O.append(opp("Figurer.", ds))
    ut = opp("Utfordring", [part("Rekka 1, 4, 9, 16, 25, … øker ikke like mye hver gang. Skriv en regel for tall nummer n, og finn tall nummer 12.", "n^2, 144")])
    sq, s, d = seq(4); k = s - d
    sq2, s2, d2 = seq(4)
    rule = f"{d}n" + (f" + {k}" if k > 0 else f" − {-k}" if k < 0 else "")
    r = [rask(f"{', '.join(map(str, sq2))}, …  Hva er neste tall?", "num", sq2[-1] + d2),
         rask(f"Regelen for en rekke er {rule}. Hva er tall nummer 10?", "num", d * 10 + k)]
    return dict(oppgaver=O, utfordring=ut, raske=r)

def run_code(code):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf): exec(code, {})
    return buf.getvalue().strip().replace("\n", ", ")
def g_programmering(rng):
    O = []
    def cp(code, intro=None):
        out = run_code(code)
        return part((intro or ""), out, code=code.strip())
    a, b = rng.randint(2, 9), rng.randint(2, 9)
    O.append(opp("Les koden. Hva skriver programmet ut?", [
        cp(f"x = {a}\ny = {b}\nprint(x + y)"), cp(f"x = {a}\nx = x * 2\nprint(x)"), cp(f"a = {a}\nb = {b}\nc = a * b - {rng.randint(1, 5)}\nprint(c)")]))
    n = rng.randint(3, 5)
    O.append(opp("Løkker. Hva skriver programmet ut?", [
        cp(f"for i in range(1, {n + 1}):\n    print(i)"), cp(f"for i in range(1, {n + 1}):\n    print(i * {rng.randint(2, 5)})"), cp(f"for n in range(1, 6):\n    print({rng.randint(2, 5)} * n - {rng.randint(1, 3)})")]))
    O.append(opp("Variabler som endrer seg. Hva skriver programmet ut til slutt?", [
        cp(f"total = 0\nfor i in range(1, {n + 1}):\n    total = total + i\nprint(total)"),
        cp(f"x = {rng.randint(1, 4)}\nfor i in range({rng.randint(3, 5)}):\n    x = x * 2\nprint(x)"),
        cp(f"x = 100\nfor i in range({rng.randint(3, 5)}):\n    x = x - {rng.choice([5, 10, 15])}\nprint(x)")]))
    O.append(opp("Hvis-setninger. Hva skriver programmet ut?", [
        cp(f"x = {rng.randint(3, 9)}\nif x > 5:\n    print(\"stor\")\nelse:\n    print(\"liten\")"),
        cp(f"x = {rng.randint(1, 20)}\nif x % 2 == 0:\n    print(\"partall\")\nelse:\n    print(\"oddetall\")"),
        cp(f"for i in range(1, 7):\n    if i % 3 == 0:\n        print(i)")]))
    O.append(opp("Skriv selv. Løs oppgaven med en egen algoritme, og skriv den med ord eller kode.", [
        part("Lag en algoritme i Python, eller som en stegvis oppskrift med ord, som skriver ut de fem første tallene i rekka 3n − 1.", ", ".join(str(3 * i - 1) for i in range(1, 6))),
        part(f"Lag en algoritme som regner ut summen av tallene fra 1 til {rng.choice([10, 20, 100])}. (Test den med et lite tall først.)", None),
        part("Hva må du endre i denne algoritmen for å få ut de ti første tallene i rekka 4n − 1?", "range(1, 11)", code="for n in range(1, 6):\n    print(4 * n - 1)")]))
    O[-1]["deler"][1]["ans"] = str(sum(range(1, int(re.search(r"fra 1 til (\d+)", O[-1]["deler"][1]["text"])[1]) + 1)))
    ut = opp("Utfordring", [cp("x = 1\nfor i in range(10):\n    x = x * 2\nprint(x)", "Programmet dobler et tall ti ganger. Hva skriver det ut?")])
    code1 = f"x = {rng.randint(2, 6)}\nfor i in range({rng.randint(3, 4)}):\n    x = x * 2\nprint(x)"
    code2 = f"s = 0\nfor i in range(1, {rng.randint(4, 6)}):\n    s = s + i * 2\nprint(s)"
    r = [dict(q="Hva skriver programmet ut?", code=code1, type="num", ans=run_code(code1), alts=None, opts=""), dict(q="Hva skriver programmet ut?", code=code2, type="num", ans=run_code(code2), alts=None, opts="")]
    return dict(oppgaver=O, utfordring=ut, raske=r)

GEN = dict(forer=g_forer, regnerekkefolge=g_regnerekkefolge, negative=g_negative, regneregler=g_regneregler, potenser=g_potenser, kvadratrot=g_kvadratrot,
           primtall=g_primtall, brok=g_brok, tekst=g_tekst, bokstavuttrykk=g_bokstavuttrykk, **{"trekke-sammen": g_trekke_sammen, "gange-dele": g_gange_dele, "gange-ut": g_gange_ut}, faktorisere=g_faktorisere,
           monstre=g_monstre, programmering=g_programmering)

def build_all(seed=2026):
    out = {}
    for k, f in GEN.items():
        rng = random.Random(f"{seed}-{k}")
        out[k] = f(rng)
    return out

if __name__ == "__main__":
    import json
    d = build_all()
    for k, v in d.items():
        n = sum(len(o["deler"]) for o in v["oppgaver"]) + len(v["utfordring"]["deler"])
        print(k, n, "deloppgaver,", len(v["raske"]), "raske")
