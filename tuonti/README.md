# Tuonti

Jokainen lähde saa oman moduulinsa. Säännöt ovat dokumentissa `docs/03-tietolahteet.md`.

Suunnitellut moduulit:

| Moduuli | Lähde | Tila |
| --- | --- | --- |
| `eduskunta_api.py` | api.eduskunta.fi, yhteinen asiakas | valmis |
| `eduskunta_edustajat.py` | api.eduskunta.fi, kansanedustajat | valmis |
| `eduskunta_aanestykset.py` | api.eduskunta.fi, äänestykset vientityönä | valmis |
| `ehdokasrekisteri.py` | tulospalvelu.vaalit.fi, ehdokas-CSV | tekemättä |
| `vaalitulokset.py` | tulospalvelu.vaalit.fi, tulos-CSV aiemmista vaaleista | tekemättä |

Eduskunnan tuonnit rakennetaan projektin lapanti/eduskuntapaatokset (AGPL-3.0) latausosan pohjalta tai mallin mukaan (päätösloki P30). Lainattu koodi säilyttää alkuperäiset tekijänoikeus- ja lisenssimerkintänsä.

Käyttö:

```
python -m tuonti.eduskunta_edustajat              # nykyiset edustajat
python -m tuonti.eduskunta_aanestykset 2023 2024 2025 2026
```

Jokainen moduuli:

1. tallentaa lähteen aineiston sellaisenaan hakemistoon `data/raaka/`, tai jos aineisto on liian suuri, tiiviin muodon ja raaka-aineiston tarkistussumman (katso `eduskunta_aanestykset.py`)
2. kirjoittaa väitteet alkuperällä `tuotu`, lähteen osoitteella ja hakupäivällä
3. ei koske `kuratoitu`- eikä `itse-ilmoitettu`-väitteisiin
4. noudattaa lähteen pyyntörajoja
5. on testattu tallennetulla esimerkkiaineistolla ilman verkkoyhteyttä
