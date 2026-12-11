"""Høy-oppgaver (vanskelige) for alle 16 delemner. Alle svar regnes ut i kode."""
import math, random
from fractions import Fraction as F
import sympy as sp
from tasks import (M, P, ans_str, ans_disp, ev, T, part, opp, pe, NAMES, fmt_poly as _fp, disp_poly_terms, monostr, sym, run_code)

def fmt_poly(e):
    e = sp.expand(e)
    return M(int(e)) if not e.free_symbols else _fp(e)


xs, ys = sp.symbols("x y")

def uniq(rng, makers, seen):
    out = []
    for mk in makers:
        for _ in range(300):
            p = mk()
            if p["text"] not in seen:
                seen.add(p["text"]); out.append(p); break
        else:
            raise RuntimeError("fant ikke unik oppgave")
    return out

def lin(a, b, v="x"):
    s = (("−" if a < 0 else "") + (str(abs(a)) if abs(a) != 1 else "") + v) if a else ""
    if b: s += (" − " if b < 0 else " + " if a else ("−" if b < 0 else "")) + str(abs(b))
    return s
def pr(s): return f"({s})"

# ---------------------------------------------------------------- forer
def h_forer(rng):
    seen = set(); O = []
    def a1():
        n = rng.choice([3, 4, 5, 6]); k = rng.randint(2, 4); p = rng.choice([100, 120, 140, 160]); m = rng.randint(3, 6); b = rng.choice([20, 25, 30, 35])
        for _ in range(500):
            if (k * p + m * b) % n == 0: break
            n = rng.choice([3, 4, 5, 6]); k = rng.randint(2, 4); p = rng.choice([100, 120, 140, 160]); m = rng.randint(3, 6); b = rng.choice([20, 25, 30, 35])
        return part(f"{n} venner kjøper {k} pizzaer til {p} kr og {m} brus til {b} kr. De deler regningen likt. Skriv ett regnestykke med brøkstrek og regn ut hva hver betaler.", F(k * p + m * b, n))
    def a2():
        s = rng.choice([500, 600, 800, 1000]); a = rng.randint(2, 5); p = rng.choice([89, 99, 119, 129]); b = rng.randint(3, 8); q = rng.choice([12, 15, 18, 25])
        return part(f"{rng.choice(NAMES)} har {s} kr. Hen kjøper {a} bøker til {p} kr og {b} blyanter til {q} kr. Skriv ett regnestykke og finn hvor mye hen har igjen.", s - a * p - b * q)
    def a3():
        a, b = rng.randint(18, 28), rng.randint(18, 28); p = rng.choice([40, 50, 60]); g = rng.choice([200, 300, 400])
        return part(f"To klasser skal på tur. Den ene har {a} elever og den andre {b}. Hver elev betaler {p} kr, og skolen gir {g} kr i tilskudd til turen. Hvor mye får turen til sammen?", (a + b) * p + g)
    O.append(opp("Skriv ett regnestykke med parentes og brøkstrek der det trengs. Regn ut.", uniq(rng, [a1, a2, a3], seen)))
    def b1():
        a, x, b = rng.randint(2, 9), rng.randint(2, 12), rng.randint(1, 20)
        return part(f"Finn tallet som mangler: {a} · ? + {b} = {a * x + b}", x)
    def b2():
        a, x, b = rng.randint(2, 9), rng.randint(2, 12), rng.randint(1, 20)
        return part(f"Finn tallet som mangler: {a} · (? − {b}) = {a * (x)}", x + b)
    def b3():
        a, x = rng.randint(2, 6), rng.randint(3, 12); b = rng.randint(1, 9)
        return part(f"Finn tallet som mangler: {{? + {b}|{a}}} = {x}", a * x - b)
    O.append(opp("Finn tallet som mangler. Tenk baklengs.", uniq(rng, [b1, b2, b3], seen)))
    def c1():
        p, r, n, s = rng.choice([450, 600, 800, 1200]), rng.choice([50, 100, 150]), rng.randint(2, 3), rng.choice([2000, 3000])
        return part(f"En jakke koster {p} kr. Prisen settes ned med {r} kr, og du kjøper {n} jakker. Du betaler med {s} kr. Hvor mye får du tilbake? Skriv ett regnestykke.", s - n * (p - r))
    def c2():
        w = rng.randint(3, 6); h = rng.choice([8, 10, 12]); sal = rng.choice([150, 160, 170]); n = rng.randint(2, 4); t = rng.choice([300, 400, 500])
        return part(f"{n} venner jobber {w} dager med {h} timer per dag til {sal} kr per time. De legger sammen pengene og kjøper en gave til {t} kr hver ({n} gaver). Hvor mye har de igjen til sammen?", n * w * h * sal - n * t)
    def c3():
        k = rng.choice([4, 5, 6]); per = rng.randint(2, 6); bus = k * rng.randint(30, 60); tur = rng.choice([40, 50, 60])
        return part(f"{k} lag med {per} spillere på hvert lag skal på cup. Bussen koster {bus * per} kr og deles likt mellom alle spillerne. Hver spiller betaler i tillegg {tur} kr i deltakeravgift. Hvor mye betaler hver spiller?", F(bus * per, k * per) + tur)
    O.append(opp("Flere steg. Skriv regnestykket først.", uniq(rng, [c1, c2, c3], seen)))
    return O

# ---------------------------------------------------------------- regnerekkefølge
def h_regnerekkefolge(rng):
    seen = set(); O = []
    O.append(pe(rng, seen, "Regn ut. Skriv én linje per steg.", [
        ("{@a + @b · @c|@d} + @e · (@f − @g)", dict(a=(1, 20), b=(2, 9), c=(2, 9), d=[2, 3, 4, 5, 6, 7], e=(2, 6), f=(5, 12), g=(1, 4)), lambda v: (v['a'] + v['b'] * v['c']) % v['d'] == 0),
        ("@a · (@b + @c · @d) − {@e|@f}", dict(a=(2, 6), b=(1, 9), c=(2, 5), d=(2, 5), e=[12, 18, 24, 30, 36], f=[2, 3, 4, 6]), lambda v: v['e'] % v['f'] == 0),
        ("{@a · (@b + @c) − @d|@e} + @f^2", dict(a=(2, 6), b=(2, 9), c=(2, 9), d=(1, 10), e=[2, 3, 4, 5, 7], f=(2, 5)), lambda v: (v['a'] * (v['b'] + v['c']) - v['d']) % v['e'] == 0)]))
    O.append(pe(rng, seen, "Nestede parenteser. Regn innenfra og ut.", [
        ("@a − (@b − (@c − @d))", dict(a=(10, 30), b=(8, 20), c=(5, 12), d=(1, 4)), lambda v: v['c'] > v['d']),
        ("@a · (@b + (@c − @d) · @e)", dict(a=(2, 5), b=(1, 9), c=(6, 12), d=(1, 5), e=(2, 4))),
        ("(@a + @b) · (@c − @d) − @e^2", dict(a=(1, 9), b=(1, 9), c=(6, 12), d=(1, 5), e=(2, 6)), lambda v: (v['a'] + v['b']) * (v['c'] - v['d']) > v['e'] ** 2)]))
    O.append(pe(rng, seen, "Regn ut. Forkort der det går.", [
        ("{@a^2 − @b^2|@a − @b} + @c · @d", dict(a=(5, 12), b=(2, 4), c=(2, 6), d=(2, 6))),
        ("{@a · @b + @a · @c|@a} − @d^2", dict(a=(2, 9), b=(2, 9), c=(2, 9), d=(2, 4)), lambda v: v['b'] + v['c'] > v['d'] ** 2),
        ("{(@a + @b)^2 − @c|@d} + @e", dict(a=(1, 6), b=(1, 6), c=(1, 9), d=[2, 3, 4, 5, 6, 7, 8, 9], e=(1, 9)), lambda v: ((v['a'] + v['b']) ** 2 - v['c']) % v['d'] == 0)]))
    return O

