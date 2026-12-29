# Lakien selkokuvaukset

Henkilön sivu ja äänestysrajaus näyttävät lait, joista eduskunta on äänestänyt lopullisesti. Lain virallinen nimi on usein vaikea lukea ("laiksi jätelain muuttamisesta"). Siksi jokaiselle laille kirjoitetaan yksi virke, joka kertoo, mitä laki muuttaa (päätösloki P56).

Kuvaukset ovat tiedostossa `data/kuvaukset/lait.yaml`. Tämä on sivuston ainoa toimituksellinen aineisto, joten sen säännöt ovat tiukat.

## Mitä kuvaus on

- Yksi virke, enintään 200 merkkiä, päättyy pisteeseen.
- Alkaa verbillä: "Korottaa", "Lakkauttaa", "Rajaa", "Sallii", "Säätää".
- Kertoo, mikä on toisin lain jälkeen: kuka saa, maksaa tai menettää mitä, mikä sallitaan tai kielletään, mikä virasto perustetaan tai lakkautetaan. Luvut mukaan, kun ne ovat asian ydin ("24 prosentista 25,5 prosenttiin").
- Jos esityksessä on monta muutosta, kuvaus nimeää niistä kaksi tai kolme suurinta eikä yleisotsikkoa niiden päälle.
- Kertoo muutoksen suunnan ja määrän, ei sen aihetta. "Muutokset koskevat työssäoloehtoa ja lapsikorotuksia" kertoo vain, mistä puhutaan. "Pidentää työssäoloehdon kuudesta 12 kuukauteen ja poistaa lapsikorotukset" kertoo, mitä tapahtuu. Koe: jos virkkeestä ei voi päätellä, kenen asema paranee tai heikkenee tai mikä on sallittua tai kiellettyä, se on aihe eikä muutos.
- Sanat "täsmentää", "selkeyttää", "tarkentaa", "uudistaa", "muuttaa" ja "säätää jostakin" käyvät vain, kun samassa virkkeessä sanotaan miten.
- Perustuu hallituksen esityksen jaksoon "Esityksen pääasiallinen sisältö". Lähteenä on linkki esitykseen.
- Kuvaa esitystä sellaisena kuin se annettiin. Jos eduskunta muutti lakia olennaisesti, kuvaus korjataan mietinnön perusteella ja lähteeksi vaihdetaan mietintö.

Esimerkki:

| Ei näin | Vaan näin |
| --- | --- |
| Kumoaa kuntouttavasta työtoiminnasta annetun lain ja muuttaa sosiaalihuoltolakia sen johdosta. | Lakkauttaa kuntouttavan työtoiminnan erillisenä palveluna, yhdistää työkykyä ja osallisuutta tukevat sosiaalipalvelut ja korottaa pitkäaikaishoivan ja kotihoidon asiakasmaksuja. |
| Uudistaa toimeentulotuen; tavoitteena on vähentää pitkäaikaista toimeentulotuen käyttöä ja korostaa tuen viimesijaisuutta. | Leikkaa toimeentulotuen perusosaa 2–3 prosenttia, poistaa 150 euron ansiotulovähennyksen ja sallii perusosan alentamisen 50 prosentilla, jos hakija ei ilmoittaudu kokoaikatyön hakijaksi. |

## Mitä kuvaus ei ole

- Ei arvottavia sanoja: ei "parantaa", "heikentää", "leikkaa rajusti", "järkevöittää". "Tiukentaa", "keventää", "korottaa" ja "alentaa" käyvät, kun ne kuvaavat muutoksen suuntaa.
- Ei toteamusta siitä, että lakia muutetaan. "Muuttaa sosiaalihuoltolakia", "uudistaa toimeentulotuen" ja "kumoaa lain X ja muuttaa lakia Y sen johdosta" eivät kerro lukijalle mitään. Lain nimen saa mainita vain, jos lukija tuntee asian sillä nimellä.
- Ei tavoitteita eikä perusteluja. "Tavoitteena on vähentää pitkäaikaista toimeentulotuen käyttöä" on esityksen antajan väite, ei lain sisältö. Sana "tavoitteena" pysäyttää rakennuksen. Jos tiivistelmä kertoo vain tavoitteen, muutos haetaan esityksen perusteluista ja kuvaukselle lisätään `huomio`.
- Edellytys ei ole tavoite: "voidaan rajoittaa vakavan rikollisuuden torjumiseksi" kertoo, milloin laki sallii jotain, ja se kuuluu kuvaukseen.
- Ei vaikutusarvioita, ellei luku ole esityksen tiivistelmässä.
- Ei puolueita, ministereitä eikä hallituksen nimeä.
- Ei tietoa, jota lähteessä ei ole.

