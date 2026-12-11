"""Matte-labben (demo): lager saker til Matte-detektiven og spørsmål til korttesten.

Hver sak er en elevløsning som linjer. Riktige saker har bare riktige linjer. Feilsaker har én
linje som først går galt (bad_at). ALLE linjer regnes ut her med eksakte tall (Fraction), og
bygget stopper hvis en riktig linje ikke har samme verdi som oppgaven, eller hvis den første
feillinjen ikke har en annen verdi. Det er den samme tankegangen som regler.sjekk_regning.

Bruk: python3 gen/lab.py   (skriver assets/lab-data.json)
"""
import json, math, os, random, re, sys
from fractions import Fraction as F

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAVN = ["Mia", "Jonas", "Sara", "Ola", "Emma", "Noah", "Ida", "Lars", "Nora", "Adam", "Selma", "Elias", "Maja", "Filip"]


# ---------- Uavhengig utregning av en linje ----------
def _rt(x):
    x = F(x)
    n, d = x.numerator, x.denominator
    if n >= 0 and math.isqrt(n) ** 2 == n and math.isqrt(d) ** 2 == d:
        return F(math.isqrt(n), math.isqrt(d))
    return math.sqrt(x)


def ev(s):
    s = s.replace("⟦", "").replace("⟧", "").replace("−", "-").replace("·", "*")
    while True:
        t = re.sub(r"√\[([^\[\]]*)\]", r"RT(\1)", s)
        t = re.sub(r"\{([^{}|]*)\|([^{}]*)\}", r"((\1)/(\2))", t)
        if t == s:
            break
        s = t
    s = s.replace("^", "**")
    s = re.sub(r"\d+", lambda m: f"F({m.group(0)})", s)
    return eval(s, {"F": F, "RT": _rt, "__builtins__": {}})


def same(a, b):
    return abs(float(a) - float(b)) < 1e-9


def vis(v):
    """Verdi som tekst med norsk minus og brøk i vår notasjon."""
    v = F(v) if not isinstance(v, float) else v
    if isinstance(v, float):
        return str(round(v, 2)).replace(".", ",").replace("-", "−")
    s = "−" if v < 0 else ""
    v = abs(v)
    return s + (str(v.numerator) if v.denominator == 1 else "{%d|%d}" % (v.numerator, v.denominator))


# ---------- Maler ----------
def neg(x):
    return f"(−{-x})" if x < 0 else str(x)


def R1(r, ok):
    a, b, c = r.randint(2, 9), r.randint(2, 9), r.randint(2, 9)
    e = f"{a} + {b} · {c}"
    good = [e, f"{a} + {b * c}", str(a + b * c)]
    bad = [e, f"{a + b} · {c}", str((a + b) * c)]
    return e, good, bad, 1, "Gange kommer før pluss. Her ble pluss regnet først."


def R2(r, ok):
    a, b, c = r.randint(10, 20), r.randint(2, 9), r.randint(2, 9)
    e = f"{a} − {b} + {c}"
    good = [e, f"{a - b} + {c}", str(a - b + c)]
    bad = [e, f"{a} − {b + c}", str(a - b - c)]
    return e, good, bad, 1, "Pluss og minus regnes fra venstre mot høyre. Her ble 2. og 3. tall regnet sammen først."


def R3(r, ok):
    a, b, c = r.randint(2, 9), r.randint(2, 9), r.randint(2, 9)
    e = f"{a} · ({b} + {c})"
    good = [e, f"{a} · {b + c}", str(a * (b + c))]
    bad = [e, f"{a * b} + {c}", str(a * b + c)]
    return e, good, bad, 1, "Tallet foran parentesen ganges med alt inni parentesen, ikke bare det første leddet."


def R4(r, ok):
    while True:
        a, b, c, d, f = [r.randint(2, 9) for _ in range(5)]
        if a + b * c > d * f:
            break
    e = f"{a} + {b} · {c} − {d} · {f}"
    good = [e, f"{a} + {b * c} − {d * f}", f"{a + b * c} − {d * f}", str(a + b * c - d * f)]
    bad = [e, f"{a + b} · {c} − {d} · {f}", f"{(a + b) * c} − {d * f}", str((a + b) * c - d * f)]
    return e, good, bad, 1, "Gange først, i hvert ledd. Her ble a + b regnet før gangingen."


def R5(r, ok):
    a, b, c, d = r.randint(2, 6), r.randint(2, 6), r.randint(2, 6), r.randint(2, 9)
    e = f"({a} + {b}) · {c} − {d}"
    good = [e, f"{a + b} · {c} − {d}", f"{(a + b) * c} − {d}", str((a + b) * c - d)]
    bad = [e, f"{a} + {b * c} − {d}", f"{a + b * c} − {d}", str(a + b * c - d)]
    return e, good, bad, 1, "Parentesen regnes først. Her ble den hoppet over."