# ---------------------------------------------------------------- negative
def h_negative(rng):
    seen = set(); O = []
    O.append(pe(rng, seen, "Regn ut. Husk rekkefølgen og fortegnene.", [
        ("(−@a)^3 + @b · (−@c) · (−@d)", dict(a=(2, 4), b=(2, 6), c=(2, 5), d=(2, 5))),
        ("−@a^2 + (−@b)^2 − @c · (−@d)", dict(a=(2, 9), b=(2, 9), c=(2, 6), d=(2, 6))),
        ("{@a − (−@b)|−@c} · (−@d) + @e", dict(a=(2, 15), b=(2, 15), c=[2, 3, 4, 5, 6, 7], d=(2, 6), e=(1, 9)), lambda v: (v['a'] + v['b']) % v['c'] == 0)]))
    O.append(pe(rng, seen, "Regn ut. Pass på minus foran og inni parentesene.", [
        ("−(@a − @b) − (−@c + @d)", dict(a=(2, 15), b=(2, 15), c=(2, 12), d=(2, 12))),
        ("@a · (−@b + @c) − (−@d) · @e", dict(a=(2, 6), b=(2, 9), c=(2, 9), d=(2, 6), e=(2, 6))),
        ("{−@a · @b|@c} − (−@d)^2", dict(a=(2, 9), b=(2, 9), c=[2, 3, 4, 6, 8, 9], d=(2, 5)), lambda v: (v['a'] * v['b']) % v['c'] == 0)]))
    def d1():
        a, b, c = rng.randint(20, 80), rng.randint(2, 9), rng.randint(3, 8)
        return part(f"En ubåt er {a} m under havflaten, altså på −{a} m. Den stiger {b} m hvert minutt i {c} minutter. Hvor dypt er den da? Skriv svaret som et tall under 0.", -a + b * c)
    def d2():
        a, b, c, d = rng.randint(2, 12), rng.randint(2, 5), rng.randint(2, 6), rng.randint(3, 15)
        return part(f"Temperaturen var −{a} °C. Den falt {b} grader hver time i {c} timer, og steg deretter {d} grader. Hva er temperaturen nå?", -a - b * c + d)
    def d3():
        x, y = rng.randint(2, 9), rng.randint(2, 9)
        while x == y: y = rng.randint(2, 9)
        return part(f"Finn to tall som ganget med hverandre blir −{x * y}, og som til sammen er {y - x}. Skriv for eksempel «−3 og 8».", f"{M(-x)} og {y}")
    O.append(opp("Tekstoppgaver med negative tall.", uniq(rng, [d1, d2, d3], seen)))
    return O

# ---------------------------------------------------------------- regneregler
def h_regneregler(rng):
    seen = set(); O = []
    def a1():
        a, b = rng.choice([13, 17, 19, 23, 27, 37, 43]), rng.randint(11, 89)
        return part(f"Regn smart: {a} · {b} + {a} · {100 - b}", a * 100)
    def a2():
        a, b = rng.choice([13, 17, 19, 23, 27, 37]), rng.randint(51, 95)
        return part(f"Regn smart: {a} · {b} − {a} · {b - 10}", a * 10)
    def a3():
        a, b = rng.choice([6, 7, 8, 9, 12, 13]), rng.choice([4, 5, 25, 50])
        n = rng.randint(2, 9)
        return part(f"Regn smart ved å bytte rekkefølge: {a} · {b} · {n * 4 if b in (25, 50) else n * 5}", a * b * (n * 4 if b in (25, 50) else n * 5))
    O.append(opp("Regn smart. Bruk distributiv egenskap eller bytt rekkefølge.", uniq(rng, [a1, a2, a3], seen)))
    def b1():
        a = rng.randint(12, 49)
        return part(f"Regn i hodet med 100 − 1: {a} · 99", a * 99)
    def b2():
        a = rng.randint(12, 49)
        return part(f"Regn i hodet med 100 + 1: {a} · 101", a * 101)
    def b3():
        a = rng.choice([14, 16, 18, 22, 24, 26, 32, 34, 36])
        return part(f"Regn i hodet med 50 − 1: {a} · 49", a * 49)
    O.append(opp("Hoderegning. Skriv hvordan du tenkte.", uniq(rng, [b1, b2, b3], seen)))
    def c1():
        a, x = rng.choice([4, 5, 8, 20, 25]), rng.randint(6, 40)
        b, c = rng.choice([2, 3, 5, 10]), rng.randint(2, 9)
        return part(f"Finn tallet som mangler: {a * b} · {c * x} = {a} · ?", b * c * x)
    def c2():
        a, b, c = rng.randint(3, 9), rng.randint(3, 9), rng.randint(3, 9)
        return part(f"Finn tallet som mangler: {a} · {b} + {a} · {c} = {a} · (? + {c})", b)
    def c3():
        a, b = rng.randint(6, 19), rng.randint(6, 19)
        return part(f"Stemmer likheten? Regn ut begge sidene og svar ja eller nei: {a} · {b} − {a} = {a} · ({b} − 1)", "ja")
    O.append(opp("Finn tallet som mangler.", uniq(rng, [c1, c2, c3], seen)))
    return O

