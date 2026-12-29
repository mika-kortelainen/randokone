"""Lopulliset äänestykset laeista rakennettuun aineistoon (päätösloki P54–P57).

Yhdistää kolme lähdettä:

- äänestykset (``data/tuotu/aanestykset``), joista valitaan lopulliset säännöllä
  ``laskenta.lopulliset``
- asioiden tiedot (``data/tuotu/asiat.json``): nimeke, valiokunta, asiasanat, lopputulos
- selkokuvaukset (``data/kuvaukset/lait.yaml``): yksi virke siitä, mitä laki muuttaa
"""

from __future__ import annotations

import json
from collections import Counter
from datetime import date
from pathlib import Path

from laskenta.lopulliset import kanta, lopullinen
from laskenta.ryhmalinja import Aanestys, Aani, ryhmien_enemmistot
from tyokalut.validoi import lataa_yaml

JUURI = Path(__file__).resolve().parent.parent
ASIAT = JUURI / "data" / "tuotu" / "asiat.json"
KUVAUKSET = JUURI / "data" / "kuvaukset" / "lait.yaml"
AIHEET = JUURI / "data" / "kuvaukset" / "aiheet.yaml"
TIIVISTELMAT = JUURI / "data" / "tuotu" / "tiivistelmat.json"
AIHEITA_ENINTAAN = 3

TILAT = ("luonnos", "hyvaksytty")
KUVAUKSEN_ENIMMAISPITUUS = 200
AANET = ("jaa", "ei", "tyhjaa", "poissa")


def lataa_asiat(polku: Path = ASIAT) -> dict[str, dict]:
    return json.loads(polku.read_text(encoding="utf-8")) if polku.exists() else {}


def lataa_aiheet(polku: Path = AIHEET) -> list[dict]:
    """Aiheluokitus järjestyksessä. Virheellinen tiedosto pysäyttää rakennuksen."""
    if not polku.exists():
        return []
    aiheet = lataa_yaml(polku) or []
    tunnukset = [a.get("tunnus") for a in aiheet if isinstance(a, dict)]
    if len(tunnukset) != len(aiheet) or len(set(tunnukset)) != len(tunnukset):
        raise ValueError(f"Virhe tiedostossa {polku.name}: aiheen tunnus puuttuu tai toistuu")
    for aihe in aiheet:
        if not aihe.get("nimi") or not aihe.get("selite"):
            raise ValueError(
                f"Virhe tiedostossa {polku.name}: {aihe.get('tunnus')}: nimi tai selite"
            )
    return aiheet


