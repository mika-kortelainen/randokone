"""Asiakas eduskunnan avoimen datan rajapinnalle (api.eduskunta.fi).

Rajapinnan kuvaus: https://api.eduskunta.fi/openapi.json

Kaksi tapaa hakea:

- ``GET /api/v1/...`` yksittäisille kohteille, esimerkiksi yksi kansanedustaja tai äänestys.
- ``POST /api/v1/search/dataset`` suurille aineistoille. Vastaus on työn tunnus. Kun työ
  on valmis, sen tila sisältää osoitteen, josta tulos ladataan NDJSON-muodossa.

Jokainen vientityö tarkistetaan samaa hakuehtoa käyttävää laskentakyselyä
(``POST /search/count``) vastaan. Vajaa tai päällekkäisiä rivejä sisältävä tulos
raportoidaan, sitä ei hyväksytä hiljaa.

Rajapinnan ilmoittamat rajat ovat 180 GET- ja 90 POST-pyyntöä minuutissa. Tämä asiakas
tekee enintään kaksi pyyntöä sekunnissa ja POST-pyyntöjä enintään 0,7 sekunnin välein.

Lähestymistapa (vientityö, laskentatarkistus, täsmällinen ``stringValue``-suodatus)
noudattaa avoimen projektin lapanti/eduskuntapaatokset (AGPL-3.0-or-later) mallia.
"""

from __future__ import annotations

import json
import logging
import time
from dataclasses import dataclass, field
from urllib.parse import quote

import httpx

log = logging.getLogger(__name__)

# httpx kirjaa jokaisen pyynnön koko osoitteen INFO-tasolla. Vientityön tulos ladataan
# allekirjoitetusta osoitteesta, jota ei haluta lokiin, joten httpx:n lokitaso nostetaan.
logging.getLogger("httpx").setLevel(logging.WARNING)

PERUSOSOITE = "https://api.eduskunta.fi/api/v1"
KAYTTAJAAGENTTI = "randokone/0.1 (+https://github.com/mika-kortelainen/randokone)"
GET_VALI = 0.5
POST_VALI = 0.7
KYSELYVALI = 3.0
AIKAKATKAISU = 1800.0
UUSINTAVIIVEET = (2.0, 10.0, 30.0)


class VientiVirhe(RuntimeError):
    """Vientityö epäonnistui tai sen tulos ei vastaa laskentakyselyä."""


def tasmalleen(ominaisuus: str, arvo: str) -> dict:
    """Täsmällinen hakuehto avainsanakentälle. ``match`` olisi sumea haku."""
    return {"property": ominaisuus, "stringValue": arvo}


@dataclass
class Vienti:
    """Yhden vientityön tulos ja sille tehdyt tarkistukset."""

    luokka: str
    ehto: dict | None
    odotettu: int
    rivit: dict[str, dict] = field(default_factory=dict)
    raaka: bytes = b""
    kaksoiskappaleita: int = 0

    @property
    def taydellinen(self) -> bool:
        return len(self.rivit) == self.odotettu and self.kaksoiskappaleita == 0


def _ohimeneva(virhe: Exception) -> bool:
    if isinstance(virhe, httpx.TransportError):
        return True
    return isinstance(virhe, httpx.HTTPStatusError) and (
        virhe.response.status_code >= 500 or virhe.response.status_code == 429
    )


