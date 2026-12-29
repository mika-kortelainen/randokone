"""Lopulliset äänestykset: äänestys, jossa laki hyväksyttiin tai hylättiin (päätösloki P54).

Valinta on mekaaninen. Mukaan tulee äänestys, joka täyttää kaikki ehdot:

1. Asia on hallituksen esitys (HE), lakialoite (LA) tai kansalaisaloite (KAA).
2. Käsittely on toinen tai ainoa käsittely.
3. Äänestysotsikossa vastakkain ovat hyväksyminen ja hylkääminen, eikä äänestys koske
   lausumaehdotusta, päätösehdotusta, mietintöä tai henkilövalintaa.

Otsikon sanajärjestys kertoo, kumpaa Jaa tarkoitti. Tavallisesti Jaa on hyväksyminen.
Kansalaisaloitteissa äänestetään joskus valiokunnan hylkäysehdotuksesta, jolloin Jaa on
hylkääminen. Jos suuntaa ei voi päätellä varmasti, äänestys jää pois.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

ASIATYYPIT = ("HE", "LA", "KAA")
KASITTELYT = ("Toinen käsittely", "Ainoa käsittely")

_HYVAKSY = re.compile(r"hyväk\w*minen", re.IGNORECASE)
_HYLKAA = re.compile(r"hylkää\w*minen", re.IGNORECASE)
_EI_MUKAAN = re.compile(r"lausuma|päätösehdotu|valinnan|mietin", re.IGNORECASE)
_JAA = re.compile(r"\bJAA?\b")
_EI = re.compile(r"\bEI\b")
_OSA = re.compile(
    r"(?:lakiehdotu\w*\s+(\d+(?:\s*[-–]\s*\d+)?)"
    r"|(\d+)\.\s*(?:[-–]\s*(\d+)\.\s*|ja\s+(\d+)\.\s*)?lakiehdotu)",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Lopullinen:
    """jaa: mitä Jaa-ääni tarkoitti. osa: lakiehdotusten numerot, jos äänestys koski osaa."""

    jaa: str  # "hyvaksyy" | "hylkaa"
    osa: str | None = None


def asiatyyppi(asia: str | None) -> str | None:
    return asia.split()[0] if asia else None


def _osa(otsikko: str) -> str | None:
    osuma = _OSA.search(otsikko)
    if not osuma:
        return None
    if osuma.group(1):
        return re.sub(r"\s*[-–]\s*", "-", osuma.group(1))
    alku, loppu, toinen = osuma.group(2), osuma.group(3), osuma.group(4)
    if loppu:
        return f"{alku}-{loppu}"
    if toinen:
        return f"{alku},{toinen}"
    return alku


def lopullinen(asia: str | None, kasittely: str | None, otsikko: str | None) -> Lopullinen | None:
    """Palauttaa tiedot, jos äänestys on lopullinen äänestys laista. Muuten None."""
    if asiatyyppi(asia) not in ASIATYYPIT or not otsikko:
        return None
    if not any((kasittely or "").startswith(k) for k in KASITTELYT):
        return None
    if _EI_MUKAAN.search(otsikko):
        return None
    hyvaksy, hylkaa = _HYVAKSY.search(otsikko), _HYLKAA.search(otsikko)
    if not hyvaksy or not hylkaa:
        return None

    hyvaksy_ensin = hyvaksy.start() < hylkaa.start()
    jaa, ei = _JAA.search(otsikko), _EI.search(otsikko)
    if jaa and ei:
        # Otsikko nimeää puolet: Jaa kuuluu sille sanalle, jonka jäljessä se on.
        if not jaa.start() < ei.start():
            return None
        ensimmainen = min(hyvaksy.start(), hylkaa.start())
        toinen = max(hyvaksy.start(), hylkaa.start())
        if not (ensimmainen < jaa.start() < toinen < ei.start()):
            return None
    elif jaa or ei:
        return None
    # Ilman merkintää eduskunnan käytäntö on, että ensin mainittu vaihtoehto on Jaa.
    return Lopullinen(jaa="hyvaksyy" if hyvaksy_ensin else "hylkaa", osa=_osa(otsikko))


def kanta(aani: str, jaa: str) -> str:
    """Muuttaa äänen kannaksi lakiin: puolesta, vastaan, tyhjaa tai poissa."""
    if aani == "jaa":
        return "puolesta" if jaa == "hyvaksyy" else "vastaan"
    if aani == "ei":
        return "vastaan" if jaa == "hyvaksyy" else "puolesta"
    return aani
