# 3. Tietolähteet

Tämä dokumentti kertoo, mistä tiedot tulevat ja miten ne tuodaan. Lähteet on selvitetty 29.12.2026 julkisista dokumenteista ja muiden avointen projektien kuvauksista. Kohdat, joita ei saatu varmistettua, on merkitty sanalla TARKISTETTAVA.

## Yhteenveto

| Tieto | Lähde | Kattavuus | Tila |
| --- | --- | --- | --- |
| Kansanedustajien perustiedot | api.eduskunta.fi | kaikki edustajat vuodesta 1907 | selvitetty |
| Koulutus, työura, luottamustehtävät | api.eduskunta.fi | vain edustajat | selvitetty, rakenne alla |
| Täysistuntoäänestykset | api.eduskunta.fi | vuodesta 2008 alkaen | selvitetty |
| Ehdokkaat 2027 | tulospalvelu.vaalit.fi, CSV | kaikki ehdokkaat | muoto ja kentät selvitetty vuoden 2023 tiedostosta |
| Aiemmat eduskuntavaalit | tulospalvelu.vaalit.fi, CSV | 2011, 2015, 2019, 2023 | tuotu |
| Kunta-, alue- ja europarlamenttivaalit | tulospalvelu.vaalit.fi | tiedostot olemassa, katso alla | tuonti tekemättä |

## Eduskunnan avoin data

### Rajapinta

Eduskunnan uusi rajapinta on osoitteessa `https://api.eduskunta.fi/api/v1`, ja sen OpenAPI-kuvaus on osoitteessa `https://api.eduskunta.fi/openapi.json`.

- Julkinen, ei vaadi tunnistautumista, palauttaa JSON-muotoa.
- Pyyntörajat: 180 GET-pyyntöä ja 90 POST-pyyntöä minuutissa osoitetta kohden.
- Haku palauttaa enintään 10 000 tietuetta kerralla.
- Suuret aineistot haetaan vientityönä: `POST /search/dataset` käynnistää työn, `GET /search/dataset/status/{jobId}` kertoo tilan, ja valmis aineisto ladataan NDJSON-tiedostona. Samanaikaisia töitä on rajoitettu.

Vanha palvelu avoindata.eduskunta.fi on poistumassa. Palvelun oma ilmoitus kertoo sen poistuvan käytöstä vuoden 2026 lopussa, ja eduskunnan avoimen datan sivu puhuu vuodesta 2027. Erään avoimen projektin mukaan vanhan palvelun äänestystaulussa oli 26.11.2026 enää 166 riviä. Vanhaa palvelua ei käytetä.

### Kansanedustajan tiedot

Päätepisteet: `GET /kansanedustajat/{id}` ja `GET /reference-data/kansanedustajat`.

| Kenttä rajapinnassa | Sisältö | Käyttö Randokoneessa |
| --- | --- | --- |
| `henkilonro` | eduskunnan henkilönumero | ulkoinen tunniste, yhdistää äänestyksiin |
| `syntymavuosi` | vuosi | `syntymavuosi` |
| `kotikunta` | kunta | `kotikunta` |
| `ammatti` | nimike | `ammattinimike` |
| `eduskuntaryhmat` | ryhmät alku- ja loppupäivineen | `eduskuntaryhma`, puolueenvaihdot |
| `edustajatoimet` | edustajakaudet päivineen | `edustajakausi` |
| `vaalipiirit` | vaalipiirit | `ehdokkuus`-tietojen tarkistus |
| `koulutukset` | `vuosi`, `nimi`, `oppilaitos` | `tutkinto` |
| `tyoura` | `tyopaikka`, `aikajakso` (yksi tekstikenttä) | `tyohistoria` |
| `toimielinjasenyydet` | `nimi`, `rooli`, `alkupvm`, `loppupvm` | `luottamustehtava` |
| `valiokuntajasenyydet` | valiokunta, rooli, päivät | näytetään kortissa |
| `sidonnaisuudet` | ilmoitetut sidonnaisuudet | ei käytössä ensimmäisessä julkaisussa |