def tarkista_kuvaukset(
    rivit: list, asiat: dict[str, dict], aiheet: set[str] | None = None
) -> list[str]:
    """Palauttaa virheet. Tyhjä lista tarkoittaa, että tiedosto on kunnossa."""
    virheet: list[str] = []
    nahty: set[str] = set()
    for i, rivi in enumerate(rivit or [], start=1):
        paikka = f"kuvaus {i}"
        if not isinstance(rivi, dict):
            virheet.append(f"{paikka}: ei ole tietue")
            continue
        asia = rivi.get("asia")
        paikka = f"{paikka} ({asia})"
        if asia in nahty:
            virheet.append(f"{paikka}: asia on tiedostossa kahdesti")
        nahty.add(asia)
        if asiat and asia not in asiat:
            virheet.append(f"{paikka}: asiaa ei ole tiedostossa asiat.json")
        kuvaus = rivi.get("kuvaus")
        if not isinstance(kuvaus, str) or not kuvaus.strip():
            virheet.append(f"{paikka}: kuvaus puuttuu")
        else:
            if len(kuvaus) > KUVAUKSEN_ENIMMAISPITUUS:
                virheet.append(f"{paikka}: kuvaus on yli {KUVAUKSEN_ENIMMAISPITUUS} merkkiä")
            if not kuvaus.rstrip().endswith("."):
                virheet.append(f"{paikka}: kuvaus ei pääty pisteeseen")
            if "tavoitteena" in kuvaus.lower():
                virheet.append(f"{paikka}: kuvaus kertoo tavoitteen, ei muutosta")
            if "\n" in kuvaus or "—" in kuvaus:
                virheet.append(f"{paikka}: kuvauksessa on rivinvaihto tai ajatusviiva")
        if rivi.get("tila") not in TILAT:
            virheet.append(f"{paikka}: tila ei ole {' tai '.join(TILAT)}")
        if not str(rivi.get("lahde") or "").startswith("https://"):
            virheet.append(f"{paikka}: lähde puuttuu tai ei ole https-osoite")
        omat = rivi.get("aiheet")
        if aiheet is not None:
            if not isinstance(omat, list) or not 1 <= len(omat) <= AIHEITA_ENINTAAN:
                virheet.append(f"{paikka}: aiheita on oltava 1 - {AIHEITA_ENINTAAN}")
            elif len(set(omat)) != len(omat) or not set(omat) <= aiheet:
                virheet.append(f"{paikka}: tuntematon tai toistuva aihe")
        huomio = rivi.get("huomio")
        if huomio is not None and (not isinstance(huomio, str) or not huomio.strip()):
            virheet.append(f"{paikka}: huomio on tyhjä")
        if rivi.get("tila") == "hyvaksytty":
            if huomio:
                virheet.append(f"{paikka}: hyväksytyllä kuvauksella on huomio")
            if not rivi.get("hyvaksyja"):
                virheet.append(f"{paikka}: hyväksytyltä kuvaukselta puuttuu hyvaksyja")
            try:
                date.fromisoformat(str(rivi.get("hyvaksytty")))
            except ValueError:
                virheet.append(f"{paikka}: hyväksytyltä kuvaukselta puuttuu päivämäärä")
    return virheet


def lataa_kuvaukset(
    polku: Path = KUVAUKSET,
    asiat: dict[str, dict] | None = None,
    aiheet: list[dict] | None = None,
) -> dict:
    """Lukee ja tarkistaa kuvaukset. Virheellinen tiedosto pysäyttää rakennuksen."""
    if not polku.exists():
        return {}
    rivit = lataa_yaml(polku) or []
    tunnetut = {a["tunnus"] for a in aiheet} if aiheet else None
    virheet = tarkista_kuvaukset(rivit, asiat or {}, tunnetut)
    if virheet:
        raise ValueError("Virheitä tiedostossa " + polku.name + ":\n  " + "\n  ".join(virheet))
    return {rivi["asia"]: rivi for rivi in rivit}


def _osan_nimeke(asia: dict | None, osa: str | None) -> str | None:
    """Lakiehdotuksen nimi, kun äänestys koski yhtä numeroitua lakiehdotusta."""
    if not asia or not osa or not osa.isdigit():
        return None
    for ehdotus in asia.get("ehdotukset") or []:
        if ehdotus.get("numero") == int(osa):
            return (ehdotus.get("nimeke") or "").strip() or None
    return None


def _ryhmien_jakaumat(aanet: list) -> dict[str, dict[str, int]]:
    jakaumat: dict[str, Counter] = {}
    for _, ryhma, aani in aanet:
        if ryhma:
            jakaumat.setdefault(ryhma, Counter())[aani] += 1
    return {
        ryhma: {aani: laskuri.get(aani, 0) for aani in AANET}
        for ryhma, laskuri in sorted(jakaumat.items())
    }


def _yhtenaiset(jakaumat: dict[str, dict[str, int]]) -> bool:
    """Tosi, jos yhdessäkään ryhmässä ei äänestetty sekä Jaa että Ei."""
    return all(not (j["jaa"] and j["ei"]) for j in jakaumat.values())


