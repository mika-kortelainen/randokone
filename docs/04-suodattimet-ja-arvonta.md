# 4. Suodattimet, arvonta ja käyttöliittymä

## Käyttäjän polku

1. Valitse vaalipiiri. Tämä on ainoa pakollinen vaihe, koska äänestää voi vain oman vaalipiirin ehdokasta.
2. Näet kaikki vaalipiirin ehdokkaat ja heidän lukumääränsä.
3. Rajaat suodattimilla. Jäljellä olevien määrä päivittyy heti.
4. Avaat ehdokkaan kortin ja näet tiedot lähteineen.
5. Painat Arvo. Randokone arpoo yhden jäljellä olevista.

Vaiheen 3 voi ohittaa. Silloin Randokone toimii alkuperäisen vitsin mukaan ja arpoo koko vaalipiiristä.

## Suodattimet

| Suodatin | Valinnat | Kattavuus |
| --- | --- | --- |
| Puolue | sisällytä tai sulje pois, monivalinta | kaikki |
| Puoluetta vaihtanut | kyllä, ei | kaikki, aineiston kattamalta ajalta |
| Ikä | liukusäädin, alaraja ja yläraja | kaikki |
| Kokemus eduskuntavaaleista | ensikertalainen, aiemmin ehdolla, aiemmin valittu, istuva kansanedustaja | kaikki |
| Muut luottamustehtävät | kunnanvaltuutettu, aluevaltuutettu, europarlamentaarikko, ei mitään | kaikki, vaalitulosten perusteella |
| Kotikunta | monivalinta vaalipiirin kunnista | kaikki |
| Koulutus | tutkinnon taso Tilastokeskuksen koulutusasteluokituksen mukaan (P29, P32). Epävarma taso näytetään muodossa "vähintään" (P45). | vain edustajat ensimmäisessä julkaisussa |
| Ryhmälinjasta poikkeaminen | ei koskaan, joskus, usein, rajat näkyvissä | vain edustajat |

Ammattinimike näytetään kortissa, mutta sillä ei suodateta. Nimike on ehdokkaan itse valitsema vapaa teksti, joten suodatus sillä antaisi harhaanjohtavan täsmällisen kuvan.

## Tuntematon tieto

Tämä on palvelun tärkein yksittäinen sääntö.

- Jos tietoa ei ole, kortissa lukee "ei tietoa" ja syy, esimerkiksi "virallista lähdettä ei ole".
- Suodatin, joka koskee vain osaa ehdokkaista, kertoo sen itse: "Tämä tieto on vain 37 ehdokkaasta 412:sta."
- Oletuksena ehdokas, jolta tieto puuttuu, pysyy mukana. Käyttäjä voi erikseen valita "näytä vain ne, joista tieto on".
- Tiedon puuttuminen ei koskaan näy punaisena, varoituksena tai miinuksena.

Perustelu: istuvista edustajista tiedetään paljon ja uusista vähän. Ilman tätä sääntöä palvelu suosisi tai rankaisisi jompaakumpaa ryhmää rakenteensa vuoksi.

## Tuloslista

- Järjestys on satunnainen ja arvotaan uudelleen jokaisella käyntikerralla. Aakkos- tai numerojärjestys antaisi pysyvän edun listan alkupäälle.
- Käyttäjä voi halutessaan järjestää listan itse ehdokasnumeron tai nimen mukaan.
- Listassa ei ole pisteitä, tähtiä, värikoodeja eikä "sopivuusprosenttia".
- Ennen 18.3.2027 ehdokasnumeroita ei ole. Lista näyttää silloin istuvat edustajat ja merkinnän, että ehdokaslistat vahvistetaan 18.3.

## Ehdokaskortti

Kortissa on:

1. nimi, puolue, ehdokasnumero, vaalipiiri
2. tiedot ryhmiteltyinä: perustiedot, vaalihistoria, luottamustehtävät, koulutus ja työ, toiminta eduskunnassa
3. jokaisen tiedon vieressä lähde: nimi, linkki ja hakupäivä
4. alkuperän merkintä: tuotu, kuratoitu tai ehdokkaan oma ilmoitus
5. linkki tiedon muutoshistoriaan
6. painike "Ilmoita virheestä"

