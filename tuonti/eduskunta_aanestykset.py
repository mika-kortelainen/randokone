"""Täysistuntoäänestysten tuonti eduskunnan rajapinnasta.

Yksi vientityö istuntovuotta kohden (luokka ``aanestys``, ``istuntovpvuosi`` täsmällisenä).
Jokainen tulos tarkistetaan laskentakyselyä vastaan.

Rajapinnan äänestystietue on suuri (noin 75 kt), koska jokainen edustajarivi toistaa
nimet ja ryhmät kolmella kielellä. Repositorioon tallennetaan tiivis muoto:

    data/tuotu/aanestykset/<vuosi>.ndjson.gz   yksi äänestys rivillä
    data/tuotu/aanestykset/<vuosi>.json        tuonnin tiedot ja tarkistukset

Tiiviissä muodossa on kaikki, mitä ryhmälinjalaskenta ja ehdokaskortti tarvitsevat.
Alkuperäinen tietue on aina haettavissa uudelleen osoitteesta, joka on rivin kentässä
``lahde``. Raakavientiä ei tallenneta repositorioon sen koon vuoksi. Tuonnin tiedoissa
on raakaviennin SHA-256-tiiviste.

Äänestyskäyttäytyminen tallennetaan sellaisena kuin lähde sen antaa. Mitään ei päätellä:
Poissa on poissa ja Tyhjää on tyhjää.

Käyttö:

    python -m tuonti.eduskunta_aanestykset 2023 2024 2025 2026
"""

from __future__ import annotations

import gzip
import hashlib
import json
import logging
import sys
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path

from laskenta.ryhmalinja import Aanestys, Aani
from tuonti.eduskunta_api import PERUSOSOITE, EduskuntaApi, VientiVirhe, tasmalleen

log = logging.getLogger(__name__)

JUURI = Path(__file__).resolve().parent.parent
HAKEMISTO = JUURI / "data" / "tuotu" / "aanestykset"
JARJESTYS = [{"property": "aanestysalkuaika", "ascending": True}]
ENSIMMAINEN_VUOSI = 2008  # rajapinnassa ei ole äänestyksiä tätä aiemmilta vuosilta (29.12.2026)

# Kuluvan vaalikauden laskenta alkaa päivästä, jolloin nykyisten edustajien
# edustajantoimi alkoi (päätösloki P34).
VAALIKAUDEN_VUODET = [2023, 2024, 2025, 2026, 2027]
VAALIKAUDEN_ALKU = "2023-04-05"

AANET = {"Jaa": "jaa", "Ei": "ei", "Tyhjää": "tyhjaa", "Poissa": "poissa"}


def fi(arvo) -> str | None:
    """Kielikentän suomenkielinen arvo, tai arvo itse, jos se ei ole kielikenttä."""
    if isinstance(arvo, dict):
        arvo = arvo.get("fi")
    if isinstance(arvo, str):
        arvo = arvo.strip()
    return arvo or None


def lahdeosoite(tunnus: str) -> str:
    return f"{PERUSOSOITE}/taysistunnot/aanestykset/{tunnus}"


def tiivista(a: dict) -> dict:
    """Muuntaa rajapinnan äänestystietueen tiiviiseen muotoon."""
    tunnus = a["id"]
    kohta = a.get("kohta") or {}
    asiakirjat = kohta.get("asiakirjat") or {}
    tulos = a.get("aanestystulos") or {}
    aanet = []
    for rivi in a.get("aanestystapahtumat") or []:
        kayttaytyminen = fi(rivi.get("kayttaytyminen"))
        if kayttaytyminen not in AANET:
            raise ValueError(f"{tunnus}: tuntematon äänestyskäyttäytyminen {kayttaytyminen!r}")
        aanet.append([str(rivi["henkilonumero"]), fi(rivi.get("edkryhmalyhenne")),
                      AANET[kayttaytyminen]])
    return {
        "tunnus": tunnus,
        "pvm": (a.get("istuntopvm") or "")[:10] or None,
        "otsikko": fi(a.get("aanestysotsikko")),
        "kasittely": fi(kohta.get("kasittelyotsikkonimi")),
        "asia": fi(asiakirjat.get("paaasiakirjaEduskuntatunnus")),
        "asian_otsikko": fi(kohta.get("otsikko")),
        "mitatoity": bool(a.get("aanestysmitatoity")),
        "tulos": {avain: tulos.get(avain) for avain in ("jaa", "ei", "tyhjia", "poissa")},
        "aanet": aanet,
        "lahde": lahdeosoite(tunnus),
    }


def tarkista(tiivis: dict) -> list[str]:
    """Vertaa edustajarivien summia lähteen ilmoittamaan tulokseen."""
    laskettu = {"jaa": 0, "ei": 0, "tyhjaa": 0, "poissa": 0}
    for _, _, aani in tiivis["aanet"]:
        laskettu[aani] += 1
    ilmoitettu = tiivis["tulos"]
    parit = (("jaa", "jaa"), ("ei", "ei"), ("tyhjaa", "tyhjia"), ("poissa", "poissa"))
    return [
        f"{tiivis['tunnus']}: {oma} rivejä {laskettu[oma]}, lähteen tulos {ilmoitettu[lahde]}"
        for oma, lahde in parit
        if ilmoitettu.get(lahde) is not None and laskettu[oma] != ilmoitettu[lahde]
    ]