def lopulliset_aanestykset(
    tiiviit: list[dict], asiat: dict[str, dict], kuvaukset: dict[str, dict]
) -> tuple[list[dict], dict[str, list[dict]]]:
    """Palauttaa (äänestysten luettelo uusin ensin, edustajan omat äänet henkilönumeroittain)."""
    luettelo: list[dict] = []
    omat: dict[str, list[dict]] = {}
    for tiivis in tiiviit:
        tieto = lopullinen(tiivis["asia"], tiivis["kasittely"], tiivis["otsikko"])
        if not tieto:
            continue
        asia = asiat.get(tiivis["asia"])
        kuvaus = kuvaukset.get(tiivis["asia"])
        jakaumat = _ryhmien_jakaumat(tiivis["aanet"])
        luettelo.append(
            {
                "tunnus": tiivis["tunnus"],
                "pvm": tiivis["pvm"],
                "asia": tiivis["asia"],
                "nimeke": (asia or {}).get("nimeke") or tiivis["asian_otsikko"],
                "osa": tieto.osa,
                "osan_nimeke": _osan_nimeke(asia, tieto.osa),
                "jaa": tieto.jaa,
                "aanestysotsikko": tiivis["otsikko"],
                "valiokunta": (asia or {}).get("valiokunta"),
                "antaja": (asia or {}).get("antaja"),
                "asiasanat": (asia or {}).get("asiasanat") or [],
                "paatos": (asia or {}).get("paatos"),
                "tulos": tiivis["tulos"],
                "ryhmat": jakaumat,
                "ryhmat_yhtenaiset": _yhtenaiset(jakaumat),
                "kuvaus": kuvaus["kuvaus"] if kuvaus else None,
                "kuvaus_tila": kuvaus["tila"] if kuvaus else None,
                "kuvaus_lahde": kuvaus["lahde"] if kuvaus else None,
                "aiheet": (kuvaus or {}).get("aiheet") or [],
                "asiakirja": (asia or {}).get("asiakirja"),
                "lahde": tiivis["lahde"],
            }
        )
        enemmistot = ryhmien_enemmistot(
            Aanestys(tiivis["tunnus"], tuple(Aani(*a) for a in tiivis["aanet"]))
        )
        for henkilonro, ryhma, aani in tiivis["aanet"]:
            omat.setdefault(henkilonro, []).append(
                {
                    "tunnus": tiivis["tunnus"],
                    "aani": aani,
                    "kanta": kanta(aani, tieto.jaa),
                    "ryhma": ryhma,
                    "ryhman_enemmisto": enemmistot.get(ryhma),
                }
            )
    luettelo.sort(key=lambda a: (a["pvm"] or "", a["tunnus"]), reverse=True)
    jarjestys = {a["tunnus"]: i for i, a in enumerate(luettelo)}
    for rivit in omat.values():
        rivit.sort(key=lambda r: jarjestys[r["tunnus"]])
    return luettelo, omat


def tarkistusaineisto(
    kuvaukset: dict[str, dict], asiat: dict[str, dict], tiivistelmat: dict[str, dict]
) -> list[dict]:
    """Tarkistussivun rivit: kuvaus, aiheet ja esityksen oma tiivistelmä vierekkäin."""
    rivit = []
    for asia, rivi in kuvaukset.items():
        tiedot = asiat.get(asia) or {}
        rivit.append(
            {
                "asia": asia,
                "nimeke": tiedot.get("nimeke"),
                "valiokunta": tiedot.get("valiokunta"),
                "kuvaus": rivi["kuvaus"],
                "aiheet": list(rivi.get("aiheet") or []),
                "tila": rivi["tila"],
                "hyvaksyja": rivi.get("hyvaksyja"),
                "hyvaksytty": str(rivi["hyvaksytty"]) if rivi.get("hyvaksytty") else None,
                "lahde": rivi["lahde"],
                "huomio": rivi.get("huomio"),
                "tiivistelma": (tiivistelmat.get(asia) or {}).get("teksti"),
            }
        )
    return rivit
