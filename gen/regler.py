"""Regler for oppgavene på matteportalen. Samme regler som i skillen /matte-oppgavesett.
Kjøres av gen_site.py. Feil stopper bygget. Advarsler skrives ut."""
import re, math, statistics

def _plain(s):
    s = re.sub(r"[{}\[\]|^~]", " ", s)
    return s

def sjekk_alle(grupper):
    """grupper: liste (navn, {delemne: {lav, middels, hoy}}). Returnerer (feil, advarsler)."""
    feil, adv = [], []
    sett = {}
    for navn, L in grupper:
        for did, nivaaer in L.items():
            for niv in ("lav", "middels", "hoy"):
                for opp in nivaaer[niv]:
                    for p in opp["deler"]:
                        sted = f"{navn}/{did}/{niv}"
                        t = p["text"]; a = p["ans"]
                        # notasjon
                        if "÷" in t: feil.append(f"{sted}: ÷ i «{t[:50]}»")
                        if re.search(r"\d\s:\s\d|\d:\d", t): feil.append(f"{sted}: kolon som deling i «{t[:50]}»")
                        if "*" in t and "print(" not in t: feil.append(f"{sted}: * som gangetegn i «{t[:50]}»")
                        if re.search(r"\d\.\d", t): feil.append(f"{sted}: desimalpunktum i «{t[:50]}»")
                        if re.search(r"\bx\b", t) and re.search(r"\d\s*x\s*\d", t): feil.append(f"{sted}: x som gangetegn i «{t[:50]}»")
                        # svar
                        if a == "" and not p.get("code") and "Lag en algoritme" not in t and "Skriv selv" not in opp["tittel"]:
                            feil.append(f"{sted}: tomt svar i «{t[:50]}»")
                        m = re.fullmatch(r"(−?)(\d+)/(\d+)", a)
                        if m:
                            n, d = int(m[2]), int(m[3])
                            if math.gcd(n, d) != 1: feil.append(f"{sted}: brøk ikke forkortet {a}")
                            if n > 40 or d > (100 if n == 1 else 12): feil.append(f"{sted}: brøk med store tall {a} i «{t[:70]}»")
                        if re.fullmatch(r"−?\d+,\d+", a) and "desimal" not in t: feil.append(f"{sted}: desimalsvar uten antall desimaler i «{t[:50]}»")
                        if re.fullmatch(r"−?\d+", a) and abs(int(a.replace("−", "-"))) > 100000: feil.append(f"{sted}: veldig stort svar {a}")
                        # duplikater
                        key = (t, p.get("code") or "")
                        if t and key in sett and sett[key] != sted: feil.append(f"{sted}: duplikat av {sett[key]}: «{t[:50]}»")
                        sett.setdefault(key, sted)
        # progresjon: flere ledd og dypere nesting gjennom nivåene
        for did, nivaaer in L.items():
            def vekt(opps):
                v = []
                for o in opps:
                    for p in o["deler"]:
                        t = _plain(p["text"] + " " + (p.get("code") or ""))
                        v.append(len(re.findall(r"\d+|[a-z]|[+−·()√]", t)))
                return statistics.mean(v) if v else 0
            w = [vekt(nivaaer[n]) for n in ("lav", "middels", "hoy")]
            if not (w[0] < w[2]): adv.append(f"{navn}/{did}: høy er ikke tyngre enn lav ({w[0]:.0f}, {w[1]:.0f}, {w[2]:.0f})")
    return feil, adv

def titler(s):
    """Hallvards ordvalg: «Regn ut:», «Forkort brøkene:» når oppgaven er én kort setning med verb."""
    verb = r"(Regn ut|Skriv|Forkort|Trekk sammen|Gang|Faktoriser|Finn|Del|Løs|Primtallsfaktoriser|Legg sammen|Bruk|Sett inn|Les|Lag)"
    if re.fullmatch(verb + r"[^.]*\.", s) and s.count(".") == 1:
        return s[:-1] + ":"
    return s


# ---------------------------------------------------------------------------
# Uavhengig regnekontroll. Leser teksten slik elevene ser den, regner selv med
# sympy og sammenligner med svaret generatoren har laget.
# ---------------------------------------------------------------------------
import sympy as sp
from sympy.parsing.sympy_parser import (parse_expr, standard_transformations, implicit_multiplication_application,
                                        rationalize)

_TR = standard_transformations + (implicit_multiplication_application, rationalize)
_LOKAL = {c: sp.Symbol(c) for c in "abcdefghijklmnopqrstuvwxyz"}
_ORD = re.compile(r"\b(og|er|på|av|for|til|en|et|med|som|når|så|om|det|den|de)\b|[?.:!]")