N1 = lambda r, ok: _n1(r)


def _n1(r):
    a, b = r.randint(3, 9), r.randint(2, 9)
    e = f"{a} − (−{b})"
    return e, [e, f"{a} + {b}", str(a + b)], [e, f"{a} − {b}", str(a - b)], 1, "Minus foran et negativt tall blir pluss."


def N2(r, ok):
    a, b = r.randint(2, 9), r.randint(2, 9)
    e = f"(−{a}) · (−{b})"
    return e, [e, str(a * b)], [e, f"−{a * b}"], 1, "Minus ganger minus gir pluss."


def N3(r, ok):
    a, b, c = r.randint(6, 9), r.randint(2, 5), r.randint(2, 5)
    e = f"{a} + (−{b}) · {c}"
    good = [e, f"{a} + (−{b * c})", f"{a} − {b * c}", vis(a - b * c)]
    bad = [e, f"{a - b} · {c}", str((a - b) * c)]
    return e, good, bad, 1, "Gange kommer før pluss. Her ble pluss regnet først."


def N4(r, ok):
    a = r.randint(2, 9)
    if r.random() < .5:
        e = f"(−{a})^2"
        return e, [e, str(a * a)], [e, f"−{a * a}"], 1, "Parentesen gjør at minustegnet også opphøyes, og minus ganger minus gir pluss."
    e = f"−{a}^2"
    return e, [e, f"−{a * a}"], [e, str(a * a)], 1, "Potensen regnes før minustegnet. Bare tallet {0} opphøyes.".format(a)


def N5(r, ok):
    a, b = r.randint(2, 6), r.randint(7, 12)
    e = f"(−{a}) − (−{b})"
    return e, [e, f"−{a} + {b}", str(b - a)], [e, f"−{a} − {b}", vis(-a - b)], 1, "Minus foran et negativt tall blir pluss."


def P1(r, ok):
    a, m, n = r.randint(2, 5), r.randint(2, 4), r.randint(2, 4)
    if m == n == 2:
        n = 3
    e = f"{a}^{m} · {a}^{n}"
    good = [e, f"{a}^{m + n}", str(a ** (m + n))]
    if r.random() < .5:
        bad = [e, f"{a}^{m * n}", str(a ** (m * n))]
        why = "Når du ganger potenser med samme grunntall, legger du sammen eksponentene. Her ble de ganget."
    else:
        bad = [e, f"{a * a}^{m + n}", str((a * a) ** (m + n))]
        why = "Grunntallet beholdes når du legger sammen eksponentene. Her ble grunntallene ganget."
    return e, good, bad, 1, why


