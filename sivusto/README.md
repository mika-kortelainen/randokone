# Sivusto

Randokoneen käyttöliittymä. Määrittely on dokumentissa `docs/04-suodattimet-ja-arvonta.md`.

Sivusto on rakennettu Astrolla (päätösloki P46) ja se on kokonaan staattinen. Se lukee vain rakennusvaiheen tulostetta hakemistosta `rakennettu/`, jonka muoto on kuvattu dokumentissa `docs/09-rakennettu-aineisto.md`.

## Käyttö

Aineisto rakennetaan ensin repon juuressa, sen jälkeen sivusto tässä hakemistossa. Node 22 tai uudempi.

```sh
python -m rakennus.rakenna      # repon juuressa, tuottaa hakemiston rakennettu/
cd sivusto
npm ci
npm run dev                     # kehityspalvelin
npm run check                   # tyyppitarkistus
npm test                        # suodatuksen ja arvonnan testit
npm run build                   # valmis sivusto hakemistoon dist/
```

Aineiston sijainnin voi vaihtaa ympäristömuuttujalla `RANDOKONE_AINEISTO`.

## Rakenne

| Polku | Sisältö |
|---|---|
| `src/pages/index.astro` | vaalipiirin valinta |
| `src/pages/vaalipiiri/[tunnus].astro` | vaalipiirin luettelo, rajaus ja arvonta |
| `src/pages/henkilo/[tunniste].astro` | henkilön tiedot, lähde jokaisen tiedon vieressä |
| `src/pages/lait/index.astro` | lakien luettelo ja haku |
| `src/pages/laki/[tunnus].astro` | yhden lain sivu: tulos, ryhmät, nimet ja siirtyminen rajaukseen |
| `src/pages/aineisto/` | selaimen tarvittaessa lataamat tiedostot: äänestysten nimet ja vaalipiirin äänet |
| `src/lib/lait.ts` | lakien ja äänten kokoaminen rakennusaikana |
| `src/pages/tietoa.astro` | periaatteet, lähteet, kattavuus ja laskentasäännöt |
| `src/scripts/suodatus.ts` | rajauksen ja arvonnan logiikka ilman sivun rakennetta, testattu |
| `src/scripts/vaalipiiri.ts` | logiikan kytkentä sivuun |
| `src/lib/` | aineiston lukeminen rakennusvaiheessa ja tyypit |
| `src/tekstit/fi.ts` | kaikki käyttöliittymän tekstit (P9) |
| `src/styles/perus.css` | tyyli: "Vaalilippu" (P53) |
| `src/components/Noppa.astro` | sivuston merkki, sama kuvio kuin `public/favicon.svg` |
| `src/lib/vaalipiirinumerot.ts` | vaalipiirien viralliset numerot |
| `vercel.json` | rakennuskomennot ja suojausotsakkeet |

## Periaatteet

- staattinen sivusto, ei palvelinta (P26)
- isännöinti Vercelissä, siirrettävissä muualle (P27)
- rajaus ja arvonta tapahtuvat selaimessa, valintoja ei lähetetä minnekään (P18)
- arvonta käyttää selaimen `crypto.getRandomValues`-lähdettä ja hylkäysotantaa, jotta jokaisella on sama todennäköisyys
- rajaus on osoitteessa ja sen voi jakaa, arvonnan tulos ei ole (P18)
- ei evästeitä, analytiikkaa tai kolmannen osapuolen skriptejä (P24)
- fontit (Space Mono, Inter, lisenssi SIL OFL 1.1) tarjoillaan omalta palvelimelta
- ei rivinsisäistä koodia tai tyyliä, jotta Content-Security-Policy voi olla tiukka
- luettelo ja henkilöiden sivut toimivat ilman JavaScriptiä, rajaus ja arvonta tarvitsevat sen
- leveällä näytöllä rajaus on sivupalkissa; kapealla toimintopainikkeet ovat oikeassa alakulmassa, peilattavissa vasemmalle (P11)
- puuttuva tieto pitää henkilön mukana rajauksessa, ellei käyttäjä valitse toisin (P16)

## Keskeneräinen-tila

Sivusto on toistaiseksi merkitty keskeneräiseksi: jokaisella sivulla on huomautus ja hakukoneita pyydetään olemaan indeksoimatta sitä (`meta robots` ja `X-Robots-Tag`). Sivu on silti julkinen kaikille, joilla on osoite.

Julkaisussa tehdään kaksi muutosta:

1. `src/tekstit/fi.ts`: `KESKENERAINEN = false`
2. `vercel.json`: poista otsake `X-Robots-Tag`

## Tarkistussivu

`/tarkistus/` on ylläpitäjän työkalu lakien kuvausten hyväksymiseen (docs/10-lakien-kuvaukset.md). Se ei ole valikossa. Päätökset tallentuvat selaimen `localStorage`-avaimeen `randokone-tarkistus` ja viedään tiedostona. Säännöt ovat tiedostossa `src/scripts/tarkistuslogiikka.ts`.
