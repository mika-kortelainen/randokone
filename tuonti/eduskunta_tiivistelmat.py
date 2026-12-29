"""Hallituksen esitysten jakso "Esityksen pääasiallinen sisältö" lakien kuvausten tarkistukseen.

Kuvaus kirjoitetaan tästä jaksosta (docs/10-lakien-kuvaukset.md), joten tarkistaja tarvitsee
sen kuvauksen viereen. Jakso haetaan eduskunnan rajapinnasta asiakirjan HTML-muodosta ja
tallennetaan sellaisenaan tiedostoon ``data/tuotu/tiivistelmat.json``. Asiakirjan koko teksti
jää välimuistiin hakemistoon ``data/raaka/asiat`` (ei versionhallinnassa).

Ajo: ``python -m tuonti.eduskunta_tiivistelmat``
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from html.parser import HTMLParser
from pathlib import Path

from tuonti.eduskunta_api import EduskuntaApi
from tuonti.eduskunta_asiat import TIEDOSTO as ASIAT

TIEDOSTO = Path("data/tuotu/tiivistelmat.json")
VALIMUISTI = Path("data/raaka/asiat")

_JAKSO = re.compile(
    r"PÄÄASIALLINEN SISÄLTÖ\s*(.*?)\n\s*(?:PERUSTELUT|YLEISPERUSTELUT|SISÄLLYS)\b", re.S
)
_LOHKOT = {"p", "div", "h1", "h2", "h3", "h4", "h5", "li", "tr", "br", "section"}


class _Teksti(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.osat: list[str] = []
        self._ohita = 0

    def handle_starttag(self, tagi, attribuutit):
        if tagi in ("script", "style"):
            self._ohita += 1
        if tagi in _LOHKOT:
            self.osat.append("\n")

    def handle_endtag(self, tagi):
        if tagi in ("script", "style") and self._ohita:
            self._ohita -= 1
        if tagi in _LOHKOT:
            self.osat.append("\n")

    def handle_data(self, data):
        if not self._ohita:
            self.osat.append(re.sub(r"\s+", " ", data))


def tekstiksi(html: str) -> str:
    jasennin = _Teksti()
    jasennin.feed(html)
    return "".join(jasennin.osat)


def erota(teksti: str) -> str | None:
    """Palauttaa jakson kappaleet rivinvaihdoin erotettuina tai None, jos jaksoa ei ole."""
    osuma = _JAKSO.search(teksti)
    if not osuma:
        return None
    kappaleet = [re.sub(r"\s+", " ", k).strip() for k in osuma.group(1).split("\n")]
    jakso = "\n".join(k for k in kappaleet if k)
    return jakso or None


def valimuistitiedosto(asia: str, hakemisto: Path = VALIMUISTI) -> Path:
    return hakemisto / (re.sub(r"[ /]", "_", asia) + ".txt")


def tuo(
    asiat: dict[str, dict],
    api: EduskuntaApi | None = None,
    tiedosto: Path = TIEDOSTO,
    valimuisti: Path = VALIMUISTI,
    haettu: str | None = None,
) -> tuple[int, list[str]]:
    """Kirjoittaa tiivistelmät. Palauttaa (löytyneiden määrä, asiat joilta jakso puuttuu)."""
    haettu = haettu or date.today().isoformat()
    vanhat = json.loads(tiedosto.read_text(encoding="utf-8")) if tiedosto.exists() else {}
    tulos: dict[str, dict] = {}
    puuttuvat: list[str] = []
    for asia, tiedot in sorted(asiat.items()):
        osoite = tiedot.get("asiakirja")
        polku = valimuistitiedosto(asia, valimuisti)
        if not polku.exists() and api and osoite:
            polku.parent.mkdir(parents=True, exist_ok=True)
            polku.write_text(tekstiksi(api._pyynto("GET", osoite).text), encoding="utf-8")
        jakso = erota(polku.read_text(encoding="utf-8")) if polku.exists() else None
        if not jakso:
            puuttuvat.append(asia)
            continue
        vanha = vanhat.get(asia) or {}
        sama = vanha.get("teksti") == jakso and vanha.get("lahde") == osoite
        tulos[asia] = {
            "teksti": jakso,
            "lahde": osoite,
            "haettu": vanha["haettu"] if sama else haettu,
        }
    tiedosto.parent.mkdir(parents=True, exist_ok=True)
    tiedosto.write_text(
        json.dumps(tulos, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    return len(tulos), puuttuvat


def main(argumentit: list[str] | None = None) -> int:
    jasennin = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    jasennin.add_argument("--ei-verkkoa", action="store_true", help="käytä vain välimuistia")
    valinnat = jasennin.parse_args(argumentit)
    asiat = json.loads(ASIAT.read_text(encoding="utf-8"))
    if valinnat.ei_verkkoa:
        loytyi, puuttuvat = tuo(asiat)
    else:
        with EduskuntaApi() as api:
            loytyi, puuttuvat = tuo(asiat, api)
    print(f"Asioita {len(asiat)}, tiivistelmä {loytyi}, puuttuu {len(puuttuvat)}.")
    for asia in puuttuvat:
        print(f"  ei jaksoa: {asia}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
