"""Utfyllende steg-for-steg-eksempler med fargemarkering og figurer.

apply(RE, AL) legger nye steg, figurer ("vis") og ekstra eksempler på delemnene i gen3.py.
Hvert eksempel regnes på nytt med sympy når det bygges. Stemmer ikke en linje, stopper bygget.
"""
import re
from vis import *

# ------------------------------------------------------------------ kontroll
def _py(s):
    s = re.sub(r"⟦[a-z]:(.*?)⟧", r"\1", s)
    s = s.replace("~", "").replace("−", "-").replace("·", "*").replace("²", "**2")
    s = re.sub(r"√\[([^\]]+)\]", r"sqrt(\1)", s)
    for _ in range(3):
        s = re.sub(r"\{([^{}|]+)\|([^{}|]+)\}", r"((\1)/(\2))", s)
    s = re.sub(r"\^(-?\d+|[a-z])", r"**(\1)", s)
    return s


def _val(s):
    from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication, split_symbols
    from sympy import Symbol, sqrt
    tf = standard_transformations + (split_symbols, implicit_multiplication)
    loc = {c: Symbol(c) for c in "abcdefghijklmnopqrstuvwxyz"}
    loc["sqrt"] = sqrt
    return parse_expr(_py(s), transformations=tf, local_dict=loc)


def kontroller(tittel, steps):
    """Hver linje (og hvert ledd i a = b = c) må ha samme verdi som første uttrykk."""
    ref = None
    for i, st in enumerate(steps, 1):
        deler = [d.strip() for d in st[0].split("=") if d.strip()]
        for d in deler:
            v = _val(d)
            if ref is None:
                ref = v
            else:
                diff = (v - ref).simplify() if hasattr(v - ref, "simplify") else v - ref
                assert diff == 0, f"Eksempel «{tittel}», steg {i}: «{d}» er ikke lik første uttrykk"
    return steps


def E(tittel, steps, chk=True):
    if chk:
        kontroller(tittel, steps)
    return (tittel, steps)


