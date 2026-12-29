# 6. Osallistuminen, korjaukset ja tarkistus

## Kaksi vaihetta

| | Vaihe 1: käynnistys | Vaihe 2: tunnistettu osallistuminen |
| --- | --- | --- |
| Milloin | tammikuusta 2027 | vain jos hanke saa käyttäjiä, ja kun taustalla on oikeushenkilö |
| Kuka voi ehdottaa muutosta | kuka tahansa GitHub-tunnuksella | vahvasti tunnistettu henkilö sivuston lomakkeella |
| Mitä voi muuttaa | tuontiskriptejä, koodia, dokumentaatiota, yhdistämisiä | lisäksi kuratoituja ja itse ilmoitettuja tietoja |
| Henkilöllisyys | GitHub-tunnus | tunnistettu, julkisesti nimimerkki |

Vaiheessa 1 lähes kaikki aineisto on tuotua, joten käsin tehtäviä tietomuutoksia on vähän. Tämä on tarkoituksellista: se pitää työmäärän ja väärinkäytön riskin pienenä siihen asti, että tunnistautuminen on käytössä.

## Vaihe 1: miten virheestä ilmoitetaan

1. Ehdokaskortin painike "Ilmoita virheestä" avaa esitäytetyn GitHub-ilmoituksen (issue).
2. Ilmoituksessa on pakolliset kentät: mikä tieto, mikä siinä on väärin, mikä on oikea tieto, lähde linkkinä.
3. Ilman lähdettä ilmoitusta ei käsitellä. Se suljetaan pyynnöllä täydentää.
4. Ylläpitäjä selvittää, onko virhe lähteessä vai tuonnissa.
   - Virhe tuonnissa: korjataan tuontiskripti.
   - Virhe lähteessä: ilmoitetaan lähteen ylläpitäjälle ja lisätään korttiin merkintä "lähteessä mahdollinen virhe, ilmoitettu pp.kk.".
5. Ilmoitus suljetaan julkisella ratkaisulla perusteluineen.

Henkilölle, jolla ei ole GitHub-tunnusta, on sähköpostiosoite. Sähköpostitse tullut ilmoitus kirjataan julkiseksi ilmoitukseksi ilman lähettäjän nimeä.

## Näytön vaatimukset

| Hyväksytään | Ei hyväksytä |
| --- | --- |
| viranomaisen rekisteri tai asiakirja | sosiaalisen median julkaisu |
| eduskunnan, kunnan tai hyvinvointialueen julkaisema tieto | nimetön sivusto tai keskustelupalsta |
| oppilaitoksen julkinen tutkintotieto | kuvakaappaus ilman alkuperäistä osoitetta |
| JSN:n ohjeisiin sitoutunut media, toissijaisena | "kaikki tietävät" |
| ehdokkaan tunnistettu oma ilmoitus (vaihe 2), merkittynä | toisen henkilön ilmoitus ehdokkaan puolesta |

## Tarkistus

- Jokaisen muutoksen hyväksyy joku muu kuin sen tekijä.
- Automaattiset tarkistukset (skeema, lähteet, sanasto) on läpäistävä ennen ihmisen tarkistusta.
- Tarkistaja ei hyväksy yksin muutosta, joka koskee häntä itseään, hänen lähipiiriään tai hänen puolueensa ehdokasta.
- Hylkäys perustellaan aina kirjallisesti ja julkisesti.
- Erimielisyyden ratkaisee vastuuhenkilö. Ratkaisu kirjataan.

## Ylläpitäjät

Tavoite on kolme ylläpitäjää hyväksymisoikeuksin ennen avausta 18.3.2027. Tavoite ei ole avauksen ehto: palvelu avataan, vaikka ylläpitäjiä olisi vain yksi.

Jos ylläpitäjiä on yksi, säännöstä "muutoksen hyväksyy joku muu kuin sen tekijä" joudutaan poikkeamaan. Silloin jokainen yksin hyväksytty muutos merkitään julkisesti sellaiseksi, ja käsin tehtävät tietomuutokset pidetään minimissä.

Ylläpitäjältä edellytetään:

- esiintyminen omalla nimellä
- julkinen ilmoitus puoluejäsenyydestä ja ehdokkuudesta
- sitoutuminen toimitukselliseen linjaan

Ylläpitäjien kokoonpanossa pyritään siihen, etteivät kaikki ole samasta poliittisesta taustasta.