def _py(s):
    """Elevtekst med markup -> uttrykk sympy forstår. None hvis det ikke er et rent regnestykke."""
    if _ORD.search(s): return None
    if re.search(r"[A-Za-zæøåÆØÅ]{3,}", s): return None
    s = s.replace("−", "-").replace("·", "*").replace("^", "**")
    s = re.sub(r"(?<=\d),(?=\d)", ".", s)
    for _ in range(8):
        s = re.sub(r"\{([^{}|]+)\|([^{}|]+)\}", r"((\1)/(\2))", s)
        s = re.sub(r"√\[([^\[\]]+)\]", r"sqrt(\1)", s)
    if re.search(r"[{}|\[\]~=,;]", s): return None
    if not re.fullmatch(r"[0-9a-z+\-*/().\s]+", s): return None
    return s


def _parse(s, ev=True):
    p = _py(s)
    if p is None: return None
    try:
        return parse_expr(p, local_dict=_LOKAL, transformations=_TR, evaluate=ev)
    except Exception:
        return None


def _faktorer(e):
    return list(e.args) if e.is_Mul else [e]


def _ferdig_faktorisert(e):
    """Svaret er et produkt der ingen parentes har en felles faktor igjen."""
    if not e.is_Mul: return False
    for f in _faktorer(e):
        base = f.base if f.is_Pow else f
        if base.is_Add:
            b = sp.sympify(str(sp.expand(base)), locals=_LOKAL)   # evaluert form, uten rester fra evaluate=False
            if sp.factor_terms(b) != b: return False
    return True


def _felles_bokstav(e):
    ledd = sp.Add.make_args(sp.expand(e))
    sym = [t.free_symbols for t in ledd]
    return bool(sym) and bool(set.intersection(*sym))


def sjekk_regning(grupper):
    feil, tall = [], dict(sjekket=0, hoppet=0)
    sett = set()
    for navn, L in grupper:
        for did, nivaaer in L.items():
            for niv in ("lav", "middels", "hoy"):
                for opp in nivaaer[niv]:
                    tittel = opp["tittel"]
                    for p in opp["deler"]:
                        sted = f"{navn}/{did}/{niv}"
                        t, a = p["text"], p["ans"]
                        if (t, a) in sett: continue
                        sett.add((t, a))
                        # tekst og kode: ingen rå markup eller kode inne i teksten
                        if re.search(r"\^(?!-?\d|[a-z])", t) or t.count("{") != t.count("}") or t.count("~") % 2:
                            feil.append(f"{sted}: ugyldig markup i «{t[:60]}»")
                        if re.search(r"\bfor \w+ in |print\(|range\(", t) and not p.get("code"):
                            feil.append(f"{sted}: programkode ligger i teksten, ikke i kodeblokk: «{t[:60]}»")
                        # påstand i tittelen må stemme
                        if re.search(r"felles bokstav", tittel) and not re.search(r"[Ii]kke alle|når det finnes", tittel):
                            e = _parse(t)
                            if e is not None and not _felles_bokstav(e):
                                feil.append(f"{sted}: tittelen sier «felles bokstaver», men «{t}» har ingen")
                        # regn ut selv
                        e = _parse(t)
                        svar = svar_rå = None
                        if re.fullmatch(r"[0-9a-z+\-*/().\s^,−·]+", a) or re.fullmatch(r"\{[^{}|]+\|[^{}|]+\}", a):
                            svar = _parse(a)
                            svar_rå = _parse(a, ev=False)   # beholder 28(b − 1) som produkt
                        if e is None or svar is None:
                            tall["hoppet"] += 1; continue
                        tall["sjekket"] += 1
                        try:
                            samme = sp.simplify(e - svar) == 0
                        except Exception:
                            tall["hoppet"] += 1; tall["sjekket"] -= 1; continue
                        tl = tittel.lower()
                        if "forkort" in tl or "telleren" in tl:
                            ok = samme
                        elif e.free_symbols or svar.free_symbols:
                            if "faktoriser" in tl:
                                ok = samme and svar_rå is not None and _ferdig_faktorisert(svar_rå)
                            elif "gang ut" in tl or "trekk sammen" in tl:
                                ok = samme and sp.expand(svar) == svar
                            else:
                                ok = samme
                        else:
                            ok = samme
                        if not ok:
                            feil.append(f"{sted}: «{t[:60]}» gir ikke «{a}» ({tittel[:40]})")
    return feil, tall