Toiminta eduskunnassa näyttää äänestysten määrän, jakauman (Jaa, Ei, Tyhjää, Poissa), ryhmälinjasta poikkeamisten määrän ja luettelon poikkeamista. Syvempää seurantaa varten kortti voi linkittää eduskunnan omalle edustajasivulle.

## Arvonta

- Arvonta on tasajakautunut: jokaisella jäljellä olevalla ehdokkaalla on sama todennäköisyys.
- Satunnaisluku tuotetaan selaimen kryptografisella satunnaislukugeneraattorilla (`crypto.getRandomValues`), ei `Math.random`-funktiolla.
- Arvonta tapahtuu kokonaan selaimessa. Tulosta tai suodatinvalintoja ei lähetetä palvelimelle.
- Tulos näyttää ehdokasnumeron suurena, nimen ja linkin korttiin, sekä tiedon "arvottu N ehdokkaan joukosta".
- Jos jäljellä on nolla ehdokasta, Arvo-painike kertoo sen eikä arvo mitään.
- Tuloksen yhteydessä on aina teksti, joka muistuttaa, että arvonta on satiiria eikä äänestysohje.

## Jakaminen

Suodatinvalinnat tallentuvat sivun osoitteeseen, jotta rajauksen voi jakaa linkkinä. Arvonnan tulosta ei tallenneta osoitteeseen, jotta linkistä ei tule "Randokone suosittelee" -mainosta.

## Käyttöliittymän periaatteet

- Suunnitellaan ensin puhelimelle.
- Kaikki toimintopainikkeet (suodattimet, Arvo, tyhjennä) ovat näytön oikeassa alakulmassa peukalon ulottuvilla. Yläreunassa ei ole toimintoja.
- Asetuksista painikkeet voi peilata vasempaan alakulmaan vasenkätistä käyttöä varten.
- Suodattimet avautuvat alhaalta nousevaan paneeliin. Jäljellä olevien määrä näkyy koko ajan.
- Saavutettavuus: tavoitteena WCAG 2.1 AA. Toimii näppäimistöllä ja ruudunlukijalla. Mitään tietoa ei välitetä pelkällä värillä.
- Ei evästeitä, seurantaa tai kolmannen osapuolen skriptejä.
- Tekstit ovat erillisessä kielitiedostossa, jotta ruotsin ja englannin voi lisätä.

## Sävy

Asiasisältö on kuivan täsmällistä. Satiiri näkyy vain kehyksessä: nimessä, arvonnassa ja muutamassa tekstissä. Yksittäisestä ehdokkaasta tai puolueesta ei vitsailla koskaan.

## Äänestysehdot ja lakien näkymä

Lisätty 29.12.2026 (päätösloki P55–P60).

Lait, joista eduskunta on äänestänyt lopullisesti, ovat omassa näkymässään:

- `/lait/`: luettelo, haku sanalla ja aiheella (mietinnön antanut valiokunta), valinta "vain äänestykset, joissa jokin ryhmä ei ollut yhtenäinen".
- `/laki/<tunnus>/`: lain sivu. Selkokuvaus ja sen tila, virallinen nimi, eduskunnan päätös, linkit esitykseen ja äänestykseen, tulos, jakauma eduskuntaryhmittäin ja nimet kannoittain. Oman ryhmän enemmistöstä poikenneet on merkitty.

Lain sivulta siirrytään vaalipiirin luetteloon äänestysehdolla:

| Tapa | Mukaan jäävät | Henkilö ilman ääntä tästä laista |
| --- | --- | --- |
| Näytä vain | ne, joiden kanta on valittujen joukossa | putoaa pois |
| Piilota | kaikki paitsi ne, joiden kanta on valittujen joukossa | pysyy mukana |

Kannat ovat Puolesta, Vastaan, Tyhjää ja Poissa. Ne valitaan erikseen, eikä Poissa kuulu kumpaankaan äänestyskantaan. Useampi ehto yhdistetään ja-ehdolla. Äänestysehto ei noudata sääntöä P16 (puuttuva tieto pitää mukana), koska "näytä vain" on nimenomaan rajaus äänestäneisiin. Valinta "vain ne, joista tieto on" ei vaikuta äänestysehtoihin.

Voimassa olevat ehdot näkyvät vaalipiirisivulla luettelon yläpuolella lauseina, esimerkiksi "Äänesti vastaan: (lain kuvaus)", ja jokaisen voi poistaa.
