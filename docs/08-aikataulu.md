# 8. Aikataulu

## Kiinteät päivämäärät

| Päivä | Tapahtuma |
| --- | --- |
| 9.3.2027 | Ehdokashakemukset jätettävä vaalipiirilautakunnille |
| 18.3.2027 | Ehdokasasettelu ja ehdokasnumerot vahvistetaan |
| 7.4.–13.4.2027 | Ennakkoäänestys kotimaassa |
| 7.4.–10.4.2027 | Ennakkoäänestys ulkomailla |
| 18.4.2027 | Vaalipäivä |

Lähde: Helsingin kaupungin vaalisivut ja oikeusministeriön tiedotteet, haettu 29.12.2026.

## Vaiheet

### Tammikuu: perusta

Viikot 1 ja 2

- repositorio julkiseksi, dokumentaatio ja lisenssit paikalleen
- TARKISTETTAVA-kohdat tietolähteistä selvitetty
- trotor/vaalikone-projektin lisenssi ja uudelleenkäytettävyys arvioitu
- skeema ja sanasto ensimmäisenä versiona
- validointi käynnissä jokaiselle muutokselle

Viikot 3 ja 4

- kansanedustajien perustietojen tuonti
- äänestysten tuonti kuluvalta vaalikaudelta
- ryhmälinjasta poikkeamisen laskenta testeineen
- ensimmäinen rakennus: yksi JSON per vaalipiiri, sisältönä istuvat edustajat

Valmis, kun: 200 edustajan tiedot rakentuvat repositoriosta toistettavasti ja jokaisella tiedolla on lähde.

### Helmikuu: tuote

Viikot 5 ja 6

- käyttöliittymä: vaalipiirin valinta, lista, suodattimet, kortti, arvonta
- "ei tietoa" -käsittely kaikissa suodattimissa
- virheilmoituksen pohja ja käsittelyprosessi

Viikot 7 ja 8

- aiempien vaalien ehdokaslistojen ja tulosten tuonti
- henkilöiden yhdistäminen vaalien välillä, epävarmat käsin
- puolueenvaihtojen ja vaalihistorian laskenta
- ehdokasrekisterin tuonnin kenraaliharjoitus vuoden 2023 aineistolla
- hiljainen julkaisu osoitteessa randokone.fi

Valmis, kun: ulkopuolinen henkilö pystyy puhelimella rajaamaan oman vaalipiirinsä edustajat ja arpomaan yhden ilman ohjeita.

### Maaliskuun alku: valmistautuminen

- ylläpitäjiä tavoitteena kolme (tavoite, ei avauksen ehto)
- isännöinti päätetty ja varapaikka testattu
- saavutettavuuden läpikäynti
- kuormituksen ja julkaisuputken testaus
- juristin arvio toimituksellisen linjan TARKISTETTAVA-kohdista
- tiedote ja yhteydenotot valmiina odottamaan

### 18.3.: ehdokaslistat

- vahvistetut ehdokkaat tuodaan vuorokauden kuluessa julkaisusta
- yhdistäminen aiempaan vaalihistoriaan, epävarmat tapaukset käsin
- tarkistus: jokaisen vaalipiirin ehdokasmäärä vastaa virallista lukua
- julkinen avaus

### 18.3.–6.4.: näkyvyys ja korjaukset

- yhteydenotot mediaan ja kansalaisyhteiskunnan toimijoihin
- puolueille ja ehdokkaille tieto korjauskanavasta
- virheilmoitusten käsittely päivittäin
- ei uusia ominaisuuksia viimeisellä viikolla

### 7.4.–18.4.: äänestysaika

- ominaisuudet ja suodattimet jäädytetty
- vain korjauksia, jokainen merkitään näkyvästi
- päivystys: joku ylläpitäjistä tavoitettavissa päivittäin

### Vaalien jälkeen

- tulokset tuodaan ja aineisto arkistoidaan versiona
- julkinen loppuraportti: käyttö, virheilmoitukset, korjaukset, opit
- päätös jatkosta: seuraavat vaalit, tunnistettu osallistuminen, oikeushenkilö, tietojen säilytys

## Riskit

| Riski | Varautuminen |
| --- | --- |
| Ehdokasaineisto ei ole koneluettavassa muodossa 18.3. | Kenraaliharjoitus vanhalla aineistolla, varasuunnitelmana tulospalvelun sivujen jäsentäminen. |
| Eduskunnan uusi rajapinta ei kata tarvittavaa historiaa | Ensimmäinen julkaisu rajataan kuluvaan vaalikauteen. Rajaus sanotaan palvelussa. |
| Henkilöiden yhdistämisessä virheitä | Epävarmat jätetään yhdistämättä. Jokainen käsin tehty yhdistäminen on julkinen. |
| Työmäärä kasautuu yhdelle ihmiselle | Lähes kaikki aineisto on tuotua. Ylläpitäjiä tavoitellaan kolme. Yksin avattaessa käsin tehtävät muutokset minimoidaan. |
| Väitteet puolueellisuudesta | Samat säännöt kaikille, julkinen laskenta, ylläpitäjien sidonnaisuudet julkisia. |
| Oikeudellinen vaatimus | Rikostuomiot rajattu pois, juristin arvio ennen avausta, korjauskanava ja vastinemahdollisuus. |
| Palvelunestohyökkäys | Isännöinti, jossa torjunta on mukana. Varapaikka ja erillinen nimipalvelu. |
| Häirintä ylläpitäjää kohtaan | Kotiosoite pidetään erillään kaikesta hankkeeseen liittyvästä. Yhteydenotot erilliseen osoitteeseen. |
