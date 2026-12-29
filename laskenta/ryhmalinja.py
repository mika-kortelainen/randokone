"""Ryhmälinjasta poikkeamisen laskenta.

Määritelmä (päätösloki P14, docs/03-tietolahteet.md):

1. Jokaisessa äänestyksessä lasketaan edustajan sen hetkisen eduskuntaryhmän
   enemmistökanta niiden jäsenten Jaa- ja Ei-äänistä, jotka äänestivät.
2. Edustaja on poikennut linjasta, jos hän äänesti Jaa tai Ei ja ääni oli
   ryhmän enemmistön vastainen.
3. Tyhjää ja Poissa eivät ole poikkeamia. Ne lasketaan erikseen.
4. Jos ryhmän Jaa- ja Ei-äänet menivät tasan, äänestys jää laskennasta pois.
5. Yhden hengen ryhmän edustajalle tietoa ei lasketa.

Jos äänestysriviltä puuttuu ryhmä, rivi jää vertailusta pois ja määrä raportoidaan.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Iterable
from dataclasses import dataclass, field

JAA, EI, TYHJAA, POISSA = "jaa", "ei", "tyhjaa", "poissa"
SALLITUT = {JAA, EI, TYHJAA, POISSA}


@dataclass(frozen=True)
class Aani:
    """Yhden edustajan ääni yhdessä äänestyksessä."""

    henkilonro: str
    ryhma: str | None
    aani: str

    def __post_init__(self) -> None:
        if self.aani not in SALLITUT:
            raise ValueError(f"Tuntematon ääni: {self.aani!r}")


@dataclass(frozen=True)
class Aanestys:
    tunnus: str
    aanet: tuple[Aani, ...]


@dataclass
class Tulos:
    """Yhden edustajan yhteenveto."""

    jaa: int = 0
    ei: int = 0
    tyhjaa: int = 0
    poissa: int = 0
    vertailtavia: int = 0
    poikkeamia: int = 0
    poikkeamat: list[str] = field(default_factory=list)
    ryhma_puuttuu: int = 0
    yhden_hengen_ryhma: int = 0
    tasatilanne: int = 0

    @property
    def aanestyksia(self) -> int:
        return self.jaa + self.ei + self.tyhjaa + self.poissa

    @property
    def poikkeamaosuus(self) -> float | None:
        """Poikkeamien osuus vertailtavista. None, jos vertailtavia ei ole."""
        if self.vertailtavia == 0:
            return None
        return self.poikkeamia / self.vertailtavia


def ryhmien_enemmistot(aanestys: Aanestys) -> dict[str, str | None]:
    """Palauttaa ryhmittäin enemmistökannan (jaa tai ei). Tasatilanteessa None."""
    laskuri: dict[str, Counter] = defaultdict(Counter)
    for aani in aanestys.aanet:
        if aani.ryhma is not None and aani.aani in (JAA, EI):
            laskuri[aani.ryhma][aani.aani] += 1
    enemmistot: dict[str, str | None] = {}
    for ryhma, maarat in laskuri.items():
        if maarat[JAA] == maarat[EI]:
            enemmistot[ryhma] = None
        else:
            enemmistot[ryhma] = JAA if maarat[JAA] > maarat[EI] else EI
    return enemmistot


def laske_poikkeamat(aanestykset: Iterable[Aanestys]) -> dict[str, Tulos]:
    """Laskee jokaiselle edustajalle äänijakauman ja poikkeamat ryhmälinjasta."""
    tulokset: dict[str, Tulos] = defaultdict(Tulos)
    for aanestys in aanestykset:
        enemmistot = ryhmien_enemmistot(aanestys)
        koot = Counter(aani.ryhma for aani in aanestys.aanet if aani.ryhma is not None)
        for aani in aanestys.aanet:
            tulos = tulokset[aani.henkilonro]
            setattr(tulos, aani.aani, getattr(tulos, aani.aani) + 1)
            if aani.aani not in (JAA, EI):
                continue
            if aani.ryhma is None:
                tulos.ryhma_puuttuu += 1
                continue
            if koot[aani.ryhma] == 1:
                tulos.yhden_hengen_ryhma += 1
                continue
            enemmisto = enemmistot.get(aani.ryhma)
            if enemmisto is None:
                tulos.tasatilanne += 1
                continue
            tulos.vertailtavia += 1
            if aani.aani != enemmisto:
                tulos.poikkeamia += 1
                tulos.poikkeamat.append(aanestys.tunnus)
    return dict(tulokset)
