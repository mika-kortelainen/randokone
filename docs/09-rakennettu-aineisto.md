# 9. Rakennettu aineisto

Rakennusvaihe muuntaa henkilötiedostot ja tuodut aineistot muotoon, jota sivusto lukee. Tämä dokumentti on sivuston ja aineiston välinen sopimus.

```
python -m rakennus.rakenna [kohdehakemisto]
```

Tuloste menee oletuksena hakemistoon `rakennettu/`. Sitä ei tallenneta repositorioon, koska sen voi aina rakentaa uudelleen.

## Periaatteet

1. Kaikki johdettu tieto lasketaan rakennusvaiheessa. Selain ei laske mitään, se vain suodattaa ja arpoo.
2. Tuntematon tieto on `null`. Kenttä ei koskaan puutu, eikä tuntemattomalle anneta oletusarvoa.
3. Sama syöte tuottaa tavulleen saman tulosteen. Vain `meta.json` sisältää rakennushetken.
4. Jokaisessa tiedostossa on `muotoversio`. Sitä kasvatetaan, kun muoto muuttuu tavalla, joka rikkoo sivuston.

## Tiedostot

| Tiedosto | Sisältö | Milloin sivusto lataa |
| --- | --- | --- |
| `meta.json` | rakennuksen tiedot ja aineiston kattavuus | aina |
| `vaalipiirit.json` | vaalipiirit ja henkilömäärät | aina |
| `vaalipiirit/<tunnus>.json` | yhden vaalipiirin henkilöt suodatustiedoin | kun vaalipiiri valitaan |
| `henkilot/<tunniste>.json` | yhden henkilön kortti | kun kortti avataan |

Nykyisellä aineistolla (219 henkilöä) suurin vaalipiiritiedosto on noin 30 kilotavua ja koko tuloste noin 5 megatavua.

## meta.json

| Kenttä | Sisältö |
| --- | --- |
| `rakennettu` | rakennushetki (UTC) |
| `vaali` | `{laji, vuosi}`, nyt eduskuntavaalit 2027 |
| `henkiloita`, `istuvia`, `vaalipiireja` | määrät |
| `ilman_vaalipiiria` | henkilöt, joille ei löytynyt vaalipiiriä (ei yhtään ehdokkuutta) |
| `kattavuus.aanestykset` | `{maara, alkaen, asti}` |
| `kattavuus.eduskuntavaalit` | vuodet, joilta ehdokkuuksia on tuotu |
| `kattavuus.ehdokkaat_2027` | onko vuoden 2027 ehdokasrekisteri tuotu |
| `kattavuus.tutkintotasoja_luokiteltu` | tutkintonimien määrä vastaavuustaulukossa |

Sivusto näyttää kattavuuden käyttäjälle. Esimerkiksi "ensikertalainen" tarkoittaa "ei ehdolla eduskuntavaaleissa vuodesta 2011 alkaen", ja vuosi tulee tästä tiedostosta.

## vaalipiirit/&lt;tunnus&gt;.json

Kentät `tunnus`, `nimi` ja `henkilot`. Henkilöt ovat sukunimen mukaisessa järjestyksessä. Sivusto arpoo näyttöjärjestyksen itse (P17).

Jokainen henkilö:

| Kenttä | Tyyppi | Sisältö | Tuntematon |
| --- | --- | --- | --- |
| `tunniste` | teksti | henkilötiedoston tunniste | ei koskaan |
| `etunimi`, `sukunimi` | teksti | | ei koskaan |
| `syntymavuosi` | luku | | `null` |
| `ika_vaalivuonna` | luku | ikä, jonka henkilö täyttää vaalivuonna | `null` |
| `kotikunta` | teksti | | `null` |
| `ammattinimike` | teksti | näytetään, ei suodateta (P15) | `null` |
| `lista` | teksti | viimeisimmän eduskuntavaaliehdokkuuden listan lyhenne | `null` |
| `listan_vuosi` | luku | minkä vuoden ehdokkuudesta `lista` on | `null` |
| `ehdokasnumero` | luku | vain vuoden 2027 ehdokkuudesta | `null` |
| `eduskuntaryhma` | teksti | nykyinen ryhmä, vain istuvalla edustajalla | `null` |
| `istuva` | tosi tai epätosi | istuu nyt eduskunnassa | ei koskaan |
| `ollut_kansanedustaja` | tosi tai epätosi | on tai on ollut kansanedustaja | ei koskaan |
| `kokemus` | teksti | katso alla | ei koskaan |
| `ehdokkuuksia` | luku | tuotujen eduskuntavaaliehdokkuuksien määrä | ei koskaan |
| `valittu_kertaa` | luku | kuinka monessa niistä tuli valituksi | ei koskaan |
| `puoluetta_vaihtanut` | tosi, epätosi tai `null` | katso `laskenta/puolueet.py` | `null` = ei laskettavissa |
| `koulutustaso` | teksti | korkein luokiteltu taso tai `ei-luokiteltu` | `null` = ei tutkintotietoa |
| `koulutustaso_epavarma` | tosi tai epätosi | tosi, jos henkilöllä on luokittelematon tutkinto, joka voisi olla ilmoitettua tasoa korkeampi. Sivusto näyttää tason silloin muodossa "vähintään". | ei koskaan |
| `ryhmalinja` | tietue | katso alla | `null` = ei äänestyksiä |

### kokemus

Luokat perustuvat vaalituloksiin ennen vuoden 2027 vaaleja:

| Arvo | Ehto |
| --- | --- |
| `istuva-kansanedustaja` | istuu nyt eduskunnassa |
| `aiemmin-valittu` | ei istu nyt, mutta on tullut valituksi tuoduissa eduskuntavaaleissa |
| `aiemmin-ehdolla` | on ollut ehdolla tulematta valituksi |
| `ensikertalainen` | ei ehdokkuuksia tuoduissa eduskuntavaaleissa |

