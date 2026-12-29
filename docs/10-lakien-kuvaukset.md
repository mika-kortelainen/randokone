# Lakien selkokuvaukset

Henkilön sivu ja äänestysrajaus näyttävät lait, joista eduskunta on äänestänyt lopullisesti. Lain virallinen nimi on usein vaikea lukea ("laiksi jätelain muuttamisesta"). Siksi jokaiselle laille kirjoitetaan yksi virke, joka kertoo, mitä laki muuttaa (päätösloki P56).

Kuvaukset ovat tiedostossa `data/kuvaukset/lait.yaml`. Tämä on sivuston ainoa toimituksellinen aineisto, joten sen säännöt ovat tiukat.

## Mitä kuvaus on

- Yksi virke, enintään 200 merkkiä, päättyy pisteeseen.
- Alkaa verbillä: "Korottaa", "Lakkauttaa", "Rajaa", "Sallii", "Säätää".
- Kertoo, mitä laki muuttaa. Luvut mukaan, kun ne ovat asian ydin ("24 prosentista 25,5 prosenttiin").
- Perustuu hallituksen esityksen jaksoon "Esityksen pääasiallinen sisältö". Lähteenä on linkki esitykseen.
- Kuvaa esitystä sellaisena kuin se annettiin. Jos eduskunta muutti lakia olennaisesti, kuvaus korjataan mietinnön perusteella ja lähteeksi vaihdetaan mietintö.

## Mitä kuvaus ei ole

- Ei arvottavia sanoja: ei "parantaa", "heikentää", "leikkaa rajusti", "järkevöittää". "Tiukentaa", "keventää", "korottaa" ja "alentaa" käyvät, kun ne kuvaavat muutoksen suuntaa.
- Ei tavoitteita eikä perusteluja. "Tavoitteena on lisätä työllisyyttä" on esityksen antajan väite, ei lain sisältö. Poikkeus: jos esityksen tiivistelmä ei kerro muuta, tavoitteen saa mainita muodossa "tavoitteena on".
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

1. Avaa kuvauksen `lahde` ja lue jakso "Esityksen pääasiallinen sisältö".
2. Vertaa kuvausta siihen. Korjaa, jos kuvaus väittää jotain, mitä lähteessä ei ole, jättää olennaisen pois tai arvottaa.
3. Vaihda `tila: hyvaksytty` ja lisää `hyvaksyja` ja `hyvaksytty`.
4. Tee muutos pull requestina. Samassa pull requestissa voi hyväksyä monta kuvausta.

Kuvauksen kirjoittaja ei hyväksy omaa kuvaustaan, kun ylläpitäjiä on enemmän kuin yksi.

## Korjaukset

Virheestä ilmoitetaan samalla lomakkeella kuin muistakin tiedoista. Korjaus vaatii lähteen. Hyväksytyn kuvauksen muuttaminen palauttaa sen tilaan `luonnos`, kunnes muutos on tarkistettu.

## Tarkistus rakennuksessa

`python -m rakennus.rakenna` pysähtyy, jos kuvaukselta puuttuu lähde, se on liian pitkä, ei pääty pisteeseen, viittaa tuntemattomaan asiaan tai on tiedostossa kahdesti, tai jos hyväksytyltä kuvaukselta puuttuu hyväksyjä tai päivämäärä.