Huomiot:

- Edustajantoimen keskeytykset ovat rajapinnassa omassa kentässään (`edustajatoimiKeskeytynyt`), ja keskeytyneen edustajan kausi näkyy silti avoimena. Kymmenen edustajan toimi on keskeytynyt Euroopan parlamentin jäsenyyden vuoksi 16.7.2024 alkaen. Tuonti vähentää keskeytykset kausista (P41). Keskeytys tuodaan myös omana väitteenään syineen (P43). 219 henkilön aineistossa on 17 keskeytystä, kaikki syyllä "Europarlamentin jäsenyys". Pysyvän poistumisen syytä rajapinta ei anna.
- Koulutus on rakenteista, mutta tutkinnon tasoa ei ole omana kenttänään, ja tutkinnon nimi on vapaata tekstiä: 219 henkilöllä on 395 merkintää ja 217 eri nimeä, joukossa kursseja ja arvonimiä. Nimi luokitellaan tasolle julkisella vastaavuustaulukolla (P29). Tulos nykyisellä taulukolla: 125 henkilöllä varma taso, 39:llä taso muodossa "vähintään", 16:lla tutkintoja mutta ei yhtään luokiteltua, 39:llä ei tutkintotietoa.
- Työuran ajanjakso on vapaamuotoinen merkkijono. Se näytetään sellaisenaan eikä sitä jäsennetä alku- ja loppuvuodeksi.
- Päivämäärät ja vuodet ovat rajapinnassa merkkijonoja, joten tuonti tarkistaa niiden muodon.

### Äänestykset

Päätepisteet: `GET /taysistunnot/aanestykset/{aanestystunnus}`, `GET /taysistunnot/istunnon-aanestykset/{istuntotunnus}` ja vientityö hakutyypillä `Aanestys`.

Jokainen äänestys sisältää kentän `aanestystapahtumat`, jossa on jokaisesta edustajasta nimi, henkilönumero, vaalipiiri, eduskuntaryhmä äänestyshetkellä ja äänestyskäyttäytyminen. Yhteenveto on kentässä `aanestystulos` (jaa, ei, tyhjiä, poissa).

Tämä riittää ryhmälinjasta poikkeamisen laskentaan sellaisenaan: ryhmä äänestyshetkellä tulee suoraan äänestystiedosta.

Kattavuus, tarkistettu rajapinnasta 29.12.2026:

- Äänestyksiä on istuntovuodesta 2008 alkaen. Vuosilta 2001 - 2007 laskentakysely palauttaa nollan.
- Äänestyksiä on yhteensä 15 949.
- Vuosien 2023 - 2026 tuonti: 3 158 äänestystä, jokainen vuosi täsmää laskentakyselyyn, eikä yhdenkään äänestyksen edustajarivien summa poikkea lähteen ilmoittamasta tuloksesta.
- Ryhmälyhenne on kaikilla näiden vuosien äänestysriveillä.
- Mitätöityjä äänestyksiä on kahdeksan. Ne jätetään laskennasta pois.

Vaalikauden rajaus: vuoden 2023 aineistossa on myös edellisen eduskunnan äänestyksiä. Kuluvan vaalikauden laskentaan otetaan äänestykset 5.4.2023 alkaen, jolloin nykyisten edustajien edustajantoimi alkoi. Näitä on 3 150. Päätetty, katso päätösloki P34.

Tallennusmuoto: rajapinnan äänestystietue on noin 75 kilotavua, koska jokainen edustajarivi toistaa nimet ja ryhmät kolmella kielellä. Neljän vuoden raakavienti on noin 240 megatavua. Repositorioon tallennetaan tiivis muoto (tunnus, päivä, otsikot, asia, tulos ja jokaisen edustajan henkilönumero, ryhmälyhenne ja ääni), joka on neljältä vuodelta noin 330 kilotavua pakattuna. Raakaviennin SHA-256-tiiviste tallennetaan tuonnin tietoihin, ja jokaisella äänestyksellä on osoite, josta alkuperäinen tietue on haettavissa. Päätetty, katso päätösloki P33.