class EduskuntaApi:
    def __init__(
        self,
        *,
        perusosoite: str = PERUSOSOITE,
        get_vali: float = GET_VALI,
        post_vali: float = POST_VALI,
        kyselyvali: float = KYSELYVALI,
        uusintaviiveet: tuple[float, ...] = UUSINTAVIIVEET,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self.perusosoite = perusosoite.rstrip("/")
        self.get_vali = get_vali
        self.post_vali = post_vali
        self.kyselyvali = kyselyvali
        self.uusintaviiveet = uusintaviiveet
        self._viimeisin = 0.0
        self._viimeisin_post = 0.0
        self._asiakas = httpx.Client(
            headers={"User-Agent": KAYTTAJAAGENTTI, "Accept": "application/json"},
            timeout=300.0,
            transport=transport,
            follow_redirects=True,
        )

    def __enter__(self) -> EduskuntaApi:
        return self

    def __exit__(self, *virhe) -> None:
        self._asiakas.close()

    # -- pyynnöt ---------------------------------------------------------------------------

    def _odota(self, post: bool) -> None:
        nyt = time.monotonic()
        odotus = self.get_vali - (nyt - self._viimeisin)
        if post:
            odotus = max(odotus, self.post_vali - (nyt - self._viimeisin_post))
        if odotus > 0:
            time.sleep(odotus)
        self._viimeisin = time.monotonic()
        if post:
            self._viimeisin_post = self._viimeisin

    def _pyynto(
        self, metodi: str, osoite: str, *, runko: dict | None = None, lokiosoite: str | None = None
    ) -> httpx.Response:
        for yritys in range(len(self.uusintaviiveet) + 1):
            self._odota(metodi == "POST")
            log.info("%s %s", metodi, lokiosoite or osoite)
            try:
                vastaus = self._asiakas.request(metodi, osoite, json=runko)
                vastaus.raise_for_status()
                return vastaus
            except httpx.HTTPError as virhe:
                if not _ohimeneva(virhe) or yritys == len(self.uusintaviiveet):
                    raise
                viive = self.uusintaviiveet[yritys]
                log.warning("%s epäonnistui (%s), uusi yritys %.0f s kuluttua",
                            lokiosoite or osoite, type(virhe).__name__, viive)
                time.sleep(viive)
        raise AssertionError("ei saavutettavissa")

    # -- yksittäiset kohteet -----------------------------------------------------------------

    def osoite(self, polku: str) -> str:
        return f"{self.perusosoite}/{quote(polku.lstrip('/'), safe='/-')}"

    def hae_json(self, polku: str):
        """Hakee yhden kohteen. Palauttaa None, jos kohdetta ei ole (404)."""
        try:
            return self._pyynto("GET", self.osoite(polku)).json()
        except httpx.HTTPStatusError as virhe:
            if virhe.response.status_code == 404:
                return None
            raise

    def kansanedustaja(self, henkilonro: str) -> dict | None:
        return self.hae_json(f"kansanedustajat/{henkilonro}")

    def kansanedustajaluettelo(self) -> list[dict]:
        return self.hae_json("reference-data/kansanedustajat") or []

    def aanestys(self, tunnus: str) -> dict | None:
        """Yksi äänestys tunnuksella ``<vuosi>-<istunto>-<numero>``."""
        tiedot = self.hae_json(f"taysistunnot/aanestykset/{tunnus}")
        return tiedot if tiedot and tiedot.get("id") else None

    def valtiopaivaasia(self, eduskuntatunnus: str) -> dict | None:
        """Yksi asia tunnuksella, esimerkiksi ``HE 103/2024 vp``.

        Tunnuksen kauttaviiva on koodattava (%2F), muuten rajapinta vastaa 404.
        """
        osoite = f"{self.perusosoite}/valtiopaivaasiat/{quote(eduskuntatunnus, safe='')}"
        try:
            tiedot = self._pyynto("GET", osoite).json()
        except httpx.HTTPStatusError as virhe:
            if virhe.response.status_code == 404:
                return None
            raise
        return tiedot if tiedot and tiedot.get("eduskuntatunnus") else None

    # -- haku ja vienti ----------------------------------------------------------------------

    def laske(self, luokka: str, ehto: dict | None = None) -> int:
        runko: dict = {"category": luokka, "combinedSearch": False}
        if ehto:
            runko["expression"] = ehto
        vastaus = self._pyynto("POST", f"{self.perusosoite}/search/count", runko=runko)
        return int(vastaus.json()["count"])

    def vie(self, luokka: str, ehto: dict | None, *, jarjestys: list[dict]) -> Vienti:
        """Hakee kaikki hakuehtoa vastaavat rivit vientityönä ja tarkistaa määrän."""
        runko: dict = {"category": luokka, "combinedSearch": False, "sort": jarjestys}
        if ehto:
            runko["expression"] = ehto
        vienti = Vienti(luokka, ehto, self.laske(luokka, ehto))
        vienti.raaka = self._aja_tyo(runko)
        for rivi in vienti.raaka.splitlines():
            if not rivi.strip():
                continue
            tietue = json.loads(rivi)
            if tietue["id"] in vienti.rivit:
                vienti.kaksoiskappaleita += 1
            vienti.rivit[tietue["id"]] = tietue
        log.info("vienti %s %s: %d riviä, odotettu %d, kaksoiskappaleita %d", luokka,
                 json.dumps(ehto, ensure_ascii=False), len(vienti.rivit), vienti.odotettu,
                 vienti.kaksoiskappaleita)
        return vienti

    def _aja_tyo(self, runko: dict) -> bytes:
        vastaus = self._pyynto("POST", f"{self.perusosoite}/search/dataset", runko=runko)
        tyo = vastaus.json()["jobId"]
        alku = time.monotonic()
        while True:
            time.sleep(self.kyselyvali)
            tila = self._pyynto("GET", f"{self.perusosoite}/search/dataset/status/{tyo}").json()
            if tila["status"] == "COMPLETED":
                break
            if tila["status"] == "FAILED":
                raise VientiVirhe(f"vientityö {tyo} epäonnistui: {runko}")
            if time.monotonic() - alku > AIKAKATKAISU:
                raise VientiVirhe(f"vientityö {tyo} ei valmistunut {AIKAKATKAISU:.0f} sekunnissa")
        if not tila.get("resultUrl"):
            return b""  # tyhjällä tuloksella ei ole tiedostoa
        # Allekirjoitettua latausosoitetta ei kirjata lokiin.
        lokiosoite = f"<vientityön {tyo} tulos>"
        return self._pyynto("GET", tila["resultUrl"], lokiosoite=lokiosoite).content
