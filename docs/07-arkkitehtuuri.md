# 7. Arkkitehtuuri

Rakenne, periaatteet, isännöinti sekä tuontien ja laskennan kieli on päätetty (päätösloki P26 - P28). Sivusto rakennetaan Astrolla (P46).

## Periaatteet

1. **Staattinen sivusto.** Ensimmäisessä julkaisussa ei ole palvelinta eikä tietokantaa. Liikennepiikki ei kaada mitään eikä maksa juuri mitään.
2. **Repositorio on totuus.** Sivusto on aina rakennettavissa uudelleen pelkästä repositoriosta.
3. **Kaikki laskenta on toistettavaa.** Sama syöte tuottaa saman tuloksen.
4. **Suodatus ja arvonta tapahtuvat selaimessa.** Käyttäjän valinnat eivät lähde laitteelta.
5. **Kuka tahansa voi haarauttaa.** Lisenssit ja rakenne sallivat sen, että joku muu jatkaa hanketta.

## Tiedon kulku

```
viralliset lähteet
      |
      v
tuontiskriptit  ->  data/raaka/      (lähteen aineisto sellaisenaan)
      |
      v
normalisointi   ->  data/henkilot/   (yksi tiedosto per henkilö)
                    data/tuotu/      (äänestykset ja muut suuret aineistot)
      |
      v
validointi      (skeema, lähteet, sanasto)
      |
      v
rakennus        ->  johdetut tiedot, yksi JSON-tiedosto per vaalipiiri
      |
      v
staattinen sivusto  ->  randokone.fi
```

## Repositorion rakenne

```
randokone/
  README.md
  LICENSE                  AGPL-3.0 (koodi)
  LICENSE-DATA             CC BY 4.0 (kuratoitu aineisto)
  CONTRIBUTING.md          osallistumisen lyhyt ohje
  pyproject.toml           Python-projektin määrittely
  docs/                    tämä dokumentaatio
  skeema/
    henkilo.schema.json
    sanasto.yaml           ominaisuudet ja lähdetyypit
  data/
    raaka/                 lähteiden aineistot sellaisenaan
    henkilot/              yksi YAML-tiedosto per henkilö
    tuotu/
      aanestykset/
      vaalit/
    yhdistamiset.yaml      käsin tehdyt henkilöiden yhdistämiset
  tuonti/                  tuontiskriptit, yksi per lähde
  laskenta/                johdettujen tietojen säännöt
    ryhmalinja.py          ryhmälinjasta poikkeamisen laskenta
    tutkintotasot.yaml     tutkinnon nimen luokittelu koulutusasteelle
    puolueet.py            puolueen vaihtumisen laskenta ehdokkuuksista
    listat.yaml            saman liikkeen eri nimet ja yhteislistat
  rakennus/
    rakenna.py             sivuston aineiston rakennus (docs/09)
  rakennettu/              rakennettu aineisto, ei repositoriossa
  tyokalut/
    validoi.py             henkilötiedostojen validointi
  sivusto/                 käyttöliittymän lähdekoodi
  testit/
  .github/
    workflows/             validointi, tuonnit, julkaisu
    ISSUE_TEMPLATE/        virheilmoituksen pohja
```

## Rakennus

Rakennusvaiheen tulosteen muoto on kuvattu dokumentissa `docs/09-rakennettu-aineisto.md`.

Rakennusvaihe tuottaa jokaiselle vaalipiirille yhden JSON-tiedoston, jossa on kyseisen piirin ehdokkaat suodattamiseen tarvittavine tietoineen. Suurimmassa vaalipiirissä ehdokkaita on joitakin satoja, joten tiedosto on pieni ja suodatus selaimessa on välitön.

Ehdokaskortin yksityiskohdat (lähteet, äänestysluettelot) ladataan erikseen vasta korttia avattaessa.

## Julkaisu

- Sivusto julkaistaan staattisena omalla verkkotunnuksella randokone.fi. Pääasiallinen isännöinti on Vercel, katso kohta Isännöinti.
- Jokainen hyväksytty muutos päähaaraan rakentaa ja julkaisee sivuston automaattisesti.
- Tuonnit ajetaan ajastettuina GitHub Actions -töinä. Tuonnin tuottama muutos menee päähaaraan vain, jos validointi läpäistään.

## Tekniset valinnat

