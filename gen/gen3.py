import re, json, html

def H(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\^(-?\d+)", r"<sup>\1</sup>", s)
    s = re.sub(r"√\[([^\]]+)\]", r'√<span style="border-top:1.5px solid currentColor;padding:0 .12em">\1</span>', s)
    fr = r'<span style="display:inline-flex;flex-direction:column;align-items:center;vertical-align:middle;margin:0 .2em;line-height:1.2"><span style="padding:0 .25em;border-bottom:1.5px solid currentColor">\1</span><span style="padding:0 .25em">\2</span></span>'
    s = re.sub(r"\{([^{}|]+)\|([^{}|]+)\}", fr, s)
    return s
def hole(n): return "{{" + n + "}}"

# ---------------- DATA ----------------
BG_ = "Mattebok «Grunnleggende regning»"
BA_ = "Mattebok «Regnerekkefølge og algebra»"
RE = [
 dict(id="forer", t="Slik fører vi", book=f"{BG_}, kapittel 1, oppgave 1.1",
  rules=["Skriv opp regnestykket først.", "Regn ett steg om gangen. Start hver ny linje med =.", "Bruk brøkstrek når du deler. Ikke bruk ÷ eller :.", "Sett to streker under svaret."],
  steps=[("4 · 1 + 3 · 5", "Cecilie har fire kronestykker, og David har tre femkroner. Vi skriver regnestykket først."),
         ("= 4 + 15", "Gange kommer før pluss. 4 · 1 = 4 og 3 · 5 = 15."),
         ("= 19", "4 + 15 = 19. De har 19 kr til sammen.")],
  husk=["Skriv bare = når det er like mye på begge sider. Feil: 15 + 7 = 22 = 11. Riktig: {15 + 7|2} = {22|2} = 11."]),
 dict(id="regnerekkefolge", t="Regnerekkefølge", book=f"{BG_}, kapittel 2, oppgave 2.1–2.5",
  rules=["Del regnestykket i ledd. Pluss og minus skiller leddene.", "Brøkstrek, parentes og rottegn virker som en pakke. Pluss og minus inni dem skiller ikke leddene.", "I hvert ledd tar du først parenteser, så potenser og kvadratrøtter, så gange og dele.", "Til slutt regner du pluss og minus fra venstre mot høyre."],
  steps=[("{5 + 4|3} + 2 · 4 − {19 − 2 · 2|5}", "Regnestykket har tre ledd. Pluss og minus utenfor brøkene skiller leddene."),
         ("= {9|3} + 8 − {15|5}", "Vi tar det vanskeligste i hvert ledd først. 5 + 4 = 9. 2 · 4 = 8. 19 − 2 · 2 = 19 − 4 = 15."),
         ("= 3 + 8 − 3", "9 delt på 3 er 3. 15 delt på 5 er 3. Nå er det bare pluss og minus."),
         ("= 8", "Pluss og minus regnes fra venstre mot høyre. 3 + 8 = 11, og 11 − 3 = 8.")],
  husk=["Pluss og minus regnes fra venstre mot høyre: 10 − 4 + 3 = 6 + 3 = 9. Ikke 10 − 7."]),
 dict(id="negative", t="Negative tall", book=f"{BG_}, kapittel 3, oppgave 3.1–3.4",
  rules=["Pluss et negativt tall er det samme som minus: 7 + (−3) = 7 − 3 = 4.", "Minus et negativt tall er det samme som pluss: 7 − (−3) = 7 + 3 = 10.", "Like fortegn gir pluss: (−4) · (−5) = 20.", "Ulike fortegn gir minus: (−4) · 5 = −20."],
  steps=[("2 + 1 · 8 − 5 · (−1)", "Gange kommer før pluss og minus."),
         ("= 2 + 8 − (−5)", "1 · 8 = 8. 5 · (−1) = −5, fordi fortegnene er ulike."),
         ("= 2 + 8 + 5", "Minus et negativt tall er det samme som pluss."),
         ("= 15", "2 + 8 = 10, og 10 + 5 = 15.")],
  husk=["Tell minustegnene når du ganger. Partall gir pluss, oddetall gir minus: (−1) · (−1) · (−1) = −1."]),
 dict(id="regneregler", t="Regneregler og lure strategier", book=f"{BG_}, kapittel 4, oppgave 4.1–4.4",
  rules=["Når du bare plusser eller bare ganger, kan du bytte rekkefølge: 7 + 5 = 5 + 7.", "Da kan du også velge selv hva du regner først: (7 · 5) · 2 = 7 · (5 · 2).", "Et tall foran en parentes ganges med hvert ledd inni: 3 · (4 + 5) = 3 · 4 + 3 · 5.", "Målet er å lage runde tall som 10, 20 og 100."],
  steps=[("4 · 17 · 25", "Vi vil lage et rundt tall. 4 · 25 er 100."),
         ("= 4 · 25 · 17", "Når vi bare ganger, kan vi bytte rekkefølge."),
         ("= 100 · 17", "4 · 25 = 100."),
         ("= 1700", "100 · 17 = 1700.")],
  husk=["Rekkefølgen kan ikke byttes når det er minus eller deling: 10 − 4 = 6, men 4 − 10 = −6.", "Hoderegning med parentes: 7 · 21 = 7 · (20 + 1) = 140 + 7 = 147."]),
 dict(id="potenser", t="Potenser", book=f"{BG_}, kapittel 5, oppgave 5.1–5.6",
  rules=["5^3 = 5 · 5 · 5 = 125. Tallet nede er grunntallet. Tallet oppe er eksponenten.", "Gange: legg sammen eksponentene. 5^2 · 5^3 = 5^5.", "Dele: trekk fra eksponentene. {4^9|4^6} = 4^3.", "Eksponent 0 gir 1: 11^0 = 1. Negativ eksponent: 3^-3 = {1|3^3}.", "Forkorte: like faktorer oppe og nede stryker hverandre. {4 · 4 · 4|4 · 4} = 4.", "Reglene gjelder bare når grunntallet er det samme."],
  more=[("Eksempel 2. Forkorte med samme grunntall, steg for steg", [
     ("{4^9|4^6}", "Samme grunntall oppe og nede. Vi skriver potensene ut."),
     ("= {4 · 4 · 4 · 4 · 4 · 4 · 4 · 4 · 4|4 · 4 · 4 · 4 · 4 · 4}", "4^9 er ni firere. 4^6 er seks firere."),
     ("= {~4 · 4 · 4 · 4 · 4 · 4~ · 4 · 4 · 4|~4 · 4 · 4 · 4 · 4 · 4~}", "Vi forkorter. Hver 4 oppe stryker en 4 nede. Seks par forsvinner."),
     ("= {4 · 4 · 4|1}", "Nede er alle firerne strøket. Det står 1 igjen."),
     ("= 4 · 4 · 4 = 4^3", "Tre firere igjen. Det er det samme som 9 − 6 = 3."),
     ("= 64", "4 · 4 · 4 = 64.")]),
   ("Eksempel 3. Forkorte med to grunntall", [
     ("{2^5 · 3^4|2^3 · 3^6}", "To ulike grunntall. Vi forkorter ett grunntall om gangen."),
     ("= {2^5|2^3} · {3^4|3^6}", "Del opp i én brøk for hvert grunntall."),
     ("= {2 · 2 · ~2 · 2 · 2~|~2 · 2 · 2~} · {~3 · 3 · 3 · 3~|~3 · 3 · 3 · 3~ · 3 · 3}", "Skriv ut og stryk like faktorer oppe og nede."),
     ("= 2 · 2 · {1|3 · 3}", "Igjen: to toere oppe og to treere nede."),
     ("= {2^2|3^2}", "Skriv som én brøk."),
     ("= {4|9}", "2^2 = 4 og 3^2 = 9. Brøken kan ikke forkortes mer.")]),
   ("Eksempel 4. Når det blir flest nede", [
     ("{2^2 · 2^3|2^8}", "Samme grunntall. Start med telleren."),
     ("= {2^5|2^8}", "Gange: legg sammen eksponentene. 2 + 3 = 5."),
     ("= {~2 · 2 · 2 · 2 · 2~|~2 · 2 · 2 · 2 · 2~ · 2 · 2 · 2}", "Skriv ut og stryk fem toere oppe mot fem toere nede."),
     ("= {1|2 · 2 · 2}", "Tre toere igjen nede."),
     ("= {1|2^3}", "Samme som 2^-3."),
     ("= {1|8}", "2^3 = 8.")])],
  steps=[("{5^2 · 5^3|5^4} + 2 · 3^2", "To ledd. I det første leddet er grunntallet det samme."),
         ("= {5^5|5^4} + 2 · 3^2", "Gange: legg sammen eksponentene. 2 + 3 = 5."),
         ("= 5^1 + 2 · 3^2", "Dele: trekk fra eksponentene. 5 − 4 = 1."),
         ("= 5 + 2 · 9", "5^1 = 5. Potensen 3^2 = 9 regnes før gange."),
         ("= 5 + 18", "2 · 9 = 18."),
         ("= 23", "5 + 18 = 23.")],
  husk=["Potens regnes før gange: 2 · 3^2 = 2 · 9 = 18.", "4^3 er ikke 4 · 3. Det er 4 · 4 · 4 = 64.", "Negativ eksponent gjør ikke tallet negativt. 2^-3 er {1|8}, ikke −8.", "Du kan bare forkorte faktorer, ikke ledd. {2 · 5|2 · 3} = {5|3}, men {2 + 5|2 + 3} kan ikke forkortes."]),
 dict(id="kvadratrot", t="Kvadratrot", book=f"{BG_}, kapittel 6, oppgave 6.1–6.5",
  rules=["√[49] = 7, fordi 7 · 7 = 49.", "Kvadratrot er det motsatte av å opphøye i andre.", "Rottegnet virker som en parentes. Regn ut det som står under, først.", "Rot ganger rot: √[8] · √[2] = √[16] = 4.", "Kvadrattall du bør kunne: 1, 4, 9, 16, 25, 36, 49, 64, 81, 100, 121 og 144."],
  steps=[("3 · √[49] − √[10^2 − 64]", "To ledd. Det som står under rottegnet, regnes først."),
         ("= 3 · 7 − √[100 − 64]", "√[49] = 7, fordi 7 · 7 = 49. Under det andre rottegnet er 10^2 = 100."),
         ("= 3 · 7 − √[36]", "100 − 64 = 36."),
         ("= 21 − 6", "3 · 7 = 21, og √[36] = 6."),
         ("= 15", "21 − 6 = 15.")],
  husk=["√[16 + 9] = √[25] = 5, men √[16] + √[9] = 4 + 3 = 7."]),
 dict(id="primtall", t="Primtall og primtallsfaktorisering", book=f"{BG_}, kapittel 7, oppgave 7.1–7.4",
  rules=["Et primtall kan bare deles på 1 og seg selv: 2, 3, 5, 7, 11, 13 …", "1 er ikke et primtall.", "Faktortre: del tallet i to faktorer. Fortsett til alle grenene ender i primtall.", "Du får samme svar uansett hvor du starter."],
  steps=[("84", "Vi deler på det minste primtallet som går opp."),
         ("84 = 2 · 42", "84 er et partall, så 2 går opp. 84 delt på 2 er 42."),
         ("= 2 · 2 · 21", "42 er også et partall. 42 delt på 2 er 21."),
         ("= 2 · 2 · 3 · 7", "21 delt på 3 er 7. Og 7 er et primtall."),
         ("= 2^2 · 3 · 7", "Når samme faktor går igjen, bruker vi potens.")],
  husk=["Et tall er delelig med 3 når tverrsummen er delelig med 3. 234 har tverrsum 2 + 3 + 4 = 9, så 234 er delelig med 3."]),
 dict(id="brok", t="Brøkregning", book=f"{BG_}, kapittel 8, oppgave 8.1–8.5",
  rules=["Primtallsfaktoriser teller og nevner. Stryk like faktorer oppe og nede.", "Gange brøker: stryk like faktorer først. Gang så teller med teller og nevner med nevner.", "Dele på en brøk: snu den bakerste brøken og gang.", "Svaret skal være ferdig forkortet. La det stå som brøk."],
  more=[("Eksempel 2. Forkorte en brøk", [
     ("{84|126}", "Vi primtallsfaktoriserer teller og nevner."),
     ("= {2 · 2 · 3 · 7|2 · 3 · 3 · 7}", "84 = 2 · 2 · 3 · 7 og 126 = 2 · 3 · 3 · 7."),
     ("= {~2~ · 2 · ~3~ · ~7~|~2~ · ~3~ · 3 · ~7~}", "Vi stryker like faktorer oppe og nede: 2, 3 og 7."),
     ("= {2|3}", "Det står 2 igjen oppe og 3 igjen nede. Brøken kan ikke forkortes mer.")]),
   ("Eksempel 3. Dele med en brøk", [
     ("{8|15} delt på {4|5}", "Vi snur den bakerste brøken og ganger."),
     ("= {8|15} · {5|4}", "{4|5} snus til {5|4}."),
     ("= {2 · 2 · 2|3 · 5} · {5|2 · 2}", "Vi primtallsfaktoriserer: 8 = 2 · 2 · 2, 15 = 3 · 5 og 4 = 2 · 2."),
     ("= {~2 · 2~ · 2|3 · ~5~} · {~5~|~2 · 2~}", "Vi stryker to toere og en femmer, på tvers av brøkene."),
     ("= {2|3}", "Det står 2 igjen oppe og 3 igjen nede.")])],
  steps=[("{10|3} · {21|14}", "Vi vil stryke like faktorer før vi ganger."),
         ("= {2 · 5|3} · {3 · 7|2 · 7}", "Vi primtallsfaktoriserer. 10 = 2 · 5, 21 = 3 · 7 og 14 = 2 · 7."),
         ("= 5", "Vi stryker 2, 3 og 7 oppe og nede. Det står 5 igjen.")],
  husk=["Du kan bare stryke faktorer, aldri ledd. {2 + 5|2} = {7|2}, ikke 5.", "Dele på en brøk: {8|9} delt på {4|3} = {8|9} · {3|4} = {2|3}."]),
 dict(id="tekst", t="Tekstoppgaver", book=f"{BG_}, kapittel 9, oppgave 9.1–9.6",
  rules=["Les hele oppgaven. Hva vet du, og hva skal du finne ut?", "Gjør et grovt overslag.", "Skriv regnestykket, regn ut og svar med en setning og benevning.", "Les oppgaven en gang til. Har du svart på det du ble spurt om?", "Signalord: til sammen betyr pluss. Forskjell betyr minus. Hver og stykket betyr gange. Deler likt betyr dele."],
  steps=[("{180 + 60|4}", "Fire venner kjøper pizza til 180 kr og brus for 60 kr. De deler likt. Vi legger sammen først og deler på fire."),
         ("= {240|4}", "180 + 60 = 240."),
         ("= 60", "240 delt på 4 er 60. Hver betaler 60 kr.")],
  husk=["Et grovt overslag hjelper deg å se om svaret er rimelig: 49 · 21 er omtrent 50 · 20 = 1000."]),
]
AL = [
 dict(id="bokstavuttrykk", t="Bokstavuttrykk", book=f"{BA_}, kapittel 7, oppgave 7.1–7.3",
  rules=["En bokstav står for et tall som kan variere. Den kalles en variabel.", "Fem mer enn et tall: a + 5. Tre mindre enn et tall: a − 3.", "Tre ganger så mye: 3a. Halvparten av et tall: {a|2}.", "Vi skriver 3 · a = 3a og a · b = ab. Tallet står foran bokstaven."],
  steps=[("3a − 2", "Finn verdien av uttrykket når a = 5."),
         ("= 3 · 5 − 2", "Vi setter 5 inn der a står. 3a betyr 3 · a."),
         ("= 15 − 2", "Gange kommer før minus. 3 · 5 = 15."),
         ("= 13", "15 − 2 = 13.")],
  husk=["Tallet skrives foran bokstaven: 3a, ikke a3."]),
 dict(id="trekke-sammen", t="Trekke sammen", book=f"{BA_}, kapittel 8, oppgave 8.1–8.4",
  rules=["a + a = 2a og 3a − a = 2a.", "Bare like ledd kan trekkes sammen: 3ab + 2ab = 5ab.", "a + b, a + 3 og a^2 + a kan ikke trekkes sammen.", "Tegnet foran et ledd hører til leddet. Flytter du leddet, flytter tegnet med."],
  steps=[("3a + 2b + 2a − 3b + 4b", "Vi leter etter like ledd. Ledd med a hører sammen, og ledd med b hører sammen."),
         ("= 3a + 2a + 2b − 3b + 4b", "Vi sorterer leddene. Tegnet flytter med leddet."),
         ("= 5a + 3b", "3a + 2a = 5a. 2b − 3b + 4b = 3b.")],
  husk=["a^2 + a^2 = 2a^2. Men a^2 + a kan ikke trekkes sammen."]),
 dict(id="gange-dele", t="Gange og dele med bokstaver", book=f"{BA_}, kapittel 9, oppgave 9.1–9.4",
  rules=["Tall ganges med tall, og bokstaver med bokstaver: 3a · 4b = 12ab.", "a · a = a^2. Det er ikke det samme som 2a.", "Når du deler: skriv ut alle faktorene og stryk like faktorer oppe og nede.", "a^2 + a^2 = 2a^2, men a^2 · a^2 = a^4."],
  more=[("Eksempel 2. Forkorte med bokstaver", [
     ("{12a^2b|8ab^2}", "Vi skriver ut alle faktorene."),
     ("= {2 · 2 · 3 · a · a · b|2 · 2 · 2 · a · b · b}", "12 = 2 · 2 · 3 og 8 = 2 · 2 · 2."),
     ("= {~2 · 2~ · 3 · ~a~ · a · ~b~|~2 · 2~ · 2 · ~a~ · ~b~ · b}", "Vi stryker to toere, én a og én b oppe og nede."),
     ("= {3 · a|2 · b}", "Det står 3 og a igjen oppe, 2 og b igjen nede."),
     ("= {3a|2b}", "Skriv uten gangetegn.")])],
  steps=[("{10a^3b^2|2a^2b} + 2ab", "To ledd. Vi tar det første leddet først."),
         ("= {2 · 5 · a · a · a · b · b|2 · a · a · b} + 2ab", "Vi skriver ut alle faktorene."),
         ("= 5ab + 2ab", "Vi stryker 2, a, a og b oppe og nede. Det står 5ab igjen."),
         ("= 7ab", "5ab + 2ab = 7ab.")],
  husk=["6a^2 betyr 6 · a · a. Det er ikke det samme som (6a)^2."]),
 dict(id="gange-ut", t="Gange ut parenteser", book=f"{BA_}, kapittel 10, oppgave 10.1–10.4",
  rules=["Tallet foran parentesen ganges med hvert ledd inni: 3(x + 2) = 3x + 6.", "Minus foran parentesen snur alle fortegnene inni: −(3a − 4c) = −3a + 4c.", "Det kan også stå en bokstav foran: a(a + 2b) = a^2 + 2ab.", "Tenk på et rektangel som er 2 høyt og x + 3 bredt. Arealet er 2(x + 3) = 2x + 6."],
  steps=[("2(2a + 6) + 3(3a − 2)", "Vi ganger ut hver parentes for seg."),
         ("= 4a + 12 + 9a − 6", "2 · 2a = 4a og 2 · 6 = 12. 3 · 3a = 9a og 3 · (−2) = −6."),
         ("= 13a + 6", "4a + 9a = 13a. 12 − 6 = 6.")],
  husk=["Pass på fortegnet: 3(x − 2) = 3x − 6, ikke 3x − 2."]),
 dict(id="faktorisere", t="Faktorisere og forkorte", book=f"{BA_}, kapittel 11, oppgave 11.1–11.4",
  rules=["Å faktorisere er det motsatte av å gange ut.", "Finn det som er felles i alle leddene. Sett det utenfor en parentes: 2a + 6b = 2(a + 3b).", "Sjekk ved å gange ut igjen.", "Du kan bare stryke faktorer, aldri ledd. Faktoriser først."],
  more=[("Eksempel 2. Faktorisere begge steder og forkorte", [
     ("{4x + 8|6x + 12}", "Vi faktoriserer teller og nevner først."),
     ("= {4(x + 2)|6(x + 2)}", "4 er felles i 4x og 8. 6 er felles i 6x og 12."),
     ("= {4 · ~(x + 2)~|6 · ~(x + 2)~}", "Vi stryker faktoren x + 2 oppe og nede."),
     ("= {4|6}", "Vi forkorter videre. 4 = 2 · 2 og 6 = 2 · 3."),
     ("= {~2~ · 2|~2~ · 3} = {2|3}", "Vi stryker 2 oppe og nede.")])],
  steps=[("{3x + 6y|x + 2y}", "Vi kan bare stryke faktorer. Derfor faktoriserer vi telleren først."),
         ("= {3(x + 2y)|x + 2y}", "3 er felles i 3x og 6y. 6y = 3 · 2y."),
         ("= 3", "Vi stryker faktoren x + 2y oppe og nede.")],
  husk=["Feil: {3a + 6|3} = a + 6. Riktig: {3(a + 2)|3} = a + 2."]),
 dict(id="monstre", t="Mønstre", book=None,
  rules=["Et tallmønster følger en regel.", "I 3, 7, 11, 15 øker tallene med 4 hver gang.", "Regelen kan skrives som et uttrykk. Tall nummer n er 4n − 1.", "Med uttrykket kan vi finne hvilket som helst tall i rekka."],
  steps=[("3, 7, 11, 15, …", "Tallene øker med 4 hver gang."),
         ("4 · 1 − 1 = 3", "Vi prøver uttrykket 4n − 1. For tall nummer 1 får vi 3. Det stemmer."),
         ("4 · 4 − 1 = 15", "For tall nummer 4 får vi 15. Det stemmer også."),
         ("4 · 10 − 1 = 39", "Tall nummer 10 er 39.")],
  husk=[]),
 dict(id="programmering", t="Programmering og algoritmer", book=None,
  rules=["En algoritme er en oppskrift som en datamaskin kan følge.", "Vi tester algoritmen med noen tall. Gir den feil svar, forbedrer vi den.", "En løkke gjentar det samme flere ganger."],
  steps=[("Finn de fem første tallene i 4n − 1", "Oppgaven. Vi lager en algoritme."),
         ("for n i 1, 2, 3, 4, 5", "Løkken tar n = 1, 2, 3, 4, 5 én om gangen."),
         ("regn ut 4 · n − 1", "Inni løkken regner datamaskinen ut uttrykket for hver n."),
         ("3, 7, 11, 15, 19", "Svaret: 3, 7, 11, 15 og 19.")],
  husk=[]),
]

import eks
eks.apply(RE, AL)

# ---------------- oppgaver (skrevet svar) ----------------
TASKS_RE = [
 dict(q="Regn ut: {12|2 + 4} + 3 · (7 − 5)", js='{type:"num",ans:8,hint:"#regnerekkefolge",hintTxt:"Regnerekkefølge"}'),
 dict(q="Regn ut: (−3) · (−4) + 2^3 − √[49]", js='{type:"num",ans:13,hint:"#negative",hintTxt:"Negative tall"}'),
 dict(q="Regn ut og forkort: {10|21} · {14|15}. Skriv svaret som en brøk, for eksempel 3/5.", js='{type:"frac",ans:"4/9",hint:"#brok",hintTxt:"Brøkregning"}'),
]
TASKS_AL = [
 dict(q="Trekk sammen: 5a + 3b − 2a + b", js='{type:"expr",fn:(x,a,b)=>3*a+4*b,noParen:true,maxTerms:2,hint:"#trekke-sammen",hintTxt:"Trekke sammen"}'),
 dict(q="Gang ut og trekk sammen: 2(3x + 4) − 3(x − 1)", js='{type:"expr",fn:(x,a,b)=>3*x+11,noParen:true,maxTerms:2,hint:"#gange-ut",hintTxt:"Gange ut parenteser"}'),
 dict(q="Faktoriser så mye som mulig: 8a + 12", js='{type:"alt",alts:["4(2a+3)","(2a+3)4"],hint:"#faktorisere",hintTxt:"Faktorisere og forkorte"}'),
]
CHECK_JS = r'''
function norm(s) { return String(s).toLowerCase().replace(/[−–]/g, "-").replace(/[·×]/g, "*").replace(/²/g, "^2").replace(/\s+/g, ""); }
function checkAns(t, raw) {
  const s = norm(raw);
  if (!s) return "no";
  if (t.type === "num") { const v = Number(s.replace(",", ".")); return isFinite(v) && Math.abs(v - t.ans) < 1e-9 ? "ok" : "no"; }
  if (t.type === "frac") return s.replace(/\*/g, "") === t.ans ? "ok" : "no";
  if (t.type === "alt") return t.alts.indexOf(s.replace(/\*/g, "")) >= 0 ? "ok" : "no";
  if (t.type === "expr") {
    if (!/^[0-9a-z+\-*()^.]+$/.test(s)) return "no";
    let j = s.replace(/\^/g, "**");
    j = j.replace(/([a-z])(?=[a-z])/g, "$1*").replace(/(\d|\))(?=[a-z(])/g, "$1*").replace(/([a-z])(?=\()/g, "$1*");
    let okv = true;
    try {
      const f = new Function("x", "a", "b", "return (" + j + ");");
      const pts = [[1, 2, 3], [2, 5, -1], [3, -2, 4], [5, 7, 2]];
      for (const p of pts) { if (Math.abs(f(p[0], p[1], p[2]) - t.fn(p[0], p[1], p[2])) > 1e-9) okv = false; }
    } catch (e) { okv = false; }
    if (!okv) return "no";
    const terms = (s.replace(/^-/, "").replace(/\^-/g, "^").match(/[+-]/g) || []).length + 1;
    if ((t.noParen && /[()]/.test(s)) || terms > t.maxTerms) return "struct";
    return "ok";
  }
  return "no";
}
'''
if __name__ == "__main__":
    pass
