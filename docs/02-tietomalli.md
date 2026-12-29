# 2. Tietomalli

## Perusajatus

Aineisto on julkinen Git-repositorio. Jokainen henkilö on yksi tiedosto. Jokainen tieto henkilöstä on väite, jolla on lähde. Sivusto rakennetaan repositoriosta, joten mitään ei voi näyttää ilman lähdettä.

Git-historia on samalla muutosloki: kuka muutti, mitä, milloin ja millä perusteella.

## Kolme tiedon alkuperää

| Alkuperä | Kuvaus | Muokkaus |
| --- | --- | --- |
| `tuotu` | Haettu koneellisesti virallisesta lähteestä. | Ei koskaan käsin. Virhe korjataan tuontiskriptiin tai ilmoitetaan lähteen ylläpitäjälle. |
| `kuratoitu` | Ihmisen lisäämä, lähteellä todennettu. | Muutosehdotuksella ja tarkistuksella. |
| `itse-ilmoitettu` | Ehdokkaan itse ilmoittama. Käytössä vasta tunnistautumisen myötä. | Näytetään aina merkinnällä "ehdokkaan oma ilmoitus". |

## Henkilötiedosto

Sijainti: `data/henkilot/<tunniste>.yaml`

Tunniste muodostetaan nimestä ja syntymävuodesta, esimerkiksi `virtanen-maija-1975`. Henkilötunnusta ei käsitellä eikä tallenneta missään vaiheessa.

```yaml
tunniste: virtanen-maija-1975
nimi:
  etunimi: Maija
  sukunimi: Virtanen
ulkoiset_tunnisteet:
  eduskunta: "1234"        # eduskunnan henkilönumero, jos on
vaitteet:
  - ominaisuus: syntymavuosi
    arvo: 1975
    alkupera: tuotu
    lahde:
      tyyppi: virallinen-rekisteri
      nimi: Eduskuntavaalien 2027 ehdokasrekisteri
      url: https://esimerkki.invalid/ehdokasrekisteri
      haettu: 2027-03-18

  - ominaisuus: puolue
    arvo: KOK
    alkaen: 2015-04-19
    paattyen: null
    alkupera: tuotu
    lahde:
      tyyppi: virallinen-rekisteri
      nimi: Eduskuntavaalien 2015 ehdokasrekisteri
      url: https://esimerkki.invalid/ekv-2015
      haettu: 2027-01-20
```

Esimerkin henkilö ja osoitteet ovat keksittyjä.

## Väitteen kentät

| Kenttä | Pakollinen | Kuvaus |
| --- | --- | --- |
| `ominaisuus` | kyllä | Arvo suljetusta sanastosta, katso alla. |
| `arvo` | kyllä | Ominaisuuden mukainen rakenteinen arvo. Ei vapaata tekstiä. |
| `alkaen`, `paattyen` | ei | Voimassaoloaika, jos tieto on ajallinen. |
| `alkupera` | kyllä | `tuotu`, `kuratoitu` tai `itse-ilmoitettu`. |
| `lahde.tyyppi` | kyllä | Katso lähdetyypit. |
| `lahde.nimi` | kyllä | Lähteen nimi ihmisen luettavassa muodossa. |
| `lahde.url` | kyllä | Suora osoite lähteeseen. |
| `lahde.haettu` | kyllä | Päivä, jolloin tieto on haettu tai tarkistettu. |
| `lahde.arkistoitu_url` | ei | Arkistokopio siltä varalta, että lähde muuttuu. |

## Ominaisuuksien sanasto

Sanasto on suljettu. Uusi ominaisuus vaatii päätöksen ja kirjauksen päätöslokiin. Tämä on tarkoituksellista: kun vapaata tekstikenttää ei ole, mielipiteille ei ole paikkaa.

| Ominaisuus | Arvo | Lähde ensimmäisessä julkaisussa |
| --- | --- | --- |
| `syntymavuosi` | vuosi | ehdokasrekisteri, eduskunta |
| `kotikunta` | kuntakoodi | ehdokasrekisteri |
| `ammattinimike` | ehdokasrekisterin nimike sellaisenaan | ehdokasrekisteri |
| `puolue` | puolueen lyhenne, voimassaoloaika | ehdokasrekisterit, eduskunta |
| `ehdokkuus` | vaali, vuosi, vaalipiiri tai kunta, puolue (listan lyhenne), pysyvä puoluetunniste, numero, tulos | ehdokasrekisterit ja vaalitulokset |
| `edustajakausi` | toimielin, alkaen, päättyen | eduskunta, vaalitulokset |
| `eduskuntaryhma` | ryhmä, voimassaoloaika | eduskunta |
| `edustajantoimen_keskeytys` | toimielin, syy lähteen mukaan, voimassaoloaika | eduskunta |
| `tutkinto` | vuosi, nimi, oppilaitos | eduskunta (vain edustajat) |
| `tyohistoria` | työpaikka, ajanjakso lähteen muodossa | eduskunta (vain edustajat) |
| `luottamustehtava` | toimielin, tehtävä, alkaen, päättyen | vaalitulokset, eduskunta |