# ---------------------------------------------------------------- potenser
def h_potenser(rng):
    seen = set(); O = []
    def tp(t, **kw): return pe(rng, seen, "", [(t, kw["v"], kw.get("ok"))] if kw.get("ok") else [(t, kw["v"])], frac=kw.get("frac", False))["deler"][0]
    ds = []
    ds.append(tp("{@a^@b · @c^@d|@a^@e · @c^@f}", v=dict(a=[2, 3], b=(3, 5), c=[5, 7], d=(2, 3), e=(1, 3), f=(1, 3)), ok=lambda v: v['b'] > v['e'] and v['d'] > v['f'], frac=True))
    ds.append(tp("{@a^@b|@a^@c}", v=dict(a=[2, 3, 5], b=(1, 3), c=(4, 6)), ok=lambda v: v['c'] - v['b'] >= 2 and v['a'] ** (v['c'] - v['b']) <= 12 or (v['a'] == 2 and v['c'] - v['b'] <= 3), frac=True))
    ds.append(tp("@a^@b · @a^-@c", v=dict(a=[2, 3, 5], b=(1, 3), c=(3, 5)), ok=lambda v: v['c'] > v['b'] and v['a'] ** (v['c'] - v['b']) <= 12 or (v['a'] == 2 and v['c'] > v['b'] and v['c'] - v['b'] <= 3), frac=True))
    O.append(opp("Bruk potensreglene og regn ut. Svaret skal være en ferdig forkortet brøk eller et helt tall.", ds))
    O.append(pe(rng, seen, "Regn ut. Skriv én linje per steg.", [
        ("@a^0 + @b^2 · {@c^3|@c^2}", dict(a=(2, 9), b=(2, 5), c=(2, 6))),
        ("{@a^2 · @a^3|@a^4} − @b^2", dict(a=(3, 6), b=(2, 5)), lambda v: v['a'] > v['b'] ** 2 or True),
        ("@a · @b^2 − {@c^5|@c^3}", dict(a=(2, 6), b=(3, 7), c=(2, 5)), lambda v: v['a'] * v['b'] ** 2 > v['c'] ** 2)]))
    def w1():
        s = rng.randint(3, 9)
        return part(f"En terning har kantlengde {s} cm. Finn volumet, og finn hvor mange ganger større volumet blir hvis kantlengden dobles.", f"{s ** 3} cm³, 8 ganger")
    def w2():
        n = rng.randint(6, 10)
        return part(f"En bakteriekultur dobler seg hver time. Den starter med 1 bakterie. Hvor mange bakterier er det etter {n} timer? Skriv svaret som en potens og som et tall.", f"2^{n} = {2 ** n}")
    def w3():
        a, b = rng.choice([(3, 4), (2, 5), (2, 7), (4, 3), (5, 3), (3, 5)])
        big = f"{a}^{b}" if a ** b > b ** a else f"{b}^{a}"
        return part(f"Hvilket tall er størst: {a}^{b} eller {b}^{a}? Regn ut begge.", f"{a}^{b} = {a ** b}, {b}^{a} = {b ** a}. Størst: {big}")
    O.append(opp("Potenser i virkeligheten.", uniq(rng, [w1, w2, w3], seen)))
    return O

