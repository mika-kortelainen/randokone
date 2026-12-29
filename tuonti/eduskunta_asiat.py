"""Tuo valtiopäiväasioiden tiedot niille asioille, joista on lopullinen äänestys.

Jokaisesta asiasta haetaan ``GET /valtiopaivaasiat/{eduskuntatunnus}`` ja talteen otetaan
vain se, mitä sivusto näyttää: nimeke, mietinnön antanut valiokunta, asiasanat, esityksen
antaja, lopputulos, lakiehdotusten nimet ja linkki esityksen tekstiin.

Tulos kirjoitetaan tiedostoon ``data/tuotu/asiat.json`` eduskuntatunnuksen mukaan.

Käyttö:
    python -m tuonti.eduskunta_asiat            # hakee puuttuvat
    python -m tuonti.eduskunta_asiat --kaikki   # hakee kaikki uudelleen
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path
from urllib.parse import quote

from laskenta.lopulliset import lopullinen
from rakennus.rakenna import AANESTYKSET, lue_vaalikauden_tiiviit
from tuonti.eduskunta_api import PERUSOSOITE, EduskuntaApi

TIEDOSTO = Path("data/tuotu/asiat.json")
MIETINTO = "Valiokunnan mietintö"
VALIOKUNNAT = {
    "SuV": "Suuri valiokunta",
    "PeV": "Perustuslakivaliokunta",
    "UaV": "Ulkoasiainvaliokunta",
    "VaV": "Valtiovarainvaliokunta",
    "TrV": "Tarkastusvaliokunta",
    "HaV": "Hallintovaliokunta",
    "LaV": "Lakivaliokunta",
    "LiV": "Liikenne- ja viestintävaliokunta",
    "MmV": "Maa- ja metsätalousvaliokunta",
    "PuV": "Puolustusvaliokunta",
    "SiV": "Sivistysvaliokunta",
    "StV": "Sosiaali- ja terveysvaliokunta",
    "TaV": "Talousvaliokunta",
    "TiV": "Tiedusteluvalvontavaliokunta",
    "TuV": "Tulevaisuusvaliokunta",
    "TyV": "Työelämä- ja tasa-arvovaliokunta",
    "YmV": "Ympäristövaliokunta",
}


def _fi(arvo):
    return arvo.get("fi") if isinstance(arvo, dict) else arvo


def asiakirjaosoite(edktunnus: str) -> str:
    return f"{PERUSOSOITE}/asiakirjat/edktunnus/{edktunnus}/html"


def mietintovaliokunta(asia: dict) -> str | None:
    """Valiokunta, joka antoi asiasta mietinnön.

    Rajapinta ei aina täytä valiokunnan nimeä, joten se päätellään mietinnön tunnuksesta
    (esimerkiksi ``YmVM 10/2024 vp`` on ympäristövaliokunnan mietintö).
    """
    for asiakirja in _fi(asia.get("keskeisetAsiakirjat")) or []:
        koodi = asiakirja.get("asiakirjatyyppikoodi") or ""
        if asiakirja.get("asiakirjatyyppinimi") != MIETINTO:
            continue
        return VALIOKUNNAT.get(koodi.removesuffix("M")) or asiakirja.get("valiokuntanimi")
    return None


def tiivista(asia: dict, haettu: str) -> dict:
    tunnus = _fi(asia["eduskuntatunnus"])
    asiakirjat = _fi(asia.get("keskeisetAsiakirjat")) or []
    paa = next((a for a in asiakirjat if a.get("eduskuntatunnus") == tunnus), None)
    asiasanat = sorted(
        _fi(asia.get("asiasanat")) or [], key=lambda s: s.get("asiasanaJarjestys") or 0
    )
    return {
        "tunnus": tunnus,
        "nimeke": " ".join((_fi(asia.get("nimeke")) or "").split()),
        "tyyppi": _fi(asia.get("asiakirjatyyppinimi")),
        "antaja": _fi(asia.get("antaja")),
        "valiokunta": mietintovaliokunta(asia),
        "asiasanat": [s["aiheteksti"] for s in asiasanat if s.get("aiheteksti")],
        "paatos": _fi(asia.get("kokonaispaatosnimi")),
        "ehdotukset": [
            {
                "numero": e.get("ehdotusnumero"),
                "nimeke": e.get("nimeke"),
                "paatos": e.get("paatosnimi"),
                "saadoskokoelma": e.get("saadoskokoelmaviite"),
            }
            for e in _fi(asia.get("ehdotukset")) or []
        ],
        "asiakirja": asiakirjaosoite(paa["edktunnus"])
        if paa and paa.get("edktunnus") and paa.get("htmlSaatavilla")
        else None,
        "lahde": f"{PERUSOSOITE}/valtiopaivaasiat/{quote(tunnus, safe='')}",
        "haettu": haettu,
    }


def tarvittavat(aanestykset: Path = AANESTYKSET) -> list[str]:
    """Asiat, joista on kuluvalla vaalikaudella lopullinen äänestys."""
    asiat = {
        t["asia"]
        for t in lue_vaalikauden_tiiviit(aanestykset)
        if lopullinen(t["asia"], t["kasittely"], t["otsikko"])
    }
    return sorted(asiat)


def lue(tiedosto: Path = TIEDOSTO) -> dict[str, dict]:
    return json.loads(tiedosto.read_text(encoding="utf-8")) if tiedosto.exists() else {}


def tuo(
    api: EduskuntaApi,
    tunnukset: list[str],
    tiedosto: Path = TIEDOSTO,
    kaikki: bool = False,
    haettu: str | None = None,
) -> tuple[int, list[str]]:
    """Hakee asiat ja kirjoittaa tiedoston. Palauttaa (haettujen määrä, puuttuvat)."""
    haettu = haettu or date.today().isoformat()
    asiat = {} if kaikki else lue(tiedosto)
    puuttuvat, haettuja = [], 0
    for tunnus in tunnukset:
        if tunnus in asiat:
            continue
        tiedot = api.valtiopaivaasia(tunnus)
        if not tiedot:
            puuttuvat.append(tunnus)
            continue
        asiat[tunnus] = tiivista(tiedot, haettu)
        haettuja += 1
    tiedosto.parent.mkdir(parents=True, exist_ok=True)
    tiedosto.write_text(
        json.dumps(dict(sorted(asiat.items())), ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )
    return haettuja, puuttuvat


def main(argumentit: list[str] | None = None) -> int:
    jasennin = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    jasennin.add_argument("--kaikki", action="store_true", help="hae kaikki uudelleen")
    valinnat = jasennin.parse_args(argumentit)
    tunnukset = tarvittavat()
    with EduskuntaApi() as api:
        haettuja, puuttuvat = tuo(api, tunnukset, kaikki=valinnat.kaikki)
    print(f"Asioita {len(tunnukset)}, haettu {haettuja}, puuttuu {len(puuttuvat)}.")
    for tunnus in puuttuvat:
        print(f"  ei löytynyt: {tunnus}")
    return 1 if puuttuvat else 0


if __name__ == "__main__":
    sys.exit(main())