`ehdokkuus`-arvon `tulos` on yksi seuraavista: `valittu`, `varasijalla`, `ei-valittu`, `ei-tiedossa`.

## Lähdetyypit

| Tyyppi | Esimerkki |
| --- | --- |
| `virallinen-rekisteri` | ehdokasrekisteri, vaalien tulospalvelu |
| `eduskunta` | eduskunnan avoin data ja verkkopalvelu |
| `viranomaisasiakirja` | kunnan tai hyvinvointialueen pöytäkirja |
| `oppilaitos` | oppilaitoksen julkinen tutkintotieto |
| `media` | Julkisen sanan neuvoston ohjeisiin sitoutunut tiedotusväline, vain toissijaisena lähteenä |
| `oma-ilmoitus` | ehdokkaan tunnistettu oma ilmoitus, viitteenä voi olla ehdokkaan oma LinkedIn-profiili (vaihe 2) |

## Johdetut tiedot

Seuraavia ei tallenneta henkilötiedostoon. Ne lasketaan rakennusvaiheessa väitteistä ja tuoduista aineistoista, ja laskentasääntö on dokumentoitu.

| Johdettu tieto | Laskentaperuste |
| --- | --- |
| Ikä vaalipäivänä | `syntymavuosi`. Näytetään muodossa "täyttää vuonna 2027 X vuotta", koska vain vuosi on tiedossa. |
| Ensikertalainen | Ei yhtään aiempaa `ehdokkuus`-väitettä eduskuntavaaleissa. |
| Aiemmin valittu | Vähintään yksi `ehdokkuus`, jonka tulos on `valittu`, eriteltynä toimielimittäin. |
| Istuva kansanedustaja | Voimassa oleva `edustajakausi` eduskunnassa. |
| Puoluetta vaihtanut | Peräkkäisten eduskuntavaalien ehdokkuudet eri listoilla. Saman liikkeen eri nimet ja yhteislistat käsitellään tiedoston `laskenta/listat.yaml` mukaan (P38). Kolme arvoa: kyllä, ei, ei laskettavissa. |
| Ryhmälinjasta poikkeaminen | Katso tietolähteet, kohta äänestykset. |
| Tutkinnon taso | Luokitellaan tutkinnon nimestä julkisella taulukolla `laskenta/tutkintotasot.yaml` (P29). Taso on korkein luokiteltu. Jos henkilöllä on luokittelematon tutkinto, joka voisi olla korkeampi, taso merkitään epävarmaksi. Tasoluokat ovat Tilastokeskuksen Kansallisen koulutusluokituksen 2016 mukaiset (P32, tarkennus E30). |

## Äänestysaineisto

Täysistuntoäänestyksiä ei tallenneta henkilötiedostoihin, koska niitä on tuhansia edustajaa kohden. Ne tuodaan omaan hakemistoonsa `data/tuotu/aanestykset/` ja yhdistetään henkilöön eduskunnan henkilönumerolla.

## Henkilöiden yhdistäminen eri vaalien välillä

Koska henkilötunnusta ei käytetä, sama henkilö tunnistetaan eri vaalien ehdokaslistoista nimen, syntymävuoden ja kotikunnan perusteella.

1. Täsmälleen sama nimi ja syntymävuosi: yhdistetään automaattisesti. Jos lähde antaa iän eikä syntymävuotta, hyväksytään yhden vuoden ero.
2. Nimi muuttunut tai syntymävuosi puuttuu lähteestä: yhdistämisehdotus menee ihmisen tarkistettavaksi.
3. Epävarma tapaus jätetään yhdistämättä. Väärä yhdistäminen on pahempi virhe kuin puuttuva.

Jokainen käsin tehty yhdistäminen kirjataan tiedostoon `data/yhdistamiset.yaml` perusteluineen.

## Validointi

Jokainen muutos tarkistetaan automaattisesti ennen hyväksyntää:

- tiedosto noudattaa skeemaa (`skeema/henkilo.schema.json`)
- jokaisella väitteellä on täydellinen lähde
- `ominaisuus` kuuluu sanastoon
- `tuotu`-alkuperän väitettä ei ole muokattu käsin
- lähteen osoite vastaa