## Vaihe 2: vahvasti tunnistettu osallistuminen

Suunnitelma, jota ei toteuteta ensimmäisessä julkaisussa.

### Miksi

Nimetön osallistuminen mahdollistaa botit, valetilit ja järjestäytyneen vaikuttamisen. Vahva tunnistautuminen varmistaa, että jokainen osallistuja on yksi vastuullinen ihminen ja että osallistumiskielto pitää.

Tunnistautuminen ei estä oikeita ihmisiä toimimasta yhdessä, esimerkiksi puolueen aktiiveja. Varsinainen suoja on edelleen näyttövaatimus ja riippumaton tarkistus.

### Miten

1. Osallistuja tunnistautuu kerran pankkitunnuksilla tai mobiilivarmenteella rekisteröityessään. Sen jälkeen käytetään tavallista kirjautumista.
2. Tunnistuksen välittää Suomen luottamusverkoston välityspalvelu. Suomi.fi-tunnistus ei ole yksityisen hankkeen käytettävissä.
3. Välityspalvelu palauttaa nimen ja henkilötunnuksen. Henkilötunnuksesta lasketaan heti yksisuuntainen tiiviste ja itse tunnus hävitetään. Tiiviste riittää takaamaan säännön "yksi ihminen, yksi tili".
4. Osallistuja näkyy julkisesti pysyvällä nimimerkillä. Oikea nimi ei ole julkinen. Poikkeus: ylläpitäjät ja tarkistajat esiintyvät omalla nimellään.
5. Sivuston lomake vie muutoksen julkiseen repositorioon osallistujan nimimerkillä. GitHub-tunnusta ei tarvita.
6. Jos tunnistettu henkilö on sama kuin ehdokas, muutos saa merkinnän "ehdokkaan oma ilmoitus". Näyttövaatimus pätee silti.

### Ehdokkaan oma ilmoitus ja LinkedIn

Uusilla ehdokkailla ei ole virallista lähdettä koulutukselle ja työhistorialle. Vaiheessa 2 tunnistautunut ehdokas voi ilmoittaa ne itse.

- Ilmoitus tehdään samalla rakenteisella lomakkeella kuin muutkin tiedot: tutkinto, oppilaitos, vuosi, työpaikka, ajanjakso.
- Ehdokas voi liittää viitteeksi oman LinkedIn-profiilinsa linkin. Linkki näytetään kortissa.
- Tieto näytetään aina merkinnällä "ehdokkaan oma ilmoitus". Sitä ei esitetä tarkistettuna tietona.
- Randokone ei hae, kopioi eikä tallenna LinkedIn-profiilien sisältöä. LinkedIn-kirjautumista ei käytetä tunnistautumiseen, koska se ei varmenna henkilöllisyyttä.
- Itse ilmoitetun tutkinnon taso luokitellaan samalla taulukolla kuin edustajien tutkinnot, jotta koulutussuodatin kohtelee kaikkia samoin. Suodatin kertoo, kuinka moni tiedoista on itse ilmoitettuja.

### Kustannusarvio

Joulukuussa 2026 haettujen julkisten hintojen perusteella (Criipto, hinnat ilman arvonlisäveroa):

| Erä | Hinta |
| --- | --- |
| Käyttöönotto | 160 € kerran |
| Alusta, enintään 1 000 kirjautumista kuukaudessa | 65 € kuukaudessa |
| Tunnistustapahtuma | 0,06 € kappale |

Kolmen kuukauden jakso tuhannella tunnistetulla osallistujalla: noin 415 €. Muiden välittäjien hintoja ei ole verrattu.

### Edellytykset

- oikeushenkilö sopimuskumppaniksi (yhdistys tai yritys)
- tietosuojaseloste ja käsittelyn peruste tunnistetiedoille
- pieni taustapalvelu lomaketta ja kirjautumista varten

## Koodin kehittäminen

- Koodimuutokset tehdään tavallisina GitHub-muutosehdotuksina. Tunnistautumista ei vaadita, koska koodi ei voi muuttaa yksittäistä ehdokasta koskevaa tietoa ilman, että muutos näkyy tarkistuksessa.
- Laskentasääntöä muuttava koodimuutos (esimerkiksi ryhmälinjan määritelmä) vaatii myös dokumentaation päivityksen ja kirjauksen päätöslokiin.
- Jokaisella tuontiskriptillä ja laskentasäännöllä on testit.