Kansanedustajien tietojen kattavuus, 200 nykyistä edustajaa 29.12.2026:

| Tieto | Edustajia, joilla tieto on |
| --- | --- |
| syntymävuosi, kotikunta, ammattinimike, eduskuntaryhmä, edustajakausi | 200 |
| vähintään yksi tutkinto | 162 |
| vähintään yksi työuramerkintä | 136 |

Koulutus puuttuu siis 38 istuvalta edustajalta ja työura 64:ltä. "Ei tietoa" koskee myös osaa istuvista edustajista, ei vain uusia ehdokkaita.

Ryhmälinjalaskennan tarkistus: vaalikauden aineistolla 199 edustajaa saa luvun (puhemies ei äänestä). Poikkeamaosuuden mediaani on 0,07 prosenttia ja suurin arvo 9,13 prosenttia. Yhden edustajan tulos (ei yhtään poikkeamaa) vastaa toisen palvelun julkaisemaa tietoa samasta edustajasta.

Tunnetut puutteet toisen projektin täsmäytyksen mukaan:

- ryhmäkoodi puuttuu osasta rajapinnan äänestysrivejä
- pienten ryhmien koodit eivät aina vastaa ryhmäjäsenyyksien koodeja
- kaksi vanhan palvelun äänestystä puuttuu uudesta rajapinnasta

Varautuminen: jos ryhmäkoodi puuttuu äänestysriviltä, ryhmä haetaan edustajan `eduskuntaryhmat`-tiedoista äänestyspäivän mukaan. Jos sekään ei anna yksiselitteistä tulosta, rivi jätetään poikkeamalaskennasta pois ja määrä raportoidaan.

### Lisenssi

Muut palvelut ilmoittavat eduskunnan avoimen datan lisenssiksi CC BY 4.0. TARKISTETTAVA eduskunnan omalta sivulta tai osoitteesta avoindata@eduskunta.fi ennen julkaisua. Lähdemerkintä tehdään joka tapauksessa.

### Ryhmälinjasta poikkeamisen laskenta

Määritelmä on päätetty (P14) ja julkinen, jotta kuka tahansa voi toistaa laskennan.

1. Jokaisessa äänestyksessä lasketaan edustajan sen hetkisen eduskuntaryhmän enemmistökanta niiden jäsenten Jaa- ja Ei-äänistä, jotka äänestivät.
2. Edustaja on poikennut linjasta, jos hän äänesti Jaa tai Ei ja ääni oli ryhmän enemmistön vastainen.
3. Tyhjää ja Poissa eivät ole poikkeamia. Ne raportoidaan erikseen.
4. Jos ryhmän Jaa- ja Ei-äänet menivät tasan, äänestys jätetään laskennasta pois.
5. Yhden hengen ryhmän edustajalle tietoa ei lasketa. Näytetään "ei laskettavissa".

Näyttäminen: prosenttiluvun rinnalla näytetään aina luettelo niistä äänestyksistä, joissa edustaja poikkesi, linkkeineen eduskunnan sivulle.

## Ehdokasrekisteri

### Vuoden 2023 malli

Oikeusministeriön tieto- ja tulospalvelu julkaisi vuoden 2023 ehdokkaat ja puolueet ladattavina CSV-tiedostoina, joissa ovat koko maan kaikkien vaalipiirien ehdokkaat. Palvelun mukaan tiedot ovat julkisia ja maksutta hyödynnettävissä.

