# Osallistuminen

Kiitos kiinnostuksesta. Randokone on avoin hanke, ja apu on tervetullutta.

Lue ensin:

- `docs/05-toimituksellinen-linja.md`: mitä julkaistaan ja mitä ei
- `docs/06-osallistuminen.md`: miten muutoksia ehdotetaan ja tarkistetaan
- `docs/PAATOKSET.md`: mitä on jo päätetty

## Virhe tiedoissa

Avaa ilmoitus pohjalla "Ilmoita virheestä tiedoissa". Lähde on pakollinen.

Tuotua tietoa ei korjata käsin. Jos virhe on tuonnissa, korjataan tuontiskripti. Jos virhe on lähteessä, siitä ilmoitetaan lähteen ylläpitäjälle.

## Koodi

```
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

ruff check .
pytest
python -m tyokalut.validoi
```

Kaikkien kolmen on mentävä läpi ennen muutosehdotusta.

- Jokaisella tuontiskriptillä ja laskentasäännöllä on testit.
- Laskentasääntöä muuttava muutos päivittää myös dokumentaation ja päätöslokin.
- Testiaineistossa käytetään vain keksittyjä henkilöitä.

## Sidonnaisuudet

Jos olet puolueen jäsen, ehdokas tai mukana kampanjassa, kerro se muutosehdotuksessa. Se ei estä osallistumista, mutta kuuluu avoimuuteen.

## Lisenssit

Lähettämällä muutoksen hyväksyt, että koodi julkaistaan AGPL-3.0-lisenssillä ja aineisto CC BY 4.0 -lisenssillä.