## Aiheet

Laeilla on kaksi ryhmittelyä (P73). Eduskunnan oma on valiokunta, joka antoi asiasta mietinnön. Sen rinnalla on Randokoneen selkokielinen aiheluokitus: 15 aihetta tiedostossa `data/kuvaukset/aiheet.yaml` (P74).

- Jokaisella lailla on yhdestä kolmeen aihetta, kentässä `aiheet`.
- Aihe valitaan sen mukaan, keitä tai mitä laki koskee, ei sen mukaan, mikä ministeriö sen valmisteli.
- Useampi aihe annetaan vain, kun lakia oikeasti etsittäisiin kummastakin: asumistuen muutos on sekä sosiaaliturvaa että asumista.
- Aiheen nimi ja selite eivät saa arvottaa.
- Uusi aihe tai aiheen nimen muutos on päätös, joka kirjataan päätöslokiin.

Kuvauksen hyväksyntä kattaa myös lain aiheet.

## Tilat

| Tila | Merkitys | Näkyy |
| --- | --- | --- |
| `luonnos` | Kirjoitettu, ei vielä tarkistettu. | Vain keskeneräisellä sivustolla, merkinnällä "tarkistamaton". |
| `hyvaksytty` | Ylläpitäjä on lukenut lähteen ja verrannut kuvausta siihen. | Aina. |

Hyväksytty kuvaus tarvitsee kentät `hyvaksyja` (GitHub-käyttäjätunnus) ja `hyvaksytty` (päivämäärä). Julkaistulla sivustolla laki ilman hyväksyttyä kuvausta näyttää virallisen nimensä (P58).

## Hyväksyminen

Tarkistus tehdään sivulla `/tarkistus/` aihe kerrallaan. Sivu näyttää jokaisesta laista vierekkäin esityksen oman tiivistelmän (jakso "Esityksen pääasiallinen sisältö" sanasta sanaan), virallisen nimen, kuvauksen ja aiheet.

1. Lue tiivistelmä ja vertaa kuvausta siihen. Avaa lähde, jos kortissa on huomio tai tiivistelmä puuttuu.
2. Korjaa kuvausta tai aiheita suoraan kortissa, jos kuvaus väittää jotain, mitä lähteessä ei ole, jättää olennaisen pois tai arvottaa.
3. Paina **Hyväksy**. Jos kuvaus pitää kirjoittaa uudelleen, kirjoita huomautus ja paina **Palauta**.
4. Päätökset tallentuvat vain omaan selaimeesi. Vie ne sivun `/tarkistus/` kohdasta "Vie päätökset" tiedostona.
5. Päätökset viedään aineistoon komennolla `python -m tyokalut.hyvaksy randokone-tarkistus.json --hyvaksyja <GitHub-tunnus>` ja muutos tehdään pull requestina.

Työkalu merkitsee hyväksytyt tilaan `hyvaksytty`, lisää kentät `hyvaksyja` ja `hyvaksytty` ja tulostaa palautetut huomautuksineen. Se ohittaa päätöksen, jos kuvaus tai aiheet ovat muuttuneet sen jälkeen, kun tarkistaja näki ne, eikä kirjoita mitään, jos tulos ei läpäise rakennuksen tarkistusta.

Kenttä `huomio` varoittaa tarkistajaa heikosta lähteestä: asiakirjassa ei ole tiivistelmäjaksoa tai kuvauksessa voi olla tietoa sen ulkopuolelta. Huomio poistuu hyväksynnässä, eikä hyväksytyllä kuvauksella saa olla sitä.

Tiivistelmät haetaan komennolla `python -m tuonti.eduskunta_tiivistelmat` tiedostoon `data/tuotu/tiivistelmat.json`.

Kuvauksen kirjoittaja ei hyväksy omaa kuvaustaan, kun ylläpitäjiä on enemmän kuin yksi.

## Korjaukset

Virheestä ilmoitetaan samalla lomakkeella kuin muistakin tiedoista. Korjaus vaatii lähteen. Hyväksytyn kuvauksen muuttaminen palauttaa sen tilaan `luonnos`, kunnes muutos on tarkistettu.

## Tarkistus rakennuksessa

`python -m rakennus.rakenna` pysähtyy, jos kuvaukselta puuttuu lähde, se on liian pitkä, siinä on sana "tavoitteena", ei pääty pisteeseen, viittaa tuntemattomaan asiaan tai on tiedostossa kahdesti, tai jos hyväksytyltä kuvaukselta puuttuu hyväksyjä tai päivämäärä.