- Sivu: `https://tulospalvelu.vaalit.fi/EKV-2023/fi/ladattavat_tiedostot_ehd.html`
- Ehdokastiedosto: `https://tulospalvelu.vaalit.fi/EKV-2023/ekv-2023_ehd_maa.csv.zip`
- Tiedostot ovat puolipisteellä eroteltuja, ilman otsikkoriviä. Otsikkorivit ja kenttäkuvaus ovat erillisissä ohjetiedostoissa samalla sivulla.
- Verkkosivun ehdokaslista näyttää ehdokasnumeron, nimen, ammatin ja kotikunnan.

Kentät, tarkistettu tiedostokuvauksesta ja vuoden 2023 tiedostosta 29.12.2026:

| Tieto | Tiedostossa | Huomio |
| --- | --- | --- |
| Nimi, ehdokasnumero, vaalipiiri, puolue tai lista | on | Etunimi voi olla muodossa `Kike (Ritva)` tai `Ritva "Kike"`. |
| Ikä vaalipäivänä | on | Syntymävuotta ei ole. Syntymävuosi tunnetaan vain vuoden tarkkuudella. |
| Ammatti | on | Kuvauksen mukaan vapaateksti, ehdokkaan itse ilmoittama. |
| Kotikunta | on | Kuntakoodi ja nimi. |
| Istuva kansanedustaja, kunnanvaltuutettu, aluevaltuutettu, europarlamentaarikko | on | Neljä merkintää. Luottamustehtävät saadaan siis suoraan rekisteristä. |
| Pysyvä puoluetunniste | on | Pysyy samana rekisteröidyillä puolueilla. Ei pysy, kun valitsijayhdistys rekisteröityy puolueeksi tai lista vaihtaa nimeä. |
| Sukupuoli, ehdokkaan kieli | on | Ei tuoda. Eivät kuulu sanastoon. |
| Valintatieto | tulostiedostossa | Vaalipiiritason rivillä: valittu, varalla, ei valittu. |

Tiedostot ovat ISO-8859-1-merkistössä, puolipisteellä eroteltuja, ilman otsikkoriviä.

Ehdokasasettelutiedosto (`fi/ehd_maa.csv`) sisältää yhden rivin ehdokasta kohden. Tulostiedosto (`..._ehd_maa.csv.zip`) sisältää rivin ehdokasta ja aluetta kohden ja on purettuna noin 300 megatavua, joten se luetaan suoraan pakkauksesta.

### Vuosi 2027

Oikeusministeriö on päättänyt, että vuoden 2027 eduskuntavaalit toimitetaan nykyisellä vaalitietojärjestelmällä. On siis todennäköistä, että tiedostot julkaistaan samassa muodossa kuin 2023.

- Ehdokashakemukset jätetään 9.3.2027.
- Ehdokasasettelu vahvistetaan 18.3.2027.

Tuontiskripti kirjoitetaan ja testataan vuoden 2023 tiedostolla. 18.3. jää tarkistettavaksi vain se, onko muoto muuttunut.

## Aiemmat vaalit

Puolueenvaihdot, ensikertalaisuus ja aiemmat valinnat lasketaan aiempien vaalien ehdokaslistoista ja tuloksista. Tavoitekattavuus on päätetty (P25): vuodesta 2011 alkaen.

| Vaalit | Vuodet | Tila 29.12.2026 |
| --- | --- | --- |
| Eduskuntavaalit | 2011, 2015, 2019, 2023 | Tuotu. Kaikki neljä tiedostoa jäsentyvät samalla tavalla, ja jokaisessa on 200 valittua. |
| Kuntavaalit | 2017, 2021, 2025 | Tiedostot ovat tulospalvelussa. Tuonti tekemättä. Vuosi 2012 tarkistamatta. |
| Aluevaalit | 2022, 2025 | Tiedostot ovat tulospalvelussa. Tuonti tekemättä. |
| Europarlamenttivaalit | 2019, 2024 | Tiedostot ovat tulospalvelussa. Tuonti tekemättä. Vuosi 2014 tarkistamatta. |

Kunta- ja aluevaalien tiedostoista on tarkistettu vain, että ne ovat olemassa. Niiden aluejako on toinen (kunta ja hyvinvointialue), joten tuonti vaatii oman käsittelynsä.