def P2(r, ok):
    a, n = r.randint(2, 4), r.choice([3, 4])
    m = 2 * n
    e = "{%d^%d|%d^%d}" % (a, m, a, n)
    good = [e, f"{a}^{m - n}", str(a ** n)]
    bad = [e, f"{a}^{m // n}", str(a ** (m // n))]
    return e, good, bad, 1, "Når du deler potenser med samme grunntall, trekker du fra eksponentene. Her ble de delt."


def P3(r, ok):
    c, a = r.randint(2, 5), r.randint(2, 6)
    e = f"{c} · {a}^2"
    good = [e, f"{c} · {a * a}", str(c * a * a)]
    bad = [e, f"{c * a}^2", str((c * a) ** 2)]
    return e, good, bad, 1, "Eksponenten gjelder bare grunntallet {0}. Potens regnes før gange.".format(a)


def P4(r, ok):
    a, b = r.randint(3, 9), r.randint(2, 9)
    e = f"{a}^0 + {b}"
    return e, [e, f"1 + {b}", str(1 + b)], [e, f"0 + {b}", str(b)], 1, "Alt opphøyd i 0 er 1."


def P5(r, ok):
    a, n = r.randint(2, 4), r.randint(2, 3)
    e = f"{a}^−{n}"
    good = [e, "{1|%d^%d}" % (a, n), "{1|%d}" % (a ** n)]
    bad = [e, f"−{a}^{n}", f"−{a ** n}"]
    return e, good, bad, 1, "Negativ eksponent gir en brøk, ikke et negativt tall."


KP = [(9, 16), (36, 64), (25, 144), (64, 36), (144, 25), (16, 9), (225, 64), (64, 225)]


def K1(r, ok):
    x, y = r.choice(KP)
    e = f"√[{x} + {y}]"
    good = [e, f"√[{x + y}]", str(math.isqrt(x + y))]
    bad = [e, f"√[{x}] + √[{y}]", str(math.isqrt(x) + math.isqrt(y))]
    return e, good, bad, 1, "Du kan ikke dele opp en sum under rottegnet. Regn ut det som står under, først."


def K2(r, ok):
    a, b = r.choice([(8, 2), (18, 2), (12, 3), (50, 2), (27, 3), (32, 2), (20, 5), (45, 5), (24, 6), (8, 18)])
    e = f"√[{a}] · √[{b}]"
    good = [e, f"√[{a * b}]", str(math.isqrt(a * b))]
    bad = [e, f"√[{a + b}]"]
    return e, good, bad, 1, "Rot ganger rot er roten av produktet, ikke av summen."


def K3(r, ok):
    x, y = r.choice([(100, 36), (81, 25), (64, 16), (144, 49), (121, 36), (169, 25)])
    e = f"√[{x}] − √[{y}]"
    good = [e, f"{math.isqrt(x)} − {math.isqrt(y)}", str(math.isqrt(x) - math.isqrt(y))]
    bad = [e, f"√[{x - y}]"]
    return e, good, bad, 1, "Du kan ikke trekke sammen under rottegnet. Regn ut hver rot for seg."


def K4(r, ok):
    c, d, s = r.randint(5, 9), r.randint(2, 4), r.choice([9, 16, 25, 36])
    q = math.isqrt(s)
    e = f"{c} · √[{s}] − {d}"
    good = [e, f"{c} · {q} − {d}", f"{c * q} − {d}", str(c * q - d)]
    bad = [e, f"{c - d} · √[{s}]", f"{c - d} · {q}", str((c - d) * q)]
    return e, good, bad, 1, "Gange kommer før minus. Her ble minus regnet først."


TEMA = {
    "regnerekkefolge": [R1, R2, R3, R4, R5],
    "negative": [N1, N2, N3, N4, N5],
    "potenser": [P1, P2, P3, P4, P5],
    "kvadratrot": [K1, K2, K3, K4],
}


def verifiser(e, good, bad, at):
    v = ev(e)
    for ln in good:
        assert same(ev(ln), v), f"riktig linje feil: {e} -> {ln}"
    for i, ln in enumerate(bad):
        if i < at:
            assert same(ev(ln), v), f"{e}: linje før feilen er ikke lik: {ln}"
        elif i == at:
            assert not same(ev(ln), v), f"{e}: feillinjen har riktig verdi: {ln}"
        else:
            assert same(ev(ln), ev(bad[at])), f"{e}: linje etter feilen følger ikke feilen: {ln}"
    return v


def lag(tema, seed, antall_saker=26, antall_test=22):
    r = random.Random(seed)
    saker, test, sett = [], [], set()
    maler = TEMA[tema]
    forsok = 0
    while len(saker) < antall_saker and forsok < 4000:
        forsok += 1
        m = maler[len(saker) % len(maler)] if forsok < 400 else r.choice(maler)
        e, good, bad, at, why = m(r, True)
        if e in sett:
            continue
        sett.add(e)
        v = verifiser(e, good, bad, at)
        riktig = r.random() < 0.34
        navn = NAVN[len(saker) % len(NAVN)]
        lines = [re.sub(r'(?<![\w)])-(?=\d)', '−', ln) for ln in (good if riktig else bad)]
        saker.append({"n": navn, "l": lines, "ok": riktig, "at": None if riktig else at, "why": "Alt stemmer. Hver linje har samme verdi som linjen før." if riktig else why})
        # testspørsmål: bare der svaret er et helt tall
        fv = ev(good[-1])
        if isinstance(fv, F) and fv.denominator == 1 and len(test) < antall_test:
            correct = int(fv)
            bv = ev(bad[-1])
            opts = []
            if isinstance(bv, F) and bv.denominator == 1 and int(bv) != correct:
                opts.append(int(bv))
            for cand in (correct + 1, correct - 1, correct + 10, correct - 2, correct + 3, correct - 10):
                if cand != correct and cand not in opts:
                    opts.append(cand)
            opts = opts[:3]
            alle = [correct] + opts
            r.shuffle(alle)
            test.append({"t": f"Regn ut: {e}", "o": [vis(x) for x in alle], "a": alle.index(correct),
                         "why": " = ".join(good) + ". " + why.split(". ")[0].rstrip(".") + "."})
    assert len(saker) >= 18, (tema, len(saker))
    return {"saker": saker, "test": test}


SE = {
    "regnerekkefolge": {
        "steg": [
            ("4 + 3 · 5 − 2 · 6", "Del opp i ledd. Pluss og minus skiller leddene."),
            ("4 + ⟦3 · 5⟧ − 2 · 6", "Gange kommer først. 3 · 5 = 15."),
            ("4 + 15 − ⟦2 · 6⟧", "Så det andre leddet. 2 · 6 = 12."),
            ("⟦4 + 15⟧ − 12", "Nå er det bare pluss og minus. Fra venstre: 4 + 15 = 19."),
            ("19 − 12", "19 − 12 = 7."),
            ("7", "Svaret er 7."),
        ],
        "tenk": "Hva er 10 − 4 + 3? Kan du få to ulike svar?",
        "svar": "Regn fra venstre: 10 − 4 = 6, og 6 + 3 = 9. Hvis du regner 4 + 3 først, får du 3, og det er feil.",
    },
    "negative": {
        "steg": [
            ("5 − (−3) · 4", "Gange kommer før minus. Først (−3) · 4."),
            ("5 − ⟦(−3) · 4⟧", "Ulike fortegn gir minus. (−3) · 4 = −12."),
            ("5 − (−12)", "Minus foran et negativt tall blir pluss."),
            ("5 + 12", "5 + 12 = 17."),
            ("17", "Svaret er 17."),
        ],
        "tenk": "Er −3² og (−3)² det samme?",
        "svar": "Nei. −3² = −(3 · 3) = −9, men (−3)² = (−3) · (−3) = 9.",
    },
    "potenser": {
        "steg": [
            ("2 · 3^2 − 2^3", "Potenser regnes før gange og minus."),
            ("2 · ⟦3^2⟧ − 2^3", "3² = 3 · 3 = 9."),
            ("2 · 9 − ⟦2^3⟧", "2³ = 2 · 2 · 2 = 8."),
            ("⟦2 · 9⟧ − 8", "Gange før minus. 2 · 9 = 18."),
            ("18 − 8", "18 − 8 = 10."),
            ("10", "Svaret er 10."),
        ],
        "tenk": "Hva er 2³ · 2⁴? Hvorfor blir det ikke 2¹²?",
        "svar": "Du ganger sammen 3 totall og så 4 totall til, altså 7 totall: 2⁷ = 128. Eksponentene legges sammen. 2¹² ville vært 4096.",
    },
    "kvadratrot": {
        "steg": [
            ("√[16 + 9] + 2 · 3", "Rottegnet virker som en parentes. Regn det som står under, først."),
            ("√[⟦16 + 9⟧] + 2 · 3", "16 + 9 = 25."),
            ("⟦√[25]⟧ + 2 · 3", "√25 = 5, fordi 5 · 5 = 25."),
            ("5 + ⟦2 · 3⟧", "Gange før pluss. 2 · 3 = 6."),
            ("5 + 6", "5 + 6 = 11."),
            ("11", "Svaret er 11."),
        ],
        "tenk": "Er √(16 + 9) det samme som √16 + √9?",
        "svar": "Nei. √(16 + 9) = √25 = 5, men √16 + √9 = 4 + 3 = 7.",
    },
}

META = [
    ("forer", 1, "Føre regnestykker", False), ("regnerekkefolge", 2, "Regnerekkefølge", True),
    ("negative", 3, "Negative tall", True), ("regneregler", 4, "Regneregler", False),
    ("potenser", 5, "Potenser", True), ("kvadratrot", 6, "Kvadratrot", True),
    ("primtall", 7, "Primtall og faktorer", False), ("brok", 8, "Brøkregning", False), ("tekst", 9, "Tekstoppgaver", False),
]
KORT = {
    "regnerekkefolge": "Parenteser først, så potens og rot, så gange og dele, og til slutt pluss og minus.",
    "negative": "Tall under null og fortegnsreglene for pluss, minus, gange og dele.",
    "potenser": "En potens er gjentatt gange. Gange, del og forkort potenser med samme grunntall.",
    "kvadratrot": "Kvadratrot er det motsatte av å opphøye i andre. Rottegnet virker som en parentes.",
}


def main():
    ut = {"tema": []}
    for i, (tid, num, navn, klar) in enumerate(META):
        t = {"id": tid, "n": num, "navn": navn, "klar": klar, "href": f"/8-trinn/regnerekkefolge/#{tid}"}
        if klar:
            t.update(kort=KORT[tid], **lag(tid, 7000 + i))
            s = SE[tid]
            ev0 = ev(s["steg"][0][0])
            for ln, _ in s["steg"]:
                assert same(ev(ln), ev0), f"se-steg {tid}: {ln}"
            t["se"] = {"steg": s["steg"], "tenk": s["tenk"], "svar": s["svar"]}
        ut["tema"].append(t)
    p = os.path.join(ROOT, "assets", "lab-data.json")
    with open(p, "w", encoding="utf8") as f:
        json.dump(ut, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    n = sum(len(t.get("saker", [])) for t in ut["tema"])
    q = sum(len(t.get("test", [])) for t in ut["tema"])
    print(f"lab: {n} saker og {q} testspørsmål, alle linjer regnet på nytt, ok")


if __name__ == "__main__":
    main()