# ---------------------------------------------------------------- kvadratrot
def h_kvadratrot(rng):
    seen = set(); O = []
    O.append(pe(rng, seen, "Regn ut. Rottegnet virker som en parentes.", [
        ("@a · √[@b] − √[@c]", dict(a=(2, 6), b=[4, 9, 16, 25, 36, 49], c=[4, 9, 16, 25, 36, 49, 64, 81]), lambda v: v['a'] * math.isqrt(v['b']) > math.isqrt(v['c'])),
        ("{√[@a] · √[@b]|@c} + @d^2", dict(a=[2, 8, 18, 32, 50, 3, 12, 27], b=[2, 8, 18, 32, 50, 3, 12, 27], c=[2, 3, 4, 6, 9], d=(2, 5)), lambda v: math.isqrt(v['a'] * v['b']) ** 2 == v['a'] * v['b'] and (math.isqrt(v['a'] * v['b'])) % v['c'] == 0),
        ("√[@a + @b · @c] · @d − @e", dict(a=(1, 20), b=(2, 8), c=(2, 8), d=(2, 5), e=(1, 9)), lambda v: math.isqrt(v['a'] + v['b'] * v['c']) ** 2 == v['a'] + v['b'] * v['c'])]))
    O.append(pe(rng, seen, "Regn ut. Samle først under ett rottegn hvis det hjelper.", [
        ("√[@a] · √[@b]", dict(a=[2, 8, 18, 32, 50, 72], b=[2, 8, 18, 32, 50, 72]), lambda v: math.isqrt(v['a'] * v['b']) ** 2 == v['a'] * v['b']),
        ("{√[@a · @b]|√[@c]}", dict(a=[8, 12, 18, 20, 27, 45], b=[2, 3, 5, 6, 8, 12], c=[2, 3, 5, 6]), lambda v: math.isqrt(v['a'] * v['b'] // v['c']) ** 2 == v['a'] * v['b'] // v['c'] and (v['a'] * v['b']) % v['c'] == 0),
        ("√[@a^2 − @b^2]", dict(a=[5, 10, 13, 17, 25, 26], b=[3, 4, 5, 6, 8, 12, 15, 24]), lambda v: v['a'] > v['b'] and math.isqrt(v['a'] ** 2 - v['b'] ** 2) ** 2 == v['a'] ** 2 - v['b'] ** 2)]))
    def b1():
        s = rng.choice([4, 5, 6, 7, 8, 9, 10, 12])
        return part(f"Et kvadrat har areal {s * s} cm². Finn omkretsen.", 4 * s)
    def b2():
        s = rng.choice([6, 8, 10, 12, 15]);
        return part(f"Et kvadrat har omkrets {4 * s} cm. Hvor stort er arealet?", s * s)
    def b3():
        a = rng.choice([(3, 4), (6, 8), (5, 12), (8, 15)])
        return part(f"Utfordring (9. trinn): En rettvinklet trekant har kateter {a[0]} cm og {a[1]} cm. Bruk Pytagoras og finn hypotenusen.", math.isqrt(a[0] ** 2 + a[1] ** 2))
    O.append(opp("Areal og lengde.", uniq(rng, [b1, b2, b3], seen)))
    def c1():
        n = rng.choice([20, 40, 60, 70, 90, 150, 200])
        lo = math.isqrt(n)
        return part(f"Mellom hvilke to hele tall ligger √[{n}]? Skriv for eksempel «5 og 6».", f"{lo} og {lo + 1}")
    def c2():
        a, b = rng.choice([(9, 16), (36, 64), (25, 144), (16, 9), (4, 9)])
        return part(f"Regn ut √[{a} + {b}] og √[{a}] + √[{b}]. Er de like? Svar med begge tallene og ja eller nei.", f"{math.isqrt(a + b) if math.isqrt(a + b) ** 2 == a + b else 'ikke et helt tall'} og {math.isqrt(a) + math.isqrt(b)}, nei")
    def c3():
        n = rng.choice([2, 3, 5, 6, 7])
        return part(f"Bruk lommeregner. Finn √[{n}] og rund av til to desimaler.", f"{math.sqrt(n):.2f}".replace(".", ","))
    O.append(opp("Overslag og kontroll.", uniq(rng, [c1, c2, c3], seen)))
    return O

# ---------------------------------------------------------------- primtall
def fac_str(n):
    f = sp.factorint(n)
    return " · ".join(f"{p}^{e}" if e > 1 else str(p) for p, e in sorted(f.items()))
def h_primtall(rng):
    seen = set(); O = []
    def a1(): n = rng.choice([360, 504, 540, 600, 756, 900, 1176, 1200, 1470, 1764, 2520]); return part(f"Primtallsfaktoriser {n}. Bruk potenser.", fac_str(n))
    O.append(opp("Primtallsfaktoriser. Skriv svaret med potenser, for eksempel 2^2 · 3.", [part(f"Primtallsfaktoriser {n}.", fac_str(n)) for n in rng.sample([360, 504, 540, 600, 756, 900, 1176, 1200, 1470, 1764, 2520], 3)]))
    def b1():
        a, b = rng.choice([(36, 48), (84, 126), (60, 150), (90, 120), (72, 108), (140, 210)])
        return part(f"Finn største felles faktor av {a} og {b}. Bruk primtallsfaktorisering.", math.gcd(a, b))
    def b2():
        a, b = rng.choice([(12, 18), (14, 21), (20, 30), (24, 36), (18, 45), (16, 40)])
        return part(f"Finn minste felles multiplum av {a} og {b}. Bruk primtallsfaktorisering.", a * b // math.gcd(a, b))
    def b3():
        n = rng.choice([72, 98, 108, 200, 180, 300, 450, 252])
        f = sp.factorint(n); k = 1
        for p, e in f.items():
            if e % 2: k *= p
        return part(f"Hva er det minste tallet du kan gange {n} med for å få et kvadrattall?", k)
    O.append(opp("Felles faktorer.", uniq(rng, [b1, b2, b3], seen)))
    def c1():
        a, b = rng.choice([(84, 126), (180, 252), (150, 210), (96, 132), (225, 270), (264, 308)])
        g = math.gcd(a, b)
        return part(f"Forkort brøken ved hjelp av primtallsfaktorisering: {{{a}|{b}}}", ans_str(F(a, b)))
    def c2():
        n = rng.choice([91, 119, 133, 143, 187, 221, 253])
        p = sp.factorint(n)
        return part(f"Er {n} et primtall? Hvis ikke, skriv det som et produkt av primtall.", f"Nei, {fac_str(n)}")
    def c3():
        n = rng.choice([97, 101, 103, 107, 109, 113])
        return part(f"Er {n} et primtall? Test om noen av primtallene 2, 3, 5, 7 går opp. Svar ja eller nei.", "ja" if sp.isprime(n) else "nei")
    O.append(opp("Brøk og primtall.", uniq(rng, [c1, c2, c3], seen)))
    return O

# ---------------------------------------------------------------- brøk
def h_brok(rng):
    seen = set(); O = []
    def fr():
        while True:
            a, b = rng.randint(1, 9), rng.randint(2, 9)
            if math.gcd(a, b) == 1 and a != b: return F(a, b)
    def ok(x): return x.denominator <= 12 and abs(x.numerator) <= 40
    def k1():
        for _ in range(2000):
            p, q, r = fr(), fr(), fr(); x = p * q / r
            t = f"{ans_disp(p)} · {ans_disp(q)} delt på {ans_disp(r)}"
            if ok(x) and t not in seen: seen.add(t); return part(t, x)
    def k2():
        for _ in range(2000):
            p, q, r = fr(), fr(), fr(); x = p + q * r
            t = f"{ans_disp(p)} + {ans_disp(q)} · {ans_disp(r)}"
            if ok(x) and t not in seen: seen.add(t); return part(t, x)
    def k3():
        for _ in range(2000):
            p, q, r = fr(), fr(), fr(); x = p * (q + r)
            t = f"{ans_disp(p)} · ({ans_disp(q)} + {ans_disp(r)})"
            if ok(x) and t not in seen: seen.add(t); return part(t, x)
    O.append(opp("Regn ut og forkort. Skriv alle steg.", [k1(), k2(), k3()]))
    def b1():
        n = rng.choice([60, 120, 180, 240]); a, b = rng.choice([(3, 4), (3, 5), (2, 5), (4, 5)]), rng.choice([2, 3, 4, 5, 6])
        a = rng.choice([2, 3, 4, 5]);
        return part(f"Du har {n} kr. Du bruker {{1|{a}}} på mat og {{1|{b if b != a else b + 1}}} på klær. Hvor mye har du igjen?", F(n) - F(n, a) - F(n, b if b != a else b + 1))
    def b2():
        for _ in range(500):
            a, b = rng.choice([(2, 3), (3, 4), (3, 5), (4, 5), (2, 5), (3, 8), (1, 2), (1, 3)]), rng.choice([(1, 4), (1, 5), (1, 6), (1, 3), (1, 8)])
            rest = 1 - F(*a) - F(1, b[1])
            if 0 < rest and rest.denominator <= 12 and rest.numerator <= 40:
                return part(f"I en klasse er {{{a[0]}|{a[1]}}} av elevene med på fotball, og {{1|{b[1]}}} av elevene er med på håndball. Ingen er med på begge. Hvor stor del av klassen er med på ingen av delene? Svar som ferdig forkortet brøk.", ans_str(rest))
    def b3():
        n = rng.choice([40, 60, 80, 120, 240]);
        return part(f"Du bruker {{1|3}} av pengene på mat. Av resten bruker du {{1|4}} på klær. Du har {n} kr før du handler. Hvor mye har du igjen?", F(n) * F(2, 3) * F(3, 4))
    O.append(opp("Brøk i hverdagen.", uniq(rng, [b1, b2, b3], seen)))
    O.append(pe(rng, seen, "Forkort. Primtallsfaktoriser teller og nevner først.", [
        ("{@a · @b|@c · @d}", dict(a=[12, 18, 20, 24, 35], b=[14, 15, 16, 21, 27], c=[15, 21, 28, 30, 36], d=[8, 9, 10, 12]), lambda v: F(v['a'] * v['b'], v['c'] * v['d']).denominator <= 12 and F(v['a'] * v['b'], v['c'] * v['d']).denominator > 1),
        ("{@a · @b · @c|@d · @e}", dict(a=[6, 10, 14, 15], b=[3, 5, 7, 9], c=[4, 6, 8, 10], d=[12, 15, 18, 20, 21], e=[8, 9, 10, 14]), lambda v: F(v['a'] * v['b'] * v['c'], v['d'] * v['e']).denominator <= 12 and F(v['a'] * v['b'] * v['c'], v['d'] * v['e']).denominator > 1),
        ("{@a · @b|@c} · {@d|@e}", dict(a=[8, 12, 14, 18], b=[9, 10, 15, 21], c=[6, 12, 15, 20], d=[5, 7, 9, 15], e=[4, 6, 8, 12]), lambda v: F(v['a'] * v['b'] * v['d'], v['c'] * v['e']).denominator <= 12 and F(v['a'] * v['b'] * v['d'], v['c'] * v['e']).denominator > 1)], frac=True))
    return O

# ---------------------------------------------------------------- tekst
def h_tekst(rng):
    seen = set(); O = []
    def a1():
        n = rng.choice(NAMES); a, p, b, q = rng.randint(2, 5), rng.choice([20, 25, 30, 35, 40]), rng.randint(2, 4), rng.choice([15, 18, 22, 45]); s = 500
        return part(f"{n} kjøper {a} kg epler til {p} kr per kilo og {b} kg pærer til {q} kr per kilo. Hen betaler med en femhundrelapp. Hvor mye får hen tilbake?", s - a * p - b * q)
    def a2():
        k = rng.choice([20, 24, 28, 30, 32]); a, b = rng.choice([(3, 4), (2, 3), (1, 2)]), 0
        pk = F(*a) * k
        if pk.denominator != 1: pk = F(k // 4 * 3)
        return part(f"{{3|4}} av elevene i en klasse på {k} er jenter. Hvor mange flere jenter enn gutter er det i klassen?", F(3 * k, 4) - F(k, 4))
    def a3():
        v1, h1, v2, h2 = rng.choice([(60, 2, 90, 2), (50, 3, 70, 2), (80, 2, 60, 3), (70, 3, 90, 2), (40, 3, 60, 2)])
        return part(f"En bil kjører {v1} km i timen i {h1} timer og så {v2} km i timen i {h2} timer. Hva er gjennomsnittsfarten (km i timen) for hele turen?", F(v1 * h1 + v2 * h2, h1 + h2)) if (v1 * h1 + v2 * h2) % (h1 + h2) == 0 else a3()
    O.append(opp("Flere steg. Skriv regnestykkene, og svar med en setning.", uniq(rng, [a1, a2, a3], seen)))
    def b1():
        a, w, p, d = rng.choice([200, 250, 300]), rng.randint(8, 14), rng.choice([2500, 3000, 3500]), rng.choice([89, 129, 149])
        return part(f"Du sparer {a} kr hver uke i {w} uker. Så kjøper du en mobil til {p} kr og to deksler til {d} kr hvert. Hvor mye mangler eller har du til overs? Svar med minus hvis du mangler penger.", a * w - p - 2 * d)
    def b2():
        n, p, r = rng.choice([4, 5, 6]), rng.choice([120, 150, 180]), rng.choice([20, 30, 40])
        return part(f"{n} venner leier en hytte i 3 netter. Natten koster {p * n} kr. De får {r} kr i rabatt per natt. Hvor mye betaler hver person til sammen?", F(3 * (p * n - r), n)) if (3 * (p * n - r)) % n == 0 else b2()
    def b3():
        a, b, c = rng.randint(3, 6), rng.randint(2, 4), rng.randint(2, 5)
        return part(f"I hver eske er det {a} rader med {b + 4} sjokolader i hver rad. Butikken hadde 12 esker, og {c} esker er solgt. Hvor mange sjokolader er det igjen?", (12 - c) * a * (b + 4))
    O.append(opp("Hverdagsregning.", uniq(rng, [b1, b2, b3], seen)))
    return O

# ---------------------------------------------------------------- algebra
def evab(txt, **vals):
    return sp.nsimplify(sym(txt).subs({sp.Symbol(k): v for k, v in vals.items()}))

def h_bokstavuttrykk(rng):
    seen = set(); O = []
    exprs = ["3a^2 − 2ab + b^2", "{a^2 + b^2|2} − ab", "2(a + b)^2 − 3ab", "a^2 − b^2 + 2ab", "{a · b|2} + 3a − b^2", "4a − {b^2|3} + 2ab"]
    ds = []
    pool = list(exprs); rng.shuffle(pool)
    for e in pool:
        for _ in range(100):
            u, v = rng.randint(2, 6), rng.randint(2, 6)
            val = evab(e, a=u, b=v)
            if val.is_Integer and 0 < abs(val) < 200 and u != v and (e, u, v) not in seen:
                seen.add((e, u, v)); ds.append(part(f"Finn verdien av {e} når a = {u} og b = {v}.", int(val))); break
        if len(ds) == 3: break
    O.append(opp("Sett inn og regn ut. Pass på potenser og brøkstreker.", ds))
    def b1():
        f1, k1, f2, k2 = rng.choice([(100, 4, 40, 6), (150, 5, 50, 10), (60, 3, 24, 6), (200, 8, 100, 12), (90, 5, 30, 8)])
        x = F(f1 - f2, k2 - k1)
        return part(f"Taxi A tar {f1} kr i startpris og {k1} kr per km. Taxi B tar {f2} kr i startpris og {k2} kr per km. Skriv et uttrykk for prisen hos hver, og finn hvor mange km turen må være for at de skal koste like mye.", f"{f1} + {k1}x og {f2} + {k2}x, {ans_str(x)} km") if x.denominator == 1 else b1()
    def b2():
        a, b, c = rng.randint(2, 6), rng.randint(2, 6), rng.randint(2, 6)
        return part(f"Et rektangel har lengde (x + {a}) og bredde {b}. Skriv et uttrykk for omkretsen, og regn ut omkretsen når x = {c}.", f"{fmt_poly(2 * (xs + a) + 2 * b)}, {2 * (c + a) + 2 * b}")
    def b3():
        u, v = rng.randint(2, 7), rng.randint(2, 7)
        while u == v: v = rng.randint(2, 7)
        return part(f"Regn ut (a + b)^2 og a^2 + b^2 når a = {u} og b = {v}. Er de like? Svar med begge tallene og ja eller nei.", f"{(u + v) ** 2} og {u * u + v * v}, nei")
    O.append(opp("Uttrykk i praksis.", uniq(rng, [b1, b2, b3], seen)))
    def c1():
        a = rng.randint(3, 9)
        return part(f"En mobilplan koster 199 kr i måneden pluss {a} kr per GB utover 5 GB. Skriv et uttrykk for prisen når du bruker x GB over 5 GB, og regn ut prisen når du bruker 12 GB totalt.", f"199 + {a}x, {199 + a * 7} kr")
    def c2():
        a, b = rng.randint(2, 6), rng.randint(2, 6)
        return part(f"Tre tall er x, x + {a} og 2x − {b}. Skriv et uttrykk for summen, og regn ut summen når x = 10.", f"{fmt_poly(xs + xs + a + 2 * xs - b)}, {4 * 10 + a - b}")
    def c3():
        n = rng.randint(3, 8)
        return part(f"Ei rekke har tallene n, n + 2, n + 4. Skriv et uttrykk for summen av de tre tallene, og regn ut summen når n = {n}.", f"3n + 6, {3 * n + 6}")
    O.append(opp("Bygg uttrykket selv.", uniq(rng, [c1, c2, c3], seen)))
    return O

def h_trekke_sammen(rng):
    from tasks import poly_sum
    seen = set(); O = []
    def mk(vs, n, me):
        def f():
            t, r = poly_sum(rng, vs, n, me)
            return part(t, r)
        return f
    O.append(opp("Trekk sammen. Mange ledd, men like ledd kan trekkes sammen.", uniq(rng, [mk(["a", "b"], 6, 2), mk(["a", "b"], 6, 2), mk(["x", "y"], 7, 2)], seen)))
    O.append(opp("Trekk sammen. Her er det tre ulike bokstaver.", uniq(rng, [mk(["a", "b", "c"], 6, 1), mk(["a", "b", "c"], 7, 1), mk(["x", "y", "z"], 7, 1)], seen)))
    def ev_part():
        for _ in range(100):
            t, r = poly_sum(rng, ["a", "b"], 5, 2)
            u, v = rng.randint(2, 4), rng.randint(2, 4)
            val = evab(r, a=u, b=v)
            if t not in seen and val.is_Integer:
                seen.add(t); return part(f"Trekk sammen: {t}. Regn så ut verdien når a = {u} og b = {v}.", f"{r}, {int(val)}")
    O.append(opp("Trekk sammen og sett inn.", [ev_part(), ev_part(), ev_part()]))
    return O

def mono(c, d): return (c, d)
def h_gange_dele(rng):
    seen = set(); O = []
    def rmono(maxe=2, vars_="ab", cmax=6, cmin=1):
        d = {}
        for v in vars_:
            e = rng.randint(0, maxe)
            if e: d[v] = e
        if not d: d[vars_[0]] = 1
        return rng.randint(cmin, cmax), d
    def msym(c, d): return c * sp.prod([sp.Symbol(v) ** e for v, e in d.items()])
    def split(c, d):
        """del c·d i to faktorer"""
        d1, d2 = {}, {}
        for v, e in d.items():
            e1 = rng.randint(0, e)
            if e1: d1[v] = e1
            if e - e1: d2[v] = e - e1
        divs = [k for k in range(1, c + 1) if c % k == 0]
        c1 = rng.choice(divs)
        return (c1, d1), (c // c1, d2)
    def frac1():
        for _ in range(500):
            cd, dd = rmono(2, "ab", 4)
            cr, dr = rmono(2, "ab", 4)
            # teller = svar · nevner
            num_c = cd * cr; num_d = {}
            for v in "ab":
                e = dr.get(v, 0) + dd.get(v, 0)
                if e: num_d[v] = e
            if cd < 2 or sum(dd.values()) < 2 or not dr or sum(num_d.values()) > 6 or cr == 1 and len(dr) == 1 and False: continue
            n1, n2 = split(num_c, num_d)
            if not n1[1] or not n2[1]: continue
            top = f"{monostr(*n1)} · {monostr(*n2)}" if n1[0] != 1 or True else ""
            txt = f"{{{top}|{monostr(cd, dd)}}}"
            if txt in seen: continue
            seen.add(txt)
            return part("Regn ut: " + txt, fmt_poly(msym(cr, dr)))
        raise RuntimeError
    def frac2():
        for _ in range(500):
            cd, dd = rmono(1, "ab", 5, 2)
            n = rng.choice([2, 3])
            terms = []
            for _i in range(n):
                cr, dr = rmono(2, "ab", 6)
                nd = dict(dd)
                for v, e in dr.items(): nd[v] = nd.get(v, 0) + e
                terms.append((cr * cd, nd, cr, dr))
            if len({tuple(sorted(t[3].items())) for t in terms}) < n: continue
            top = disp_poly_terms([(t[0] * rng.choice([1, 1, -1]) if False else t[0], t[1]) for t in terms])
            txt = f"{{{top}|{monostr(cd, dd)}}}"
            if txt in seen or sum(max(t[1].values()) for t in terms) > 8: continue
            seen.add(txt)
            ans = sum(msym(t[2], t[3]) for t in terms)
            return part("Regn ut: " + txt, fmt_poly(ans))
        raise RuntimeError
    def mix():
        for _ in range(500):
            c1, d1 = rmono(2, "ab", 5); c2, d2 = rmono(2, "ab", 5)
            cd, dd = rmono(1, "ab", 3, 2); cr, dr = rmono(2, "ab", 4)
            nd = dict(dd)
            for v, e in dr.items(): nd[v] = nd.get(v, 0) + e
            txt = f"{monostr(c1, d1)} · {monostr(c2, d2)} − {{{monostr(cd * cr, nd)}|{monostr(cd, dd)}}}"
            if txt in seen: continue
            val = msym(c1 * c2, {v: d1.get(v, 0) + d2.get(v, 0) for v in "ab" if d1.get(v, 0) + d2.get(v, 0)}) - msym(cr, dr)
            if val == 0: continue
            seen.add(txt)
            return part("Regn ut og trekk sammen: " + txt, fmt_poly(val))
        raise RuntimeError
    O.append(opp("Forkort. Skriv ut faktorene hvis du vil.", [frac1(), frac1(), frac1()]))
    O.append(opp("Forkort hvert ledd i telleren for seg.", [frac2(), frac2(), frac2()]))
    O.append(opp("Gang, del og trekk sammen.", [mix(), mix(), mix()]))
    return O

def h_gange_ut(rng):
    seen = set(); O = []
    def c3(): return rng.choice([i for i in range(-5, 6) if i])
    def p1():
        for _ in range(200):
            a, b, c, d, e, f, g = rng.randint(2, 5), rng.randint(1, 5), rng.randint(1, 6), rng.randint(2, 4), rng.randint(1, 4), rng.randint(1, 6), rng.randint(1, 9)
            txt = f"{a}({lin(b, c)}) − {d}({lin(e, -f)}) + {g}"
            if txt in seen: continue
            seen.add(txt); return part("Gang ut og trekk sammen: " + txt, fmt_poly(a * (b * xs + c) - d * (e * xs - f) + g))
    def p2():
        for _ in range(200):
            a, b, c = rng.randint(1, 5), rng.randint(2, 6), rng.randint(2, 6)
            txt = f"x(x + {a}) − {b}(x − {c})"
            if txt in seen: continue
            seen.add(txt); return part("Gang ut og trekk sammen: " + txt, fmt_poly(xs * (xs + a) - b * (xs - c)))
    def p3():
        for _ in range(200):
            a, b, c, d = rng.randint(2, 4), rng.randint(1, 5), rng.randint(2, 4), rng.randint(1, 5)
            txt = f"{a}x({c}x − {b}) − ({d}x − 2x^2)"
            if txt in seen: continue
            seen.add(txt); return part("Gang ut og trekk sammen: " + txt, fmt_poly(a * xs * (c * xs - b) - (d * xs - 2 * xs ** 2)))
    O.append(opp("Gang ut og trekk sammen. Pass på minus foran parentesene.", [p1(), p1(), p2() if rng.random() < .5 else p3()]))
    def q(a_, b_):
        def f():
            for _ in range(200):
                a, b = rng.choice(a_), rng.choice(b_)
                return a, b
        return f
    ds = []
    forms = []
    for _ in range(300):
        a, b, c, d = rng.choice([1, 1, 2, 3]), rng.choice([-5, -4, -3, -2, 1, 2, 3, 4, 5]), rng.choice([1, 1, 2]), rng.choice([-4, -3, -2, 1, 2, 3, 4])
        txt = f"({lin(a, b)})({lin(c, d)})"
        if txt in seen: continue
        seen.add(txt); forms.append(part("Utfordring (10. trinn): Gang sammen parentesene og trekk sammen: " + txt, fmt_poly((a * xs + b) * (c * xs + d))))
        if len(forms) == 3: break
    O.append(opp("Gang sammen parentesene. Hvert ledd i den ene parentesen ganges med hvert ledd i den andre.", forms))
    def r1():
        a, b, k = rng.randint(2, 6), rng.randint(2, 6), rng.randint(2, 5)
        return part(f"Et rektangel er (x + {a}) langt og (x + {b}) bredt. Skriv arealet som et produkt, gang ut parentesene, og regn ut arealet når x = {k}.", f"(x + {a})(x + {b}) = {fmt_poly((xs + a) * (xs + b))}, {(k + a) * (k + b)}")
    def r2():
        a, b, c = rng.randint(2, 5), rng.randint(2, 5), rng.randint(1, 3)
        return part(f"En terrasse er (x + {a}) m lang og {b} m bred. Rundt hele terrassen legges det en kant som er {c} m bred på alle sider. Skriv et uttrykk for arealet av terrassen med kant, og gang ut.", fmt_poly((xs + a + 2 * c) * (b + 2 * c)))
    def r3():
        a, b = rng.randint(2, 6), rng.randint(1, 5)
        return part(f"Et rektangel er x + {a} langt og {b}x bredt. Skriv et uttrykk for arealet, gang ut, og regn ut arealet når x = 3.", f"{fmt_poly(sp.expand((xs + a) * b * xs))}, {(3 + a) * b * 3}")
    O.append(opp("Areal og parenteser.", uniq(rng, [r1, r2, r3], seen)))
    return O

def h_faktorisere(rng):
    seen = set(); O = []
    a_, b_ = sp.symbols("a b")
    def common():
        g = rng.choice([1, 2, 3, 4, 5, 6])
        m = rng.choice([{}, {"a": 1}, {"x": 1}, {"a": 1}, {"b": 1}])
        if g == 1 and not m: g = 2
        return g, m
    def mk_poly():
        for _ in range(500):
            g, m = common()
            inner = rng.choice([[(1, {"a": 1}), (rng.choice([-1, 1]) * rng.randint(1, 4), {})], [(rng.randint(1, 4), {"a": 1}), (rng.choice([-1, 1]) * rng.randint(1, 5), {})], [(rng.randint(1, 4), {"a": 1}), (rng.choice([-1, 1]) * rng.randint(1, 4), {"b": 1})], [(rng.randint(1, 3), {"a": 1}), (rng.randint(1, 3) * rng.choice([-1, 1]), {"b": 1}), (rng.randint(1, 4) * rng.choice([-1, 1]), {})]])
            if "x" in m: m = {"a": 1}
            if not m and len(inner) < 3: continue
            terms = []
            for c, mm in inner:
                nm = dict(mm)
                for v, e in m.items(): nm[v] = nm.get(v, 0) + e
                terms.append((c * g, nm))
            if math.gcd(*[abs(c) for c, _ in inner]) != 1 and len(inner) > 1: continue
            if len({tuple(sorted(mm.items())) for _, mm in terms}) < len(terms): continue
            txt = disp_poly_terms(terms)
            if txt in seen: continue
            seen.add(txt)
            out = monostr(g, m) if (g > 1 or m) else ""
            return txt, f"{out}({disp_poly_terms(inner)})", g, m, inner
        raise RuntimeError
    ds = []
    for _ in range(3):
        txt, ans, *_ = mk_poly()
        ds.append(part("Faktoriser så mye som mulig: " + txt, ans))
    O.append(opp("Faktoriser så mye som mulig. Se etter felles tall, og felles bokstaver når det finnes.", ds))
    ds = []
    for _ in range(3):
        for _t in range(200):
            txt, ans, g, m, inner = mk_poly()
            if not m: continue
            d = rng.choice([x for x in range(1, g + 1) if g % x == 0 and x > 1] or [1])
            dm = dict(m) if rng.random() < .5 else {}
            den = monostr(d, dm)
            res = sp.Rational(g, d) * msym2(m, dm) * sum(msym2(mm, {}) * c for c, mm in inner)
            if not sp.expand(res).is_polynomial(a_, b_, xs):
                continue
            ex = sp.cancel(res)
            if any(sp.Poly(ex, *sorted(ex.free_symbols, key=lambda s: s.name)).coeffs()[i].q != 1 for i in range(len(sp.Poly(ex, *sorted(ex.free_symbols, key=lambda s: s.name)).coeffs()))):
                continue
            ftxt = f"{{{txt}|{den}}}"
            if ftxt in seen: continue
            seen.add(ftxt); ds.append(part("Forkort ved å faktorisere telleren først: " + ftxt, fmt_poly(ex))); break
        else:
            raise RuntimeError
    O.append(opp("Forkort brøkene. Faktoriser først.", ds))
    def f3():
        for _ in range(200):
            g, m = common(); k = rng.choice([1, 2, 3])
            c, d = rng.randint(2, 5), rng.randint(1, 5)
            inner = f"{lin(1, d)}"
            top = f"{monostr(g, {'x': 1})}({inner})".replace("(x", "(x") if False else None
            e = sp.expand(g * xs * (xs + d))
            txt = f"{{{fmt_poly(e)}|x + {d}}}"
            if txt in seen: continue
            seen.add(txt); return part("Forkort. Faktoriser telleren først: " + txt, fmt_poly(g * xs))
    def f4():
        for _ in range(200):
            a, b = rng.randint(2, 4), rng.randint(2, 6); k = rng.randint(2, 3)
            txt = f"{{{a * k}x + {b * k * a}|{a * 2}x + {2 * a * b}}}"
            e = sp.cancel(sp.Rational(1, 1) * (a * k * xs + b * k * a) / (a * 2 * xs + 2 * a * b))
            if txt in seen: continue
            seen.add(txt); return part("Forkort. Faktoriser teller og nevner først: " + txt, ans_str(F(k, 2)))
    O.append(opp("Forkort brøkene helt.", [f3(), f3(), f4()]))
    return O

def msym2(m, extra):
    d = dict(m)
    for v, e in extra.items(): d[v] = d.get(v, 0) - e
    return sp.prod([sp.Symbol(v) ** e for v, e in d.items()]) if d else sp.Integer(1)

# ---------------------------------------------------------------- mønstre og programmering
def h_monstre(rng):
    seen = set(); O = []
    def a1():
        c = rng.randint(2, 6); n = rng.randint(10, 25)
        return part(f"Rekka 1 + {c}, 4 + {c}, 9 + {c}, 16 + {c}, … (altså {1 + c}, {4 + c}, {9 + c}, {16 + c}, …) følger en regel. Skriv regelen for tall nummer n, og finn tall nummer {n}.", f"n^2 + {c}, {n * n + c}")
    def a2():
        n = rng.choice([10, 12, 15, 20])
        return part(f"Trekanttallene er 1, 3, 6, 10, 15, … (hver gang legger vi til ett mer enn sist). Finn tall nummer {n}. Tips: tall nummer n er {{n(n + 1)|2}}.", n * (n + 1) // 2)
    def a3():
        a, d = rng.randint(2, 6), rng.randint(3, 7); n = rng.choice([10, 20])
        return part(f"Rekka {a}, {a + d}, {a + 2 * d}, … øker like mye hver gang. Finn summen av de {n} første tallene.", sum(a + d * i for i in range(n)))
    O.append(opp("Rekker og regler.", uniq(rng, [a1, a2, a3], seen)))
    def b1():
        a, b = rng.randint(3, 6), rng.randint(2, 5); k = rng.randint(30, 80)
        return part(f"Figur 1 har {a + b} ruter. Hver ny figur har {b} ruter mer enn forrige. Skriv en regel for antall ruter i figur n, og finn hvilken figur som har {a + b * k} ruter.", f"{b}n + {a}, figur {k}")
    def b2():
        k = rng.randint(4, 9)
        return part(f"Figur n er et kvadrat med n ruter langs hver side. Hvor mange ruter er det i figur {k}, og hvor mange flere er det enn i figur {k - 1}?", f"{k * k}, {2 * k - 1}")
    def b3():
        n = rng.randint(5, 12)
        return part(f"Figur 1 har 1 kule, figur 2 har 3 kuler, figur 3 har 5 kuler, og slik fortsetter det. Skriv en regel for antall kuler i figur n, og finn antall kuler i figur {n}.", f"2n − 1, {2 * n - 1}")
    O.append(opp("Figurmønstre.", uniq(rng, [b1, b2, b3], seen)))
    def c1():
        a = rng.choice([3, 5, 7]);
        t = rng.randint(30, 60)
        n = 0
        while 3 * n * n <= 1000 + 400 * 0: n += 1
        return part("Regelen for en rekke er 3n^2. Hvilket er det første tallet i rekka som er større enn 1000? Hvilket tall nummer er det?", f"{3 * n * n} (tall nummer {n})")
    def c2():
        a = rng.randint(2, 6); b = rng.randint(3, 9); n = rng.randint(7, 15)
        return part(f"Regelen for en rekke er {a}n + {b}. Finn summen av de {n} første tallene.", sum(a * i + b for i in range(1, n + 1)))
    def c3():
        return part("Regelen for en rekke er 2^n. Hvilket tall nummer er det første som er større enn 1000?", "tall nummer 10 (1024)")
    O.append(opp("Regler med potenser og summer.", uniq(rng, [c1, c2, c3], seen)))
    return O

def h_programmering(rng):
    O = []
    def cp(code, intro=None):
        return part(intro or "", run_code(code), code=code.strip())
    a, b = rng.randint(2, 5), rng.randint(2, 4)
    O.append(opp("Nøstede løkker. Hva skriver programmet ut?", [
        cp(f"s = 0\nfor i in range(1, {a + 2}):\n    for j in range(1, {b + 1}):\n        s = s + i * j\nprint(s)"),
        cp(f"for i in range(1, {b + 2}):\n    print(i * i)"),
        cp(f"n = 0\nfor i in range({a + 3}):\n    if i % 2 == 1:\n        n = n + i\nprint(n)")]))
    x = rng.randint(2, 4)
    O.append(opp("While-løkker. Hva skriver programmet ut?", [
        cp(f"x = {x}\nwhile x < 100:\n    x = x * 2\nprint(x)"),
        cp(f"n = {rng.randint(30, 60)}\nteller = 0\nwhile n > 0:\n    n = n - {rng.randint(5, 9)}\n    teller = teller + 1\nprint(teller)"),
        cp(f"a = 1\nb = 1\nfor i in range({rng.randint(5, 8)}):\n    a, b = b, a + b\nprint(a)")]))
    O.append(opp("Funksjoner. Hva skriver programmet ut?", [
        cp(f"def f(x):\n    return {a} * x + {b}\nprint(f({rng.randint(2, 6)}))"),
        cp(f"def kvadrat(x):\n    return x * x\nprint(kvadrat({a + 2}) - kvadrat({b}))"),
        cp(f"def er_primtall(n):\n    for d in range(2, n):\n        if n % d == 0:\n            return False\n    return True\nfor k in range({rng.choice([10, 12, 14])}, {rng.choice([20, 22])}):\n    if er_primtall(k):\n        print(k)")]))
    O.append(opp("Skriv selv. Lag en algoritme som løser oppgaven. Test den med små tall.", [
        part("Lag en algoritme som finner summen av alle partall fra 2 til 100.", str(sum(range(2, 101, 2)))),
        part("Lag en algoritme som teller hvor mange tall fra 1 til 100 som kan deles på både 3 og 5.", str(sum(1 for i in range(1, 101) if i % 15 == 0))),
        part("Lag en algoritme som finner det første tallet i rekka 3n − 1 som er større enn 100.", str(next(3 * n - 1 for n in range(1, 100) if 3 * n - 1 > 100)))]))
    return O

HARD = {"forer": h_forer, "regnerekkefolge": h_regnerekkefolge, "negative": h_negative, "regneregler": h_regneregler, "potenser": h_potenser,
        "kvadratrot": h_kvadratrot, "primtall": h_primtall, "brok": h_brok, "tekst": h_tekst, "bokstavuttrykk": h_bokstavuttrykk,
        "trekke-sammen": h_trekke_sammen, "gange-dele": h_gange_dele, "gange-ut": h_gange_ut, "faktorisere": h_faktorisere,
        "monstre": h_monstre, "programmering": h_programmering}

def hard_all(seed=2026):
    return {k: f(random.Random(f"hard-{seed}-{k}")) for k, f in HARD.items()}

if __name__ == "__main__":
    import sys
    d = hard_all(int(sys.argv[1]) if len(sys.argv) > 1 else 2026)
    for k, v in d.items():
        print("##", k)
        for o in v:
            print("  -", o["tittel"])
            for p in o["deler"]:
                print("      ", p["text"][:95].replace("\n", " "), "=>", p["ans"][:40])
