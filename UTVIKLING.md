# Matteportalen (sandvold.github.io/matte)

Statisk nettsted på GitHub Pages, bygget på samme mal som naturfag.sandvold.as.

## Arbeidsflyt
1. Rediger kilden: `src/pages/*.html`, `src/pages.json`, `src/maps/*.json`, `src/layout.html`, `src/header.html`, `src/footer.html`, `assets/*`.
2. `python3 scripts/build.py` bygger de ferdige sidene (rediger aldri `index.html`-filene for hånd).
3. `python3 scripts/check.py --browser` må si «OK – ingen feil» (sjekker også 390 px mobil).
4. Commit og push til `main`. Pages publiserer selv.

## Struktur
- `/` forside, `/8-trinn/`, `/9-trinn/`, `/10-trinn/` oversikt per trinn (tankekart).
- Ett tema = én side, f.eks. `/8-trinn/algebra/`. Delemner er seksjoner med dyplenke (`#gange-ut`).
- Alt innhold ligger som vanlig HTML (for søk). `assets/matte.js` legger til steg-for-steg-knapper og retting av skrevne svar.

## Regler
- Utseendet endres ikke uten at Kristoffer ber om det.
- Norsk bokmål, korte setninger. Brøkstrek ved deling, komma som desimaltegn, · som gangetegn.
- Mattebøker og regelhefter er grunnlaget for gjennomgangen. Eleven regner i boka. Ingen svar vises før eleven har skrevet sitt eget.
- Interaktive oppgaver: bare noen få per tema. XP-id: `sjekk_<tema>_<nr>`. `awardTask(id, poeng)` gir poeng én gang per id.
- Én h1 per side. Tittel 30–70 tegn, beskrivelse 60–170 tegn. Absolutte stier til ressurser.
- Delemner får egen side først når statistikken viser at de trekker søk.
- Aldri legg hemmeligheter (f.eks. Search Console-nøkkel) i repoet.
- Nytt tema: ny post i `src/pages.json`, ny `src/pages/<tema>.html`, og legg til i `src/maps/<trinn>.json`.

## Oppgavegenerator (`gen/`)

Alle oppgaver på temasidene og øvesidene lages i kode. Svarene regnes ut av koden og vises aldri på sidene.

- `gen/tasks.py` lager lav- og middels-oppgaver for alle delemner. `gen/hard.py` lager høy-oppgavene. `gen/gen3.py` har reglene, eksemplene og «Husk» for hvert delemne. `gen/gen_site.py` skriver `src/pages/<tema>.html` og `src/pages/<tema>-oppgaver.html`.
- Kjør: `pip install sympy` og så `python3 gen/gen_site.py`, deretter `python3 scripts/build.py` og `python3 scripts/check.py --browser`.
- Fasiten skrives til `../matte-fasit.json` (utenfor repoet) eller til stien i `MATTE_FASIT`. Den skal aldri inn i repoet, for nettstedet er offentlig.
- Nytt delemne: legg det til i `gen3.py` (regler, eksempel, husk), skriv en `g_<id>` i `tasks.py` (lav og middels, med `raske`) og en `h_<id>` i `hard.py` (høy), og legg navn og kort tekst i `KORT` og `MAPNAME` i `gen_site.py`.
- Nivå: lav er ferdighetstrening, middels er anvendelse og høy er vanskelige oppgaver (flere ledd, dypere nesting, som på prøver). Høy kan ta mål fra trinnet over og skal da merkes «Utfordring (9. trinn)».
- Øvesiden bruker tre andre serier (`EXTRA_SEEDS`) og hopper over alle oppgaver som allerede står på temasiden.

### Regler (samme som i /matte-oppgavesett)

`gen/regler.py` kontrollerer reglene hver gang og stopper kjøringen ved brudd:

- Divisjon skrives alltid med brøkstrek, aldri ÷ eller :. Komma som desimaltegn og · som gangetegn.
- Svar er hele tall eller små, ferdig forkortede brøker (4/9 er greit, 13/117 ikke). Irrasjonale svar får desimaler, og oppgaven sier hvor mange. Kvadratrøtter går opp med mindre annet er sagt.
- Er svaret feil eller stygt, endres tallene i oppgaven. Svaret justeres aldri.
- Oppgaven må ha én tolkning og alle opplysningene. Ingen oppgave gjentas.
- Vanskelighet er flere ledd og dypere nesting, ikke bare større tall.
- Hallvards ordvalg: «Regn ut:», «Skriv som potens:», «Forkort brøkene:».

### Regnekontroll (`regler.sjekk_regning`)

Før noe skrives, regner `gen/regler.py` hver deloppgave på nytt med sympy, uavhengig av generatoren. Den leser teksten slik elevene ser den (brøker, røtter, potenser, bokstavuttrykk) og sammenligner med svaret. Den sjekker i tillegg at svaret passer til det oppgaven ber om:

- «Faktoriser»: svaret er et produkt og har ingen felles faktor igjen i parentesen.
- «Gang ut» og «Trekk sammen»: svaret er helt utgangt og sammentrukket.
- «Forkort»: verdien er lik, og svaret er forkortet.
- Tittelen kan ikke love «felles bokstaver» hvis leddene ikke har det.
- Ingen rå markup (`^`, `~`, `{ }`) og ingen programkode inne i teksten.

Kjøringen skriver hvor mange deloppgaver som ble regnet på nytt og hvor mange som ble hoppet over (ord- og forklaringsoppgaver). Brudd stopper generatoren. Når du skriver en ny generator, må uttrykket stå som ren tekst i `text`, ellers hoppes det over og blir ikke kontrollert.

## Søk og Matte-labben (demo)
- Søkeboksen (øverst til høyre) bruker `assets/sok.js` og `assets/sok.json`. Indeksen lages av `scripts/build.py` (`sok_index`) fra sider og delemner. `#tagg` søker i taggene (trinn, tema, delemne-id).
- Matte-labben er fane 3 på `/demo/` (noindex, ikke i sitemap, ikke lenket). Saker og testspørsmål lages av `python3 gen/lab.py` til `assets/lab-data.json`. Hver linje i hver sak regnes ut på nytt, og scriptet stopper ved feil. Spillmotoren ligger i `assets/lab.js`. Fane 1 og 2 på `/demo/` er Antigravitys labber.