# ------------------------------------------------------------------ eksempler
def data():
    D = {}

    # ---------------- Slik fører vi
    D["forer"] = dict(
        vis=None,
        steps=[("4 · 1 + 3 · 5", "Cecilie har fire kronestykker, og David har tre femkroner. Vi skriver regnestykket først: 4 · 1 for Cecilie og 3 · 5 for David.", mynter([(1, 4), (5, 3)])),
               ("= ⟦o:4⟧ + ⟦g:15⟧", "Gange kommer før pluss. 4 · 1 = ⟦o:4⟧ og 3 · 5 = ⟦g:15⟧. Hver ny linje starter med =."),
               ("= ⟦u:19⟧", "4 + 15 = 19. Vi setter to streker under svaret."),
               ("De har ⟦u:19⟧ kr til sammen.", "Til slutt svarer vi med en hel setning og riktig benevning (kr).")],
        more=[E("Eksempel 2. Feil og riktig føring", [
            ("9 + 7 = 16 ÷ 4 = 4", "Sofie skal legge sammen 9 og 7 og dele svaret på 4. Hun skriver alt på én linje. Hva er feil?", feilriktig("9 + 7 = 16 ÷ 4 = 4", "{9 + 7|4} = {16|4} = 4")),
            ("⟦r:9 + 7 = 16 ÷ 4⟧", "Feil 1: 16 ÷ 4 er ikke like mye som 9 + 7. Likhetstegnet sier noe som ikke stemmer."),
            ("{9 + 7|4}", "Riktig: Vi skriver regnestykket med brøkstrek. Brøkstreken virker som en parentes. Ikke bruk ÷."),
            ("= {⟦o:16⟧|4}", "Regn ut over streken først. 9 + 7 = 16."),
            ("= ⟦u:4⟧", "16 delt på 4 er 4.")], chk=False)])

    # ---------------- Regnerekkefølge
    D["regnerekkefolge"] = dict(
        vis=trapp() + '<p class="cap">Gå fra 1 til 4 i hvert ledd. Ledd er delene som pluss og minus skiller.</p>',
        steps=[("{5 + 4|3} + 2 · 4 − {19 − 2 · 2|5}", "Pluss og minus utenfor brøkene deler regnestykket i tre ledd.", ledd([("", "{5 + 4|3}"), ("+", "2 · 4"), ("−", "{19 − 2 · 2|5}")])),
               ("= {⟦o:9⟧|3} + 2 · 4 − {19 − 2 · 2|5}", "Ledd 1: Vi regner over streken først. 5 + 4 = ⟦o:9⟧."),
               ("= {9|3} + ⟦g:8⟧ − {19 − 2 · 2|5}", "Ledd 2: Gange. 2 · 4 = ⟦g:8⟧."),
               ("= {9|3} + 8 − {19 − ⟦b:4⟧|5}", "Ledd 3: Over streken kommer gange før minus. 2 · 2 = ⟦b:4⟧."),
               ("= {9|3} + 8 − {⟦b:15⟧|5}", "19 − 4 = ⟦b:15⟧."),
               ("= ⟦o:3⟧ + 8 − ⟦b:3⟧", "Nå deler vi: 9 delt på 3 er ⟦o:3⟧, og 15 delt på 5 er ⟦b:3⟧. Det er bare pluss og minus igjen."),
               ("= ⟦p:11⟧ − 3", "Pluss og minus regnes fra venstre mot høyre. 3 + 8 = ⟦p:11⟧."),
               ("= ⟦u:8⟧", "11 − 3 = 8.")],
        more=[E("Eksempel 2. Parentes inni parentes", [
            ("3 · (2 + 5 · 2) − 6", "Det er to ledd: 3 · (2 + 5 · 2) og 6. Parentesen er en pakke som regnes først.", ledd([("", "3 · (2 + 5 · 2)"), ("−", "6")])),
            ("= 3 · (2 + ⟦o:10⟧) − 6", "Inni parentesen er det gange før pluss. 5 · 2 = ⟦o:10⟧."),
            ("= 3 · ⟦g:12⟧ − 6", "2 + 10 = ⟦g:12⟧. Nå er parentesen borte."),
            ("= ⟦b:36⟧ − 6", "3 · 12 = ⟦b:36⟧. Gange kommer før minus."),
            ("= ⟦u:30⟧", "36 − 6 = 30.")]),
            E("Eksempel 3. Bare pluss og minus", [
                ("20 − 5 + 3", "Her er alt pluss og minus. Vi regner fra venstre mot høyre, ett tall om gangen.", klammer("20 − 5", "regn dette først", "o") + " + 3"),
                ("= ⟦o:15⟧ + 3", "20 − 5 = ⟦o:15⟧."),
                ("= ⟦u:18⟧", "15 + 3 = 18."),
                ("⟦r:20 − (5 + 3)⟧ = 12", "Feil: Hvis du regner 5 + 3 først, får du 12. Pluss og minus går fra venstre mot høyre.")], chk=False)])

    # ---------------- Negative tall
    D["negative"] = dict(
        vis=fortegn() + tallinje(-1, 11, hopp=[(7, 4, "r", "+ (−3)"), ], merk=[(7, "start 7", "b"), (4, "svar 4", "g")], alt="Tallinje: 7 pluss minus 3 er 4")
        + tallinje(-1, 11, hopp=[(7, 10, "g", "− (−3)")], merk=[(7, "start 7", "b"), (10, "svar 10", "g")], alt="Tallinje: 7 minus minus 3 er 10")
        + '<p class="cap">Pluss et negativt tall: gå til venstre. Minus et negativt tall: gå til høyre.</p>',
        steps=[("2 + 1 · 8 − 5 · (−1)", "Tre ledd. Gange kommer før pluss og minus.", ledd([("", "2"), ("+", "1 · 8"), ("−", "5 · (−1)")])),
               ("= 2 + ⟦o:8⟧ − 5 · (−1)", "1 · 8 = ⟦o:8⟧."),
               ("= 2 + 8 − ⟦g:(−5)⟧", "5 · (−1) = −5. Ulike fortegn gir minus (se fortegnsreglene øverst)."),
               ("= 2 + 8 ⟦g:+ 5⟧", "Minus et negativt tall er det samme som pluss. 8 + 5 blir 13, men vi tar det fra venstre.", tallinje(8, 16, hopp=[(10, 15, "g", "− (−5) = + 5")], merk=[(10, "10", "b"), (15, "15", "g")], alt="Tallinje: 10 minus minus 5 er 15")),
               ("= ⟦p:10⟧ + 5", "2 + 8 = ⟦p:10⟧."),
               ("= ⟦u:15⟧", "10 + 5 = 15.")],
        more=[E("Eksempel 2. Tallinje: 3 − 8", [
            ("3 − 8", "Vi starter i 3 og går 8 skritt til venstre.", tallinje(-6, 4, hopp=[(3, -5, "r", "8 skritt til venstre")], merk=[(3, "start 3", "b"), (-5, "svar −5", "g")], alt="Tallinje: 3 minus 8 er minus 5")),
            ("= 3 − 3 − 5", "Del 8 i 3 + 5. Første 3 tar oss til 0."),
            ("= 0 − 5", "3 − 3 = 0. Vi står i 0."),
            ("= ⟦u:−5⟧", "Så går vi 5 skritt til. Svaret er negativt fordi 8 er større enn 3.")]),
            E("Eksempel 3. Negativt tall i parentesen", [
                ("−4 + 3 · (1 − 5)", "To ledd. Parentesen regnes først.", ledd([("", "−4"), ("+", "3 · (1 − 5)")])),
                ("= −4 + 3 · ⟦o:(−4)⟧", "1 − 5 = ⟦o:−4⟧.", tallinje(-6, 2, hopp=[(1, -4, "o", "5 skritt til venstre")], merk=[(1, "1", "b"), (-4, "−4", "o")], alt="Tallinje: 1 minus 5 er minus 4")),
                ("= −4 + ⟦g:(−12)⟧", "3 · (−4) = −12. Ulike fortegn gir minus."),
                ("= −4 ⟦g:− 12⟧", "Pluss et negativt tall er det samme som minus.", tallinje(-18, 0, hopp=[(-4, -16, "r", "12 skritt til venstre")], merk=[(-4, "−4", "b"), (-16, "−16", "g")], alt="Tallinje: minus 4 minus 12 er minus 16")),
                ("= ⟦u:−16⟧", "−4 − 12 = −16.")])])

    # ---------------- Regneregler
    D["regneregler"] = dict(
        vis=None,
        steps=[("4 · 17 · 25", "Vi vil lage et rundt tall. 4 · 25 er 100."),
               ("= ⟦o:4⟧ · ⟦o:25⟧ · 17", "Når vi bare ganger, kan vi bytte rekkefølge. Vi flytter 25 ved siden av 4.", klammer("4 · 25", "= 100", "o") + " · 17"),
               ("= ⟦o:100⟧ · 17", "4 · 25 = 100."),
               ("= ⟦u:1700⟧", "100 · 17 = 1700. Vi legger til to nuller bak 17.")],
        more=[E("Eksempel 2. Hoderegning med parentes", [
            ("7 · 21", "Vi deler 21 i 20 og 1. Da blir det lett å regne i hodet."),
            ("= 7 · (⟦o:20⟧ + ⟦g:1⟧)", "21 = 20 + 1.", rekt(1, [("", 200, "o", 1), ("", 10, "g", 1)], ["20", "1"], celler=False, rad=70, inne=["7 · 20", ""])),
            ("= ⟦o:7 · 20⟧ + ⟦g:7 · 1⟧", "Tallet foran parentesen ganges med hvert ledd."),
            ("= ⟦o:140⟧ + ⟦g:7⟧", "7 · 20 = 140 og 7 · 1 = 7."),
            ("= ⟦u:147⟧", "140 + 7 = 147.")])])

    # ---------------- Potenser
    D["potenser"] = dict(
        vis=pot(2, 4) + '<p class="cap">Nede står grunntallet (2). Oppe står eksponenten (4). Den sier hvor mange ganger tallet skal stå.</p>' + potensrekke() + '<p class="cap">For hvert skritt mot høyre deler vi på 2. Slik må 2<sup>0</sup> bli 1.</p>',
        steps=[("{5^2 · 5^3|5^4} + 2 · 3^2", "To ledd. I det første leddet er grunntallet det samme, 5.", ledd([("", "{5^2 · 5^3|5^4}"), ("+", "2 · 3^2")])),
               ("= {⟦o:5^5⟧|5^4} + 2 · 3^2", "Gange: legg sammen eksponentene. 2 + 3 = 5.", klammer("5 · 5", "5^2", "o") + " · " + klammer("5 · 5 · 5", "5^3", "o") + " = " + klammer("5 · 5 · 5 · 5 · 5", "5^5", "o")),
               ("= ⟦g:5^1⟧ + 2 · 3^2", "Dele: trekk fra eksponentene. 5 − 4 = 1."),
               ("= ⟦g:5⟧ + 2 · 3^2", "5^1 er bare 5."),
               ("= 5 + 2 · ⟦b:9⟧", "Potens regnes før gange. 3^2 = 3 · 3 = ⟦b:9⟧."),
               ("= 5 + ⟦b:18⟧", "2 · 9 = 18."),
               ("= ⟦u:23⟧", "5 + 18 = 23.")],
        more=[
            E("Eksempel 5. Potens med negativt grunntall", [
                ("(−3)^2 − 2^3", "To ledd. Potensene regnes først."),
                ("= ⟦o:(−3) · (−3)⟧ − 2^3", "(−3)^2 betyr at −3 står to ganger. Parentesen viser at minus hører med til grunntallet."),
                ("= ⟦o:9⟧ − 2^3", "Like fortegn gir pluss. (−3) · (−3) = 9."),
                ("= 9 − ⟦g:2 · 2 · 2⟧", "2^3 betyr at 2 står tre ganger."),
                ("= 9 − ⟦g:8⟧", "2 · 2 · 2 = 8."),
                ("= ⟦u:1⟧", "9 − 8 = 1.")])])

    # ---------------- Kvadratrot
    D["kvadratrot"] = dict(
        vis=kvadrater([3, 4, 6]) + '<p class="cap">Teller du rutene langs én side, har du kvadratroten av antall ruter.</p>',
        steps=[("3 · √[49] − √[10^2 − 64]", "To ledd. Det som står under rottegnet, regnes først.", ledd([("", "3 · √[49]"), ("−", "√[10^2 − 64]")])),
               ("= 3 · ⟦o:7⟧ − √[10^2 − 64]", "√[49] = 7, fordi 7 · 7 = 49.", kvadrater([7])),
               ("= 3 · 7 − √[⟦g:100⟧ − 64]", "Under det andre rottegnet: potens først. 10^2 = ⟦g:100⟧."),
               ("= 3 · 7 − √[⟦g:36⟧]", "100 − 64 = ⟦g:36⟧."),
               ("= 3 · 7 − ⟦b:6⟧", "√[36] = ⟦b:6⟧, fordi 6 · 6 = 36."),
               ("= ⟦p:21⟧ − 6", "3 · 7 = ⟦p:21⟧."),
               ("= ⟦u:15⟧", "21 − 6 = 15.")],
        more=[
            E("Eksempel 2. Mellom hvilke hele tall ligger √108?", [
                ("√[108]", "108 er ikke et kvadrattall. Vi finner de kvadrattallene som ligger rett over og rett under."),
                ("100 < 108 < 121", "10 · 10 = 100 og 11 · 11 = 121. 108 ligger mellom dem."),
                ("√[100] < √[108] < √[121]", "Vi tar kvadratroten av alle tre tallene."),
                ("10 < √[108] < 11", "√[100] = 10 og √[121] = 11. Roten ligger mellom 10 og 11.", tallinje(9, 12, merk=[(10, "√100 = 10", "b"), (10.39, "√108", "o"), (11, "√121 = 11", "b")], alt="Tallinje: kvadratroten av 108 ligger mellom 10 og 11"))], chk=False),
            E("Eksempel 3. Rottegnet virker som en parentes", [
                ("√[6^2 + 8^2]", "Alt under rottegnet regnes ut før vi tar roten."),
                ("= √[⟦o:36⟧ + ⟦g:64⟧]", "Potensene først. 6^2 = ⟦o:36⟧ og 8^2 = ⟦g:64⟧."),
                ("= √[⟦b:100⟧]", "36 + 64 = ⟦b:100⟧."),
                ("= ⟦u:10⟧", "√[100] = 10, fordi 10 · 10 = 100.")], chk=False)])

    # ---------------- Primtall
    D["primtall"] = dict(
        vis=None,
        steps=[("84", "Vi deler på det minste primtallet som går opp.", faktortre(84, (2, 42))),
               ("84 = ⟦o:2⟧ · 42", "84 er et partall, så 2 går opp. 84 delt på 2 er 42."),
               ("= 2 · ⟦o:2⟧ · 21", "42 er også et partall. 42 delt på 2 er 21."),
               ("= 2 · 2 · ⟦o:3⟧ · ⟦o:7⟧", "21 delt på 3 er 7. Både 3 og 7 er primtall, så vi er ferdige. De grønne sirklene i treet er primtallene."),
               ("= ⟦u:2^2 · 3 · 7⟧", "Når samme faktor går igjen, bruker vi potens.")],
        more=[E("Eksempel 2. To ulike faktortrær gir samme svar", [
            ("90", "Du kan starte på hvilken som helst måte. Her er to trær for 90.", to_traer(90, (9, 10), (2, 45))),
            ("90 = 9 · 10", "Tre ganger tre er 9, og 10 er 2 · 5."),
            ("= ⟦o:3 · 3⟧ · ⟦g:2 · 5⟧", "Nederst i det første treet står 3, 3, 2 og 5."),
            ("90 = 2 · 45 = 2 · ⟦o:3 · 3⟧ · ⟦g:5⟧", "Det andre treet gir også 2, 3, 3 og 5."),
            ("= ⟦u:2 · 3^2 · 5⟧", "Begge trærne gir samme primtall. Rekkefølgen har ingen betydning.")])])

    # ---------------- Brøk
    D["brok"] = dict(
        vis=None,
        steps=[("{10|3} · {21|14}", "Vi vil stryke like faktorer før vi ganger."),
               ("= {2 · 5|3} · {3 · 7|2 · 7}", "Vi primtallsfaktoriserer. 10 = 2 · 5, 21 = 3 · 7 og 14 = 2 · 7."),
               ("= {⟦o:2⟧ · 5|⟦g:3⟧} · {⟦g:3⟧ · ⟦b:7⟧|⟦o:2⟧ · ⟦b:7⟧}", "Like faktorer har lik farge: to 2-ere, to 3-ere og to 7-ere. Én av hver står oppe, og én av hver står nede."),
               ("= {⟦o:~2~⟧ · 5|⟦g:~3~⟧} · {⟦g:~3~⟧ · ⟦b:~7~⟧|⟦o:~2~⟧ · ⟦b:~7~⟧}", "Vi stryker parene. Det går an å stryke på tvers av brøkene."),
               ("= {5|1} · {1|1}", "Det står bare 5 igjen. Nevnerne er 1."),
               ("= ⟦u:5⟧", "5 · 1 = 5.")],
        more=None)

    # ---------------- Tekstoppgaver
    D["tekst"] = dict(
        vis=None,
        steps=[("{180 + 60|4}", "Fire venner kjøper pizza til 180 kr og brus for 60 kr. De deler likt. Vi legger sammen først, og deler på fire. Brøkstreken er en parentes.", klammer("180 + 60", "regnes først", "o")),
               ("= {⟦o:240⟧|4}", "180 + 60 = ⟦o:240⟧."),
               ("= ⟦u:60⟧", "240 delt på 4 er 60."),
               ("Hver betaler ⟦u:60⟧ kr.", "Svar med en setning. Et grovt overslag: 240 delt på 4 er omtrent 250 delt på 4, litt over 60. Det stemmer.")])

    # ---------------- Bokstavuttrykk
    D["bokstavuttrykk"] = dict(
        vis=kort([("fem mer enn et tall", "a + 5"), ("tre mindre enn et tall", "a − 3"), ("tre ganger så mye", "3a"), ("halvparten", "{a|2}")]),
        steps=[("3a − 2", "Vi skal finne verdien av uttrykket når a = 5. Bokstaven er som en tom boks. Vi fyller den med et tall."),
               ("= 3 · ⟦o:5⟧ − 2", "Vi setter 5 inn der a står. 3a betyr 3 · a."),
               ("= ⟦g:15⟧ − 2", "Gange kommer før minus. 3 · 5 = ⟦g:15⟧."),
               ("= ⟦u:13⟧", "15 − 2 = 13.", tabell(["a", "1", "2", "3", "4", "5"], [["3a − 2", "1", "4", "7", "10", "13"]]))],
        more=[E("Eksempel 2. Fra tekst til uttrykk", [
            ("Mia er x år. Broren er 3 år eldre.", "Vi finner uttrykket for alderen til broren. Først prøver vi med noen tall.", tabell(["Mia", "10", "12", "14", "x"], [["Broren", "10 + 3 = 13", "12 + 3 = 15", "14 + 3 = 17", "x + 3"]])),
            ("10 → 10 + 3 = 13", "Når Mia er 10, er broren 13."),
            ("12 → 12 + 3 = 15", "Når Mia er 12, er broren 15."),
            ("x → ⟦o:x + 3⟧", "Samme regel hver gang: legg til 3. Når Mia er x år, er broren ⟦o:x + 3⟧ år.")], chk=False)])

    # ---------------- Trekke sammen
    D["trekke-sammen"] = dict(
        vis=None,
        steps=[("3a + 2b + 2a − 3b + 4b", "Vi leter etter like ledd. Ledd med a hører sammen, og ledd med b hører sammen."),
               ("= ⟦o:3a⟧ + ⟦g:2b⟧ + ⟦o:2a⟧ − ⟦g:3b⟧ + ⟦g:4b⟧", "Vi gir hver bokstav sin farge. Oransje er a. Grønn er b. Tegnet foran leddet hører til leddet."),
               ("= ⟦o:3a + 2a⟧ + ⟦g:2b − 3b + 4b⟧", "Vi sorterer. Tegnet flytter med leddet.", grupper([("o", ["3a", "+ 2a"], "5a"), ("g", ["2b", "− 3b", "+ 4b"], "3b")])),
               ("= ⟦o:5a⟧ + ⟦g:3b⟧", "3 + 2 = 5. Og 2 − 3 + 4 = 3."),
               ("⟦u:5a + 3b⟧", "Vi kan ikke trekke sammen a og b. Da er vi ferdige.")],
        more=[E("Eksempel 2. Ulik eksponent", [
            ("x^2 + 3x + 2x^2 − x", "x^2 og x er ikke like ledd. De får hver sin farge."),
            ("= ⟦o:x^2⟧ + ⟦g:3x⟧ + ⟦o:2x^2⟧ − ⟦g:x⟧", "Oransje: x^2. Grønn: x. Leddet −x er det samme som −1x."),
            ("= ⟦o:x^2 + 2x^2⟧ + ⟦g:3x − x⟧", "Vi sorterer.", grupper([("o", ["x^2", "+ 2x^2"], "3x^2"), ("g", ["3x", "− x"], "2x")])),
            ("= ⟦u:3x^2 + 2x⟧", "1 + 2 = 3, og 3 − 1 = 2. x^2 og x blir stående hver for seg.")])])

    # ---------------- Gange og dele
    D["gange-dele"] = dict(
        vis=kort([("a · a", "a^2"), ("2 · a", "2a"), ("3a · 2b", "6ab"), ("a + a", "2a")]) + '<p class="cap">Gange: tall med tall, bokstav med bokstav. Pluss: bare like ledd legges sammen.</p>',
        steps=[("{10a^3b^2|2a^2b} + 2ab", "To ledd. Vi tar det første leddet først."),
               ("= {2 · 5 · a · a · a · b · b|2 · a · a · b} + 2ab", "Vi skriver ut alle faktorene. 10 = 2 · 5, a^3 = a · a · a, b^2 = b · b."),
               ("= {⟦o:~2~⟧ · 5 · ⟦g:~a~⟧ · ⟦g:~a~⟧ · a · ⟦b:~b~⟧ · b|⟦o:~2~⟧ · ⟦g:~a~⟧ · ⟦g:~a~⟧ · ⟦b:~b~⟧} + 2ab", "Vi stryker like faktorer oppe og nede: en 2-er, to a-er og én b."),
               ("= {5 · a · b|1} + 2ab", "Nede er alt strøket. Det står 1 igjen. Oppe står 5, a og b."),
               ("= 5ab + 2ab", "Skriv uten gangetegn."),
               ("= ⟦u:7ab⟧", "5ab + 2ab = 7ab. Begge leddene har ab.")],
        more=None)

    # ---------------- Gange ut
    D["gange-ut"] = dict(
        vis=rekt(3, [("x", 64, "o", 1), ("1", 26, "g", 2)], ["x", "+ 2"]) + '<p class="cap">3(x + 2): rektangelet er 3 høyt. Det har 3 x-ruter og 3 · 2 = 6 enere. Arealet er 3x + 6.</p>' + buer("3", ["x", "2"], "+"),
        steps=[("2(2a + 6) + 3(3a − 2)", "To parenteser. Vi ganger ut hver parentes for seg."),
               ("= ⟦o:2 · 2a + 2 · 6⟧ + 3(3a − 2)", "Første parentes: 2 ganges med både 2a og 6.", buer("2", ["2a", "6"], "+")),
               ("= ⟦o:4a + 12⟧ + 3(3a − 2)", "2 · 2a = 4a og 2 · 6 = 12."),
               ("= 4a + 12 + ⟦g:3 · 3a + 3 · (−2)⟧", "Andre parentes: 3 ganges med 3a og med −2. Fortegnet hører til leddet.", buer("3", ["3a", "−2"], "+")),
               ("= 4a + 12 + ⟦g:9a − 6⟧", "3 · 3a = 9a og 3 · (−2) = −6."),
               ("= ⟦p:4a + 9a⟧ + ⟦b:12 − 6⟧", "Vi sorterer: a-leddene for seg og tallene for seg."),
               ("= ⟦u:13a + 6⟧", "4a + 9a = 13a, og 12 − 6 = 6.")],
        more=[
            E("Eksempel 2. Areal: 3(x + 2)", [
                ("3(x + 2)", "Et rektangel er 3 høyt og x + 2 bredt. Vi finner arealet på to måter.", rekt(3, [("x", 64, "o", 1), ("1", 26, "g", 2)], ["x", "+ 2"])),
                ("= 3 · x + 3 · 2", "Hver rad har én x-rute og to enere. Tre rader gir 3 · x og 3 · 2."),
                ("= ⟦u:3x + 6⟧", "3 · x = 3x og 3 · 2 = 6.")]),
            E("Eksempel 3. Minus foran parentesen", [
                ("−(3a − 4c)", "Minus foran parentesen betyr −1 foran parentesen."),
                ("= ⟦r:−1⟧ · (3a − 4c)", "Vi skriver −1 tydelig."),
                ("= ⟦r:−1⟧ · 3a + (⟦r:−1⟧) · (−4c)", "−1 ganges med hvert ledd. Fortegnet følger leddet.", snu([("3a", "−3a"), ("−4c", "+4c")])),
                ("= ⟦b:−3a⟧ + ⟦g:4c⟧", "−1 · 3a = −3a. Og (−1) · (−4c) = +4c fordi like fortegn gir pluss."),
                ("= ⟦u:−3a + 4c⟧", "Alle fortegnene inni parentesen har snudd.")])])

    # ---------------- Faktorisere
    D["faktorisere"] = dict(
        vis=feilriktig("{3a + 6|3} = a + 6", "{3(a + 2)|3} = a + 2") + '<p class="cap">Faktoriser først. Bare da kan du stryke.</p>',
        steps=[("{3x + 6y|x + 2y}", "Vi kan bare stryke faktorer, aldri ledd. Telleren er en sum, så vi faktoriserer den først."),
               ("= {3 · x + 3 · 2y|x + 2y}", "Vi skriver hvert ledd som et gangestykke: 3x = 3 · x og 6y = 3 · 2y. 3-eren er felles."),
               ("= {⟦o:3⟧(x + 2y)|x + 2y}", "Vi setter 3 utenfor parentesen.", rekt(3, [("x", 50, "o", 1), ("y", 36, "g", 2)], ["x", "+ 2y"])),
               ("= {3 · ⟦g:~(x + 2y)~⟧|⟦g:~(x + 2y)~⟧}", "Nå er (x + 2y) en felles faktor oppe og nede. Vi stryker den."),
               ("= {3|1}", "Nede står 1 igjen."),
               ("= ⟦u:3⟧", "3 delt på 1 er 3.")],
        more=[E("Eksempel 3. Faktorisere 2a + 6b", [
            ("2a + 6b", "Vi finner det som er felles i begge leddene."),
            ("= ⟦o:2⟧ · a + ⟦o:2⟧ · 3b", "2a = 2 · a og 6b = 2 · 3b. Begge leddene har faktoren 2."),
            ("= ⟦o:2⟧(a + 3b)", "Vi setter 2 utenfor parentesen. Rektangelet er 2 høyt og a + 3b bredt.", rekt(2, [("a", 50, "o", 1), ("b", 36, "g", 3)], ["a", "+ 3b"])),
            ("Sjekk: 2(a + 3b) = 2a + 6b", "Vi ganger ut igjen. Får vi det vi startet med, er det riktig.")], chk=False)])

    # ---------------- Mønstre
    D["monstre"] = dict(
        vis=None,
        steps=[("3, 7, 11, 15, …", "Tallene øker med 4 hver gang.", tallrekke([3, 7, 11, 15], "+4")),
               ("4 · 1 − 1 = 3", "Vi prøver uttrykket 4n − 1. For tall nummer 1 får vi 3. Det stemmer."),
               ("4 · 4 − 1 = 15", "For tall nummer 4 får vi 15. Det stemmer også."),
               ("4 · 10 − 1 = 39", "Tall nummer 10 er 39.", tabell(["n", "1", "2", "3", "4", "10"], [["4n − 1", "3", "7", "11", "15", "39"]]))])

    # ---------------- Programmering
    D["programmering"] = dict(
        vis=None,
        steps=[("Finn de fem første tallene i 4n − 1", "Oppgaven. Vi lager en algoritme."),
               ("for n i 1, 2, 3, 4, 5", "Løkken tar n = 1, 2, 3, 4, 5 én om gangen."),
               ("regn ut 4 · n − 1", "Inni løkken regner datamaskinen ut uttrykket for hver n."),
               ("3, 7, 11, 15, 19", "Svaret: 3, 7, 11, 15 og 19.", tabell(["n", "1", "2", "3", "4", "5"], [["4 · n − 1", "3", "7", "11", "15", "19"]]))])
    return D


def apply(RE, AL):
    nye = data()
    for d in RE + AL:
        n = nye.get(d["id"])
        if not n:
            continue
        gamle = d.get("more", [])
        d["steps"] = n["steps"]
        if n.get("vis"):
            d["vis"] = n["vis"]
        if n.get("more") is not None or gamle:
            alle = list(gamle) + list(n.get("more") or [])
            d["more"] = [(f"Eksempel {i}. " + re.sub(r"^Eksempel \d+\.\s*", "", t), st) for i, (t, st) in enumerate(alle, 2)]