### Mitä aiemmista vaaleista tallennetaan

Aiempien vaalien ehdokasluetteloissa on tuhansia henkilöitä, joista suurin osa ei ole ehdolla 2027. Koko luetteloita ei tallenneta repositorioon. Tiedostot haetaan lähteestä, ja repositorioon tallennetaan vain

- `ehdokkuus`-väitteet niille henkilöille, joilla on henkilötiedosto
- tuonnin tiedot (`data/tuotu/vaalit/<vaali>.json`): lähdeosoitteet, tiedostojen SHA-256-tiivisteet, määrät ja yhdistämisen tulos. Tiedoissa ei ole muiden ehdokkaiden nimiä.

Päätetty, katso päätösloki P36.

### Yhdistämisen tulos

219 henkilötiedostoa (nykyiset ja vaalikaudella poistuneet edustajat):

| Vaalit | Yhdistetty |
| --- | --- |
| 2023 | 219 |
| 2019 | 171 |
| 2015 | 140 |
| 2011 | 82 |

Vuonna 2023 kaikkien 219:n pitää löytyä, koska jokainen heistä oli ehdolla. Automaattinen yhdistäminen löysi 215. Loput neljä ovat tiedostossa `data/yhdistamiset.yaml` perusteluineen: kolme nimenmuutosta ja yksi tapaus, jossa samassa vaalipiirissä oli kaksi samannimistä ja samanikäistä ehdokasta. Ne on hyväksytty (päätösloki P37).

Laatutarkistus: tuonti listaa henkilöt, joiden edustajakausi alkoi 30 päivän sisällä vaaleista mutta joille ei löytynyt ehdokkuutta. Lista on kaikissa neljässä vaalissa tyhjä.

Tunnettu rajoitus: jos henkilö on vaihtanut nimeä ja ollut aiemmin ehdolla tulematta valituksi, aiempi ehdokkuus jää löytymättä, eikä mikään tarkistus huomaa sitä. Tällainen henkilö voi näkyä virheellisesti ensikertalaisena. Korjaus tehdään lisäämällä aiempi nimi tiedostoon `data/yhdistamiset.yaml`.

### Puolueen vaihtuminen

Päätetty (P38): vaihto lasketaan peräkkäisten eduskuntavaalien ehdokkuuksista. Kaksi ehdokkuutta ovat samalla listalla, jos lyhenne on sama, rekisterin pysyvä puoluetunniste on sama tai listat on kirjattu samaksi liikkeeksi tiedostossa `laskenta/listat.yaml`. Laskenta on tiedostossa `laskenta/puolueet.py`.

Tulos 219 henkilötiedostolla:

| Tulos | Henkilöitä |
| --- | --- |
| ei vaihtoa | 210 |
| vähintään yksi vaihto | 8 |
| ei laskettavissa | 1 |

Havaintoja:

- Liike Nyt oli vuonna 2019 valitsijayhdistysten lista (lyhenne Nyt) ja vuonna 2023 rekisteröity puolue (LIIK). Pysyvä puoluetunniste on eri, joten vastaavuus on kirjattu taulukkoon lähteineen.
- Ahvenanmaan vaalipiirin listat ÅS (2015) ja FÅ (2019, 2023) ovat puolueiden yhteislistoja, joiden kokoonpano on vaihdellut. Ne eivät ole sama liike eivätkä puolueita, joten niistä ei voi päätellä vaihtoa. Yhteislistan ehdokkuus jätetään laskennasta pois, ja Ahvenanmaan edustajan tulos on "ei laskettavissa". Päätetty, katso päätösloki P40. Liittyy avoimeen kysymykseen A9.

Rajoitus: laskenta näkee vain sen, millä listalla henkilö oli ehdolla. Vaalikauden aikana tapahtunut eduskuntaryhmän vaihto ei näy ehdokkuuksista ennen seuraavia vaaleja. Eduskuntaryhmät näkyvät kortissa erikseen `eduskuntaryhma`-väitteinä päivämäärineen.

