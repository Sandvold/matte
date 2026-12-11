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