Varasijalta eduskuntaan noussut entinen edustaja on `aiemmin-ehdolla`, koska häntä ei valittu vaaleissa. Tieto edustajuudesta on kentässä `ollut_kansanedustaja`.

### koulutustaso

Tasot järjestyksessä: `perusaste`, `toinen-aste`, `erikoisammattikoulutusaste`, `alin-korkea-aste`, `alempi-korkeakouluaste`, `ylempi-korkeakouluaste`, `tutkijakoulutusaste`. Luokittelu on tiedostossa `laskenta/tutkintotasot.yaml`. Kurssit, arvonimet ja keskeneräiset opinnot eivät vaikuta tasoon.

### ryhmalinja

| Kenttä | Sisältö |
| --- | --- |
| `aanestyksia` | äänestykset, joissa edustajalla on rivi kuluvalla vaalikaudella |
| `jaa`, `ei`, `tyhjaa`, `poissa` | jakauma |
| `vertailtavia` | äänestykset, joissa poikkeaman voi laskea (P14) |
| `poikkeamia` | `null`, jos vertailtavia ei ole |
| `poikkeamaosuus` | 0 - 1, neljä desimaalia, tai `null` |

## henkilot/&lt;tunniste&gt;.json

| Kenttä | Sisältö |
| --- | --- |
| `yhteenveto` | sama tietue kuin vaalipiiritiedostossa |
| `vaitteet` | kaikki henkilön väitteet lähteineen sellaisinaan henkilötiedostosta |
| `puolueen_vaihdot` | `{vuodesta, listalta, vuoteen, listalle}` |
| `ryhmalinjan_poikkeamat` | jokainen poikkeama: tunnus, päivä, asia, otsikot, oma ääni, ryhmä, ryhmän enemmistö ja lähdeosoite. Uusin ensin. |
| `lopulliset_aanestykset` | edustajan äänet lopullisissa äänestyksissä laeista: `{tunnus, aani, kanta, ryhma, ryhman_enemmisto}`. `kanta` on `puolesta`, `vastaan`, `tyhjaa` tai `poissa`. Uusin ensin. |
| `ulkoiset_tunnisteet` | esimerkiksi eduskunnan henkilönumero |

Kortti näyttää lähteen jokaisen tiedon vieressä suoraan `vaitteet`-listan `lahde`-kentästä.

## aanestykset.json

Lopulliset äänestykset laeista kuluvalla vaalikaudella (P55), uusin ensin. Valintasääntö on tiedostossa `laskenta/lopulliset.py`.

| Kenttä | Sisältö |
| --- | --- |
| `tunnus`, `pvm`, `lahde` | äänestyksen tunnus, päivä ja lähdeosoite |
| `asia`, `nimeke` | eduskuntatunnus (esimerkiksi `HE 103/2024 vp`) ja asian virallinen nimi |
| `osa`, `osan_nimeke` | lakiehdotuksen numero ja nimi, jos äänestys koski vain osaa esityksestä, muuten `null` |
| `jaa` | `hyvaksyy` tai `hylkaa`: mitä Jaa-ääni tässä äänestyksessä tarkoitti |
| `aanestysotsikko` | äänestyksen otsikko sellaisenaan |
| `valiokunta`, `antaja`, `asiasanat`, `paatos` | mietinnön antanut valiokunta, esityksen antaja, eduskunnan asiasanat ja asian lopputulos |
| `tulos` | `{jaa, ei, tyhjia, poissa}` |
| `ryhmat` | jakauma eduskuntaryhmittäin: `{ryhmä: {jaa, ei, tyhjaa, poissa}}` |
| `ryhmat_yhtenaiset` | `false`, jos jossakin ryhmässä äänestettiin sekä Jaa että Ei |
| `kuvaus`, `kuvaus_tila`, `kuvaus_lahde` | selkokuvaus, sen tila (`luonnos` tai `hyvaksytty`) ja lähde, tai `null` (docs/10) |
| `aiheet` | selkokielisten aiheiden tunnukset, enintään kolme (docs/10) |
| `asiakirja` | linkki esityksen tekstiin tai `null` |

Tiedoston juuressa on lisäksi `aiheet`: aiheluokitus järjestyksessä, `{tunnus, nimi, selite}`.

`meta.json` kertoo kentässä `kattavuus.lopulliset_aanestykset` äänestysten, asioiden, kuvausten ja hyväksyttyjen kuvausten määrän.

## Ennen 18.3.2027

Vuoden 2027 ehdokkaita ei vielä ole, joten aineistossa ovat nykyiset ja vaalikaudella poistuneet edustajat. Vaalipiiri tulee viimeisimmästä ehdokkuudesta (2023). Sivusto näyttää ennen ehdokasasettelun vahvistamista oletuksena istuvat edustajat (`istuva`), ja `meta.json` kertoo kentällä `kattavuus.ehdokkaat_2027`, kumpi tila on voimassa.

Kun vuoden 2027 ehdokasrekisteri tuodaan, vaalipiiri, lista ja ehdokasnumero tulevat siitä, eikä muotoon tarvita muutoksia.

## tarkistus.json

Tarkistussivun aineisto (docs/10): `kuvaukset` on luettelo, jossa jokaisella lailla on `asia`, `nimeke`, `valiokunta`, `kuvaus`, `aiheet`, `tila`, `hyvaksyja`, `hyvaksytty`, `lahde`, `huomio` ja `tiivistelma` (esityksen oma tiivistelmäjakso tai `null`).