Vaihtoehtoinen lähde: Tilastokeskuksen StatFin-tietokanta (pxdata.stat.fi, taulut `evaa` ja `kvaa`). Ensisijainen lähde on oikeusministeriön tulospalvelu, koska se on alkuperäinen rekisteri.

Kattavuus kirjataan palveluun näkyviin. "Ensikertalainen" tarkoittaa "ei ehdolla eduskuntavaaleissa vuodesta 2011 alkaen", ja se sanotaan juuri niin.

## Uudelleenkäytettävät avoimet projektit

| Projekti | Lisenssi | Kieli | Mitä tuo | Sopivuus |
| --- | --- | --- | --- | --- |
| lapanti/eduskuntapaatokset | AGPL-3.0 tai uudempi, johdettu data CC BY 4.0 | Python | edustajat, äänestykset 2015 alkaen edustajittain, puheenvuorot, kysymykset, täsmäytys vanhaan palveluun | Hyvä. Sama lisenssi kuin Randokoneella, ja äänestysrivillä on ryhmä äänestyshetkellä. |
| trotor/vaalikone | MIT | Python 3.12 tai uudempi | äänestykset 2019 alkaen, ehdokkaat Tilastokeskuksesta, vaalirahoitus, puolueohjelmat | Osittain. Ehdokastuonti on käyttökelpoinen varalähteenä. Pääosa projektista on tekoälyhakua varten. |

Molempien lisenssit sallivat koodin käytön AGPL-lisensoidussa projektissa, kun alkuperäiset tekijänoikeus- ja lisenssimerkinnät säilytetään. Tämä on yleinen käsitys lisenssien yhteensopivuudesta, ei oikeudellinen arvio.

Päätetty (päätösloki P30): eduskunnan aineiston tuonti rakennetaan lapanti/eduskuntapaatokset-projektin latausosan pohjalta tai sen mallin mukaan. Ehdokasrekisterin tuonti oikeusministeriön CSV-tiedostoista kirjoitetaan itse, koska kumpikaan projekti ei käytä sitä lähdettä.

Ennen käyttöä projektien koodi luetaan läpi. Tässä esitetty perustuu niiden README-kuvauksiin.

## Tuonnin säännöt

1. Jokainen tuonti on skripti repositoriossa. Käsin kopioitua dataa ei ole.
2. Jokainen tuotu väite saa lähteen osoitteen ja hakupäivän.
3. Raaka-aineisto tallennetaan sellaisenaan hakemistoon `data/raaka/`, jotta tuonnin voi toistaa ja tarkistaa. Poikkeus on äänestysaineisto, josta tallennetaan tiivis muoto ja raakaviennin tarkistussumma (P33).
4. Tuonti ei koskaan ylikirjoita `kuratoitu`- tai `itse-ilmoitettu`-väitteitä.
5. Jos lähde ja aiempi tuonti eroavat, ero näkyy muutoksena Git-historiassa. Sitä ei peitetä.
6. Tuonnit ajetaan ajastetusti. Vaalien alla äänestysaineisto päivitetään päivittäin.
7. Tuonti noudattaa lähteen pyyntörajoja ja käyttää vientitöitä suurille aineistoille.

## Lähteet, joita ei käytetä

- sosiaalinen media ja ehdokkaiden omat sivut tietojen lähteenä (poikkeus: tunnistettu oma ilmoitus myöhemmässä vaiheessa)
- nimettömät sivustot ja keskustelupalstat
- muiden palvelujen johdetut luvut. Randokone laskee omansa alkuperäisestä aineistosta.
- vaalikoneiden vastausaineistot. Ne ovat lupauksia ja mielipiteitä.
- LinkedIn tietojen hakulähteenä. Profiileja ei haeta eikä kerätä. Ehdokas voi vaiheessa 2 itse liittää oman profiilinsa viitteeksi (P31).