| Osa | Valinta | Peruste |
| --- | --- | --- |
| Tuonti ja laskenta | Python (päätetty, P28) | Yleisin kieli avoimen datan käsittelyyn, matala kynnys osallistujille. |
| Aineiston muoto | YAML henkilöille, JSON skeemalle | Ihmisen luettava ja muutokset näkyvät selkeästi tarkistuksessa. |
| Sivusto | Astro, staattinen tuloste. Suodatus ja arvonta TypeScriptillä ilman käyttöliittymäkehystä (päätetty, P46) | Sivut ovat valmista HTML:ää, joten lista on luettavissa ilman JavaScriptiä. Tulosteen voi siirtää mille tahansa isännöitsijälle. |
| Isännöinti | Vercel (päätetty, P27) | Hyökkäystorjunta mukana, ylläpitäjälle tuttu. |
| Ajastus ja tarkistukset | GitHub Actions (päätetty, P28) | Sama paikka kuin aineisto ja koodi. |

## Isännöinti

Pääasiallinen isännöinti on toistaiseksi Vercel (päätösloki P27). Aineisto ja koodi ovat GitHubissa. Valinta voidaan arvioida uudelleen, ja alla oleva vertailu säilytetään sitä varten.

Vaatimukset:

1. Palvelunestohyökkäysten torjunta kuuluu palveluun ilman erillistä sopimusta. Vaalipalvelu on todennäköinen kohde.
2. Sisällönjakeluverkko, jotta liikennepiikki ei kaada sivustoa.
3. Automaattinen julkaisu repositoriosta.
4. HTTPS omalla verkkotunnuksella.
5. Sivusto on siirrettävissä toiselle palveluntarjoajalle tunneissa. Staattinen rakenne takaa tämän, kunhan mitään palveluntarjoajakohtaista ominaisuutta ei käytetä.

Vaihtoehdot joulukuun 2026 tietojen perusteella:

| Vaihtoehto | Hyökkäyssuojaus | Huomio |
| --- | --- | --- |
| Vercel | Automaattinen torjunta kaikissa paketeissa, estetystä liikenteestä ei laskuteta | Yhdysvaltalainen yhtiö. Ilmainen Hobby-paketti on tarkoitettu henkilökohtaiseen, ei-kaupalliseen käyttöön. Ylläpitäjälle tuttu. |
| UpCloud (staattinen isännöinti ja CDN) | CDN-tuotteessa palomuuri, pyyntörajoitus ja hyökkäystorjunta, toteutus bunny.net-verkolla | Suomalainen yhtiö. TARKISTETTAVA: onko CDN-tuote jo yleisesti saatavilla ja mihin hintaan. Ilman CDN:ää UpCloud itse suosittelee erillistä suojauspalvelua. |
| GitHub Pages | Perustaso, ei omia sääntöjä | Yksinkertaisin, mutta vähiten hallintaa hyökkäystilanteessa. |

Riippumatta valinnasta:

- Toinen isännöintipaikka pidetään valmiina peilinä, johon verkkotunnus voidaan ohjata.
- Verkkotunnuksen nimipalvelu pidetään erillään isännöinnistä, jotta ohjaus onnistuu, vaikka isännöitsijä olisi alhaalla.
- Sivustolla ei ole käyttäjien henkilötietoja, joten tietojen sijaintimaa ei ole tietosuojakysymys. Kotimaisuus on arvovalinta, ei tekninen vaatimus.

## Mitä vaihe 2 lisää

Tunnistettu osallistuminen tuo ensimmäisen palvelinpuolen osan:

- kirjautuminen ja tunnistuksen välittäjän kutsu
- lomake, joka muuttaa ehdotuksen muutosehdotukseksi repositorioon
- tietovarasto, jossa on vain tunnisteen tiiviste, nimimerkki ja kirjautumistieto

Tämä osa pidetään erillään staattisesta sivustosta, jotta sen häiriö ei vaikuta lukemiseen, suodattamiseen tai arvontaan.

## Tietoturva ja eheys

- Päähaara on suojattu: muutos vaatii hyväksynnän ja läpäistyt tarkistukset.
- Ylläpitäjillä on kaksivaiheinen tunnistautuminen.
- Tuontien käyttämät avaimet, jos sellaisia tarvitaan, ovat vain CI-ympäristön salaisuuksissa.
- Julkaistun sivuston voi verrata repositorioon: rakennus on toistettava.
- Varmuuskopio: repositorio peilataan vähintään yhteen toiseen paikkaan.

## Suorituskyky ja saavutettavuus

- Ensimmäinen näkymä toimii ilman JavaScriptiä siltä osin, että ehdokaslista on luettavissa. Suodatus ja arvonta vaativat JavaScriptin.
- Sivusto toimii hitaalla mobiiliyhteydellä.
- Ei ulkoisia fontteja, seurantaa tai upotuksia.
