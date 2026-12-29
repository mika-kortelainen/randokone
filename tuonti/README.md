# Tuonti

Jokainen lähde saa oman moduulinsa. Säännöt ovat dokumentissa `docs/03-tietolahteet.md`.

Suunnitellut moduulit:

| Moduuli | Lähde | Tila |
| --- | --- | --- |
| `eduskunta_edustajat.py` | api.eduskunta.fi, kansanedustajat | tekemättä |
| `eduskunta_aanestykset.py` | api.eduskunta.fi, äänestykset vientityönä | tekemättä |
| `ehdokasrekisteri.py` | tulospalvelu.vaalit.fi, ehdokas-CSV | tekemättä |
| `vaalitulokset.py` | tulospalvelu.vaalit.fi, tulos-CSV aiemmista vaaleista | tekemättä |

Eduskunnan tuonnit rakennetaan projektin lapanti/eduskuntapaatokset (AGPL-3.0) latausosan pohjalta tai mallin mukaan (päätösloki P30). Lainattu koodi säilyttää alkuperäiset tekijänoikeus- ja lisenssimerkintänsä.

Jokainen moduuli:

1. tallentaa lähteen aineiston sellaisenaan hakemistoon `data/raaka/`
2. kirjoittaa väitteet alkuperällä `tuotu`, lähteen osoitteella ja hakupäivällä
3. ei koske `kuratoitu`- eikä `itse-ilmoitettu`-väitteisiin
4. noudattaa lähteen pyyntörajoja
5. on testattu tallennetulla esimerkkiaineistolla ilman verkkoyhteyttä
