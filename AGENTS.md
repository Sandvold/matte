# Matteportalen: felles beskrivelse for agenter

Gjelder alle agenter som jobber i dette repoet (Claude, Antigravity/Gemini og andre). Les denne først, og deretter `UTVIKLING.md` for detaljer.

## Hva dette er
Gratis matteportal for ungdomsskolen (8.–10. trinn), laget av Kristoffer (lærer i Osloskolen). Statisk nettsted på GitHub Pages, bygget fra kilder i `src/` og `gen/`.

- Adresse: https://matte.sandvold.as (filen `CNAME`, bygges uten base-sti). Søsterside: https://naturfag.sandvold.as (repo `Sandvold/naturfag`, samme oppsett).
- Repo: `Sandvold/matte`, gren `main`. Pages publiserer ved push (1–2 minutter).
- Statistikk: egen GoatCounter (`cux7fwwfu2vk`) og Search Console (`.github/workflows/gsc.yml`, secret `GSC_SERVICE_ACCOUNT` er lagt inn av Kristoffer).
- Språk: norsk bokmål, korte setninger, forståelig for 13–15-åringer.

## Status
Ferdige temaer (8. trinn):
- **Regnerekkefølge** (9 delemner): forer, regnerekkefølge, negative tall, regneregler, potenser, kvadratrot, primtall, brøk, tekstoppgaver.
- **Algebra** (7 delemner): bokstavuttrykk, trekke sammen, gange og dele, gange ut parenteser, faktorisere, mønstre, programmering.

Hvert ferdig tema har en temaside (`/8-trinn/<tema>/`) med oversikt, regler, steg for steg-eksempler og oppgaver i tre nivåer (lav, middels, høy), og en øveside (`/8-trinn/<tema>/oppgaver/`) med mange flere oppgaver, nivåfilter og raske interaktive oppgaver med XP.

Ikke ferdig ennå ("Kommer snart"): 8. trinn Likninger og ulikheter og Funksjoner. 9. trinn: Plangeometri, Romgeometri, Sannsynlighet, Statistikk, Sammensatte måleenheter. 10. trinn: Likningssett, Mer algebra, Personlig økonomi, Funksjoner, Modellering og Python. Nye temaer lages etter samme mal som de to første.

## Slik jobber du
1. `git pull --rebase` før du begynner og før du pusher. Flere agenter jobber i samme repo, så ta små commits og aldri force-push.
2. Rediger kilder, aldri de ferdige sidene: `src/pages.json`, `src/layout.html`, `src/header.html`, `src/footer.html`, `src/maps/*.json`, `src/pages/*.html` (de med oppgaver skrives av generatoren), `assets/*`, `gen/*`.
3. Oppgaveside og temaside genereres: `python3 gen/gen_site.py` (trenger `sympy`). Deretter `python3 scripts/build.py`, og så `python3 scripts/check.py --browser` (Playwright, tester 1280 og 390 px). Den må skrive «OK – ingen feil» før du pusher.
4. Commit-melding på norsk. Legg til `Co-Authored-By` for agenten som gjorde jobben.
5. Etter push: sjekk at live-siden virker.

## Regler fra Kristoffer
- **Utseendet endres ikke uten at han ber om det.** Mindre er mer. Ikke vær proaktiv med store endringer midt i en gjennomgang. Vis skjermbilder før store designendringer.
- Ikke podcast, sanger, tegneserier eller quiz-spill i matteportalen. Ikke gjenta samme spill på flere sider.
- Alltid sjekk mobil (390 px). Alle tekster må ligge inni rutene i tankekartene.
- Én `h1` per side. Tittel 30–70 tegn, beskrivelse 60–170 tegn. Absolutte ressursstier. Viktig tekst som statisk HTML.
- XP gis med `awardTask(id, poeng)` én gang per id.
- Bare github.io-baserte filer og eget domene. Ingen PDF-nedlasting.
- **Aldri hemmeligheter** (nøkler, tokens, passord) i repoet eller i chat. Search Console-nøkkelen ligger i GitHub-secret.
- **Aldri fasit i repoet.** Siden er offentlig. Generatoren skriver fasit til `../matte-fasit.json` (eller stien i `MATTE_FASIT`).

## Oppgavereglene (håndheves av `gen/regler.py`)
Samme regler som i Kristoffers oppgavegenerator for matte:
- Divisjon skrives med brøkstrek, aldri ÷ eller :. Komma som desimaltegn, · som gangetegn.
- Svar er hele tall eller små, ferdig forkortede brøker (4/9 ja, 13/117 nei). Irrasjonale svar får desimaler, og oppgaven sier hvor mange. Kvadratrøtter går opp med mindre annet er sagt.
- Er svaret feil eller stygt: endre tallene i oppgaven, aldri fasiten.
- Teksten er entydig og har alle opplysninger. Ingen oppgave brukes to ganger.
- Vanskelighet kommer av flere ledd og dypere nesting, ikke bare større tall. Settet stiger fra ferdighet via anvendelse til utfordring. Utfordring fra høyere trinn merkes «Utfordring (9. trinn)», «(10. trinn)» eller «(1T)».
- Hallvards ordvalg: «Regn ut:», «Skriv svaret som potens:», «Forkort brøkene:».
- Uttrykk skrives som ren tekst i `text`, ellers hopper den uavhengige regnekontrollen (`regler.sjekk_regning`, sympy) over oppgaven.
- Kjør alltid `gen/gen_site.py` etter endringer i `gen/`. Den må si «ok, regler holdt».

## Nytt tema, kort fortalt
Delemner, regler og eksempler i `gen/gen3.py`. Generatorer for lav og middels i `gen/tasks.py`, for høy i `gen/hard.py`. Registrer temaet i `gen/gen_site.py`, legg sidene i `src/pages.json` (tema og øveside) og i kartene i `src/maps/`. Kjør generator, bygg og sjekk. Se `UTVIKLING.md`.