def tuo_vuosi(api: EduskuntaApi, vuosi: int, hakemisto: Path = HAKEMISTO) -> dict:
    """Tuo yhden istuntovuoden äänestykset. Palauttaa tuonnin tiedot."""
    vienti = api.vie("aanestys", tasmalleen("istuntovpvuosi", str(vuosi)), jarjestys=JARJESTYS)
    if not vienti.taydellinen:
        raise VientiVirhe(
            f"vuosi {vuosi}: rivejä {len(vienti.rivit)}, odotettu {vienti.odotettu}, "
            f"kaksoiskappaleita {vienti.kaksoiskappaleita}"
        )
    tiiviit = [tiivista(rivi["aanestys"]) for rivi in vienti.rivit.values()]
    tiiviit.sort(key=lambda t: tuple(int(osa) for osa in t["tunnus"].split("-")))
    huomiot = [huomio for tiivis in tiiviit for huomio in tarkista(tiivis)]

    hakemisto.mkdir(parents=True, exist_ok=True)
    sisalto = "".join(
        json.dumps(t, ensure_ascii=False, separators=(",", ":")) + "\n" for t in tiiviit
    ).encode()
    # mtime=0 pitää pakatun tiedoston tavut samoina, kun sisältö ei muutu.
    (hakemisto / f"{vuosi}.ndjson.gz").write_bytes(gzip.compress(sisalto, mtime=0))
    tiedot = {
        "vuosi": vuosi,
        "lahde": f"{PERUSOSOITE}/search/dataset",
        "hakuehto": vienti.ehto,
        "haettu": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "aanestyksia": len(tiiviit),
        "odotettu": vienti.odotettu,
        "ryhma_puuttuu_riveja": sum(1 for t in tiiviit for a in t["aanet"] if a[1] is None),
        "mitatoityja": sum(1 for t in tiiviit if t["mitatoity"]),
        "raakaviennin_sha256": hashlib.sha256(vienti.raaka).hexdigest(),
        "huomiot": huomiot,
    }
    (hakemisto / f"{vuosi}.json").write_text(
        json.dumps(tiedot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    log.info("vuosi %d: %d äänestystä, %d huomiota", vuosi, len(tiiviit), len(huomiot))
    return tiedot


def lue_tiiviit(vuosi: int, hakemisto: Path = HAKEMISTO) -> Iterator[dict]:
    with gzip.open(hakemisto / f"{vuosi}.ndjson.gz", "rt", encoding="utf-8") as tiedosto:
        for rivi in tiedosto:
            if rivi.strip():
                yield json.loads(rivi)


def lue_aanestykset(
    vuodet: list[int],
    hakemisto: Path = HAKEMISTO,
    *,
    mitatoidyt: bool = False,
    alkaen: str | None = None,
) -> Iterator[Aanestys]:
    """Lukee tuodut äänestykset ryhmälinjalaskennan muotoon.

    Mitätöidyt jätetään pois. ``alkaen`` rajaa pois sitä aiemmat äänestykset (VVVV-KK-PP).
    Vuodet, joita ei ole tuotu, ohitetaan.
    """
    for vuosi in vuodet:
        if not (hakemisto / f"{vuosi}.ndjson.gz").exists():
            continue
        for t in lue_tiiviit(vuosi, hakemisto):
            if t["mitatoity"] and not mitatoidyt:
                continue
            if alkaen and (t["pvm"] or "") < alkaen:
                continue
            aanet = tuple(Aani(nro, ryhma, aani) for nro, ryhma, aani in t["aanet"])
            yield Aanestys(t["tunnus"], aanet)


def lue_vaalikausi(hakemisto: Path = HAKEMISTO) -> Iterator[Aanestys]:
    """Kuluvan vaalikauden äänestykset ryhmälinjalaskentaa varten."""
    return lue_aanestykset(VAALIKAUDEN_VUODET, hakemisto, alkaen=VAALIKAUDEN_ALKU)


def vaalikaudella_aanestaneet(hakemisto: Path = HAKEMISTO) -> list[str]:
    """Henkilönumerot, joilla on vähintään yksi äänestysrivi kuluvalla vaalikaudella."""
    numerot = {aani.henkilonro for aanestys in lue_vaalikausi(hakemisto) for aani in aanestys.aanet}
    return sorted(numerot, key=int)


def main(argumentit: list[str] | None = None) -> int:
    argumentit = sys.argv[1:] if argumentit is None else argumentit
    if not argumentit:
        print("Anna tuotavat istuntovuodet, esimerkiksi: 2023 2024 2025 2026")
        return 2
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    with EduskuntaApi() as api:
        for vuosi in (int(a) for a in argumentit):
            tiedot = tuo_vuosi(api, vuosi)
            huomioita = len(tiedot["huomiot"])
            print(f"{vuosi}: {tiedot['aanestyksia']} äänestystä, huomioita {huomioita}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
